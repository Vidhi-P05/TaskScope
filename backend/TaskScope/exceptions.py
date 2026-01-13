from rest_framework import status
from rest_framework.views import exception_handler
from rest_framework.response import Response
from django.core.exceptions import ValidationError
from django.http import Http404
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler for standardized API responses
    """
    # Call DRF's default exception handler first
    response = exception_handler(exc, context)
    
    # Add custom handling for various exception types
    if response is None:
        if isinstance(exc, ValidationError):
            response = Response(
                {
                    'error': 'Validation Error',
                    'message': str(exc),
                    'type': 'validation_error',
                    'status_code': status.HTTP_400_BAD_REQUEST
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        elif isinstance(exc, Http404):
            response = Response(
                {
                    'error': 'Not Found',
                    'message': 'The requested resource was not found.',
                    'type': 'not_found',
                    'status_code': status.HTTP_404_NOT_FOUND
                },
                status=status.HTTP_404_NOT_FOUND
            )
        else:
            # Handle any other unexpected exceptions
            logger.error(f"Unexpected error: {exc}", exc_info=True)
            response = Response(
                {
                    'error': 'Internal Server Error',
                    'message': 'An unexpected error occurred.',
                    'type': 'server_error',
                    'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    # Standardize the response format
    if hasattr(exc, 'detail'):
        if isinstance(exc.detail, dict):
            # Handle validation errors with field details
            response.data = {
                'error': 'Validation Error',
                'message': 'Please check the following fields',
                'details': exc.detail,
                'type': 'validation_error',
                'status_code': response.status_code
            }
        elif isinstance(exc.detail, list):
            # Handle non-field errors
            response.data = {
                'error': 'Validation Error',
                'message': ' '.join(str(item) for item in exc.detail),
                'type': 'validation_error',
                'status_code': response.status_code
            }
        else:
            # Handle single error messages
            response.data = {
                'error': 'Error',
                'message': str(exc.detail),
                'type': 'api_error',
                'status_code': response.status_code
            }
    else:
        # Ensure response has standard structure
        if 'error' not in response.data:
            response.data = {
                'error': 'Error',
                'message': str(exc),
                'type': 'api_error',
                'status_code': response.status_code
            }
    
    # Add request context for debugging (only in development)
    if not getattr(context['request'], '_is_debug', False):
        response.data['request_id'] = getattr(context['request'], 'request_id', None)
    
    return response


class APIError(Exception):
    """
    Custom API exception class for controlled error responses
    """
    def __init__(self, message, error_code=None, status_code=status.HTTP_400_BAD_REQUEST):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(message)


class ValidationError(APIError):
    """
    Custom validation error exception
    """
    def __init__(self, message, field=None):
        self.field = field
        super().__init__(message, 'validation_error', status.HTTP_400_BAD_REQUEST)


class AuthenticationError(APIError):
    """
    Custom authentication error exception
    """
    def __init__(self, message='Authentication failed'):
        super().__init__(message, 'authentication_error', status.HTTP_401_UNAUTHORIZED)


class PermissionError(APIError):
    """
    Custom permission error exception
    """
    def __init__(self, message='Permission denied'):
        super().__init__(message, 'permission_error', status.HTTP_403_FORBIDDEN)


class NotFoundError(APIError):
    """
    Custom not found error exception
    """
    def __init__(self, message='Resource not found'):
        super().__init__(message, 'not_found', status.HTTP_404_NOT_FOUND)
