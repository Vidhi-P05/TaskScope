import uuid
import logging
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone

logger = logging.getLogger(__name__)


class RequestIDMiddleware(MiddlewareMixin):
    """
    Middleware to add unique request ID for tracking
    """
    def process_request(self, request):
        request.request_id = str(uuid.uuid4())
        
    def process_response(self, request, response):
        # Add request ID to response headers for debugging
        if hasattr(request, 'request_id'):
            response['X-Request-ID'] = request.request_id
        return response


class LoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log API requests and responses
    """
    def process_request(self, request):
        # Log incoming requests
        logger.info(
            f"Request: {request.method} {request.path} - "
            f"IP: {self.get_client_ip(request)} - "
            f"User: {getattr(request.user, 'email', 'anonymous')} - "
            f"Request ID: {getattr(request, 'request_id', 'N/A')}"
        )
        
    def process_response(self, request, response):
        # Log outgoing responses
        status_code = response.status_code
        log_level = logging.ERROR if status_code >= 400 else logging.INFO
        
        logger.log(
            log_level,
            f"Response: {status_code} - "
            f"Request ID: {getattr(request, 'request_id', 'N/A')} - "
            f"Size: {len(str(response.content))} bytes"
        )
        return response
    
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


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware to add security headers to responses
    """
    def process_response(self, request, response):
        # Add security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Add CORS headers if not already set
        if not response.has_header('Access-Control-Allow-Origin'):
            if settings.DEBUG:
                response['Access-Control-Allow-Origin'] = '*'
        
        return response


class APIResponseMiddleware(MiddlewareMixin):
    """
    Middleware to standardize API responses
    """
    def process_response(self, request, response):
        # Only process JSON responses for API endpoints
        if (request.path.startswith('/api/') and 
            isinstance(response, JsonResponse) and
            response.get('Content-Type', '').startswith('application/json')):
            
            try:
                # Ensure response has standard structure
                data = response.data if hasattr(response, 'data') else {}
                
                # Add metadata if not present
                if isinstance(data, dict) and 'metadata' not in data:
                    data['metadata'] = {
                        'timestamp': timezone.now().isoformat(),
                        'request_id': getattr(request, 'request_id', None)
                    }
                    
                    response.data = data
                    
            except Exception as e:
                logger.error(f"Error in API response middleware: {e}")
        
        return response
