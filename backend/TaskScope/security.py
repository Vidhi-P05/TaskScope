"""
Security utilities and configurations for TaskScope
"""
import re
from django.core.exceptions import ValidationError
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
import logging

security_logger = logging.getLogger('TaskScope.security')


class SecurityValidator:
    """
    Utility class for validating security-related inputs
    """
    
    @staticmethod
    def validate_password_strength(password):
        """
        Validate password strength requirements
        """
        errors = []
        
        # Minimum length
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        
        # Check for uppercase letter
        if not re.search(r'[A-Z]', password):
            errors.append("Password must contain at least one uppercase letter")
        
        # Check for lowercase letter
        if not re.search(r'[a-z]', password):
            errors.append("Password must contain at least one lowercase letter")
        
        # Check for digit
        if not re.search(r'\d', password):
            errors.append("Password must contain at least one digit")
        
        # Check for special character
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append("Password must contain at least one special character")
        
        # Check for common patterns
        common_patterns = [
            r'123456', r'password', r'qwerty', r'abc123', r'admin123',
            r'letmein', r'welcome', r'monkey', r'dragon', r'football'
        ]
        
        password_lower = password.lower()
        for pattern in common_patterns:
            if re.search(pattern, password_lower):
                errors.append("Password contains common patterns that are not allowed")
                break
        
        if errors:
            raise ValidationError(errors)
        
        return True
    
    @staticmethod
    def sanitize_input(input_string):
        """
        Sanitize user input to prevent XSS and injection attacks
        """
        if not input_string:
            return input_string
        
        # Remove potentially dangerous characters
        dangerous_chars = ['<', '>', '&', '"', "'", '/', '\\', ';', '(', ')', '{', '}']
        sanitized = input_string
        
        for char in dangerous_chars:
            sanitized = sanitized.replace(char, '')
        
        return sanitized.strip()
    
    @staticmethod
    def validate_email_format(email):
        """
        Validate email format with additional security checks
        """
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, email):
            raise ValidationError("Invalid email format")
        
        # Check for suspicious patterns
        suspicious_patterns = [
            r'\.\.', r'--', r'/*', r'*/', r'xp_', r'sp_', r'0x',
            r'union', r'select', r'drop', r'insert', r'update', r'delete'
        ]
        
        email_lower = email.lower()
        for pattern in suspicious_patterns:
            if re.search(pattern, email_lower):
                raise ValidationError("Email contains suspicious characters")
        
        return True


class SecurityMiddleware(MiddlewareMixin):
    """
    Enhanced security middleware for additional protection
    """
    
    def process_request(self, request):
        """
        Log security-related events and validate requests
        """
        # Log suspicious requests
        if self.is_suspicious_request(request):
            security_logger.warning(
                f"Suspicious request detected: {request.method} {request.path} "
                f"from {self.get_client_ip(request)} - "
                f"User-Agent: {request.META.get('HTTP_USER_AGENT', 'Unknown')}"
            )
    
    def is_suspicious_request(self, request):
        """
        Identify potentially suspicious requests
        """
        suspicious_patterns = [
            r'\.\./', r'<script', r'javascript:', r'vbscript:',
            r'onload=', r'onerror=', r'onclick=', r'eval(',
            r'exec(', r'system(', r'shell_exec(', r'passthru('
        ]
        
        # Check URL parameters
        for param, value in request.GET.items():
            for pattern in suspicious_patterns:
                if re.search(pattern, str(value), re.IGNORECASE):
                    return True
        
        # Check POST data
        if hasattr(request, 'POST'):
            for param, value in request.POST.items():
                for pattern in suspicious_patterns:
                    if re.search(pattern, str(value), re.IGNORECASE):
                        return True
        
        return False
    
    def get_client_ip(self, request):
        """
        Get client IP address from request
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class RateLimitMiddleware(MiddlewareMixin):
    """
    Simple rate limiting middleware for API protection
    """
    
    def __init__(self, get_response):
        super().__init__(get_response)
        self.request_counts = {}
    
    def process_request(self, request):
        """
        Check rate limits for API endpoints
        """
        if not request.path.startswith('/api/'):
            return
        
        client_ip = self.get_client_ip(request)
        current_time = int(time.time())
        
        # Clean old entries (older than 1 hour)
        self.cleanup_old_entries(current_time)
        
        # Check rate limit (100 requests per hour per IP)
        hour_key = f"{client_ip}_{current_time // 3600}"
        self.request_counts[hour_key] = self.request_counts.get(hour_key, 0) + 1
        
        if self.request_counts[hour_key] > 100:
            security_logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            return JsonResponse(
                {
                    'error': 'Rate Limit Exceeded',
                    'message': 'Too many requests. Please try again later.',
                    'type': 'rate_limit_error'
                },
                status=429
            )
    
    def cleanup_old_entries(self, current_time):
        """
        Clean up old rate limit entries
        """
        keys_to_remove = []
        for key in self.request_counts:
            timestamp = int(key.split('_')[-1])
            if current_time - timestamp > 3600:  # Older than 1 hour
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.request_counts[key]
    
    def get_client_ip(self, request):
        """
        Get client IP address from request
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


def log_security_event(event_type, details, user=None, request=None):
    """
    Log security-related events
    """
    log_data = {
        'event_type': event_type,
        'details': details,
        'timestamp': timezone.now().isoformat(),
    }
    
    if user:
        log_data['user'] = {
            'id': user.id,
            'email': user.email,
            'role': user.role
        }
    
    if request:
        log_data['request'] = {
            'ip': request.META.get('REMOTE_ADDR'),
            'user_agent': request.META.get('HTTP_USER_AGENT'),
            'path': request.path,
            'method': request.method
        }
    
    security_logger.info(f"Security Event: {event_type} - {details}")


# Import time for rate limiting
import time
from django.utils import timezone
