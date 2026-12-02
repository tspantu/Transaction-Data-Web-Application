from flask import request
import logging
from app.utils import create_response

def create_error_response(error, status_code):
    accept_type = request.headers.get('Accept', 'application/json')
    logging.error(f"Error: {error}")
    return create_response({'error': str(error)}, accept_type), status_code

def handle_error(error):
    return create_error_response(error, 500)

def error_400(error):
    return create_error_response(error, 400)

def error_404(error):
    return create_error_response(error, 404)

def error_409(error):
    return create_error_response(error, 409)
