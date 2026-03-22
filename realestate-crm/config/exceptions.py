from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status as http_status


def custom_exception_handler(exc, context):
    """
    Custom exception handler to return standardized error responses.
    
    Returns:
        {
            "error": "ErrorType",
            "message": "Error description",
            "status_code": 400
        }
    """
    response = exception_handler(exc, context)
    
    if response is not None:
        error_class = exc.__class__.__name__
        
        # Extract error message
        if hasattr(exc, 'detail'):
            if isinstance(exc.detail, dict):
                message = exc.detail
            elif isinstance(exc.detail, list):
                message = exc.detail[0] if exc.detail else str(exc)
            else:
                message = str(exc.detail)
        else:
            message = str(exc)
        
        custom_response = {
            'error': error_class,
            'message': message,
            'status_code': response.status_code
        }
        
        response.data = custom_response
    
    return response
