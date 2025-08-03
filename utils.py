# utils.py

"""
Validation and utility functions for the user management system.
Provides input validation, sanitization, and helper functions.
"""

import re
from typing import Dict, Any, Tuple

def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email format.
    Returns: (is_valid, error_message)
    """
    if not email:
        return False, "Email is required"
    
    if not isinstance(email, str):
        return False, "Email must be a string"
    
    # Basic email regex pattern
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    
    if len(email) > 254:  # RFC 5321 limit
        return False, "Email is too long"
    
    return True, ""

def validate_name(name: str) -> Tuple[bool, str]:
    """
    Validate user name.
    Returns: (is_valid, error_message)
    """
    if not name:
        return False, "Name is required"
    
    if not isinstance(name, str):
        return False, "Name must be a string"
    
    # Remove leading/trailing whitespace
    name = name.strip()
    
    if len(name) < 2:
        return False, "Name must be at least 2 characters long"
    
    if len(name) > 100:
        return False, "Name is too long (max 100 characters)"
    
    # Allow letters, spaces, hyphens, and apostrophes
    if not re.match(r"^[a-zA-Z\s\-']+$", name):
        return False, "Name can only contain letters, spaces, hyphens, and apostrophes"
    
    return True, ""

def validate_password(password: str) -> Tuple[bool, str]:
    """
    Validate password strength.
    Returns: (is_valid, error_message)
    """
    if not password:
        return False, "Password is required"
    
    if not isinstance(password, str):
        return False, "Password must be a string"
    
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    
    if len(password) > 128:
        return False, "Password is too long (max 128 characters)"
    
    return True, ""

def validate_user_id(user_id: str) -> Tuple[bool, str, int]:
    """
    Validate and convert user ID to integer.
    Returns: (is_valid, error_message, converted_id)
    """
    if not user_id:
        return False, "User ID is required", 0
    
    try:
        user_id_int = int(user_id)
        if user_id_int <= 0:
            return False, "User ID must be a positive integer", 0
        return True, "", user_id_int
    except ValueError:
        return False, "User ID must be a valid integer", 0

def sanitize_input(input_str: str) -> str:
    """
    Sanitize input string by removing leading/trailing whitespace.
    """
    if not isinstance(input_str, str):
        return str(input_str) if input_str is not None else ""
    return input_str.strip()

def validate_search_query(query: str) -> Tuple[bool, str]:
    """
    Validate search query.
    Returns: (is_valid, error_message)
    """
    if not query:
        return False, "Search query is required"
    
    if not isinstance(query, str):
        return False, "Search query must be a string"
    
    query = query.strip()
    
    if len(query) < 1:
        return False, "Search query cannot be empty"
    
    if len(query) > 50:
        return False, "Search query is too long (max 50 characters)"
    
    return True, ""

def validate_user_data(data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, str]]:
    """
    Validate user creation/update data.
    Returns: (is_valid, error_message, sanitized_data)
    """
    if not isinstance(data, dict):
        return False, "Invalid data format", {}
    
    sanitized_data = {}
    
    # Validate name if present
    if 'name' in data:
        name = sanitize_input(data.get('name', ''))
        is_valid, error = validate_name(name)
        if not is_valid:
            return False, error, {}
        sanitized_data['name'] = name
    
    # Validate email if present
    if 'email' in data:
        email = sanitize_input(data.get('email', ''))
        is_valid, error = validate_email(email)
        if not is_valid:
            return False, error, {}
        sanitized_data['email'] = email.lower()  # Normalize email to lowercase
    
    # Validate password if present
    if 'password' in data:
        password = data.get('password', '')
        is_valid, error = validate_password(password)
        if not is_valid:
            return False, error, {}
        sanitized_data['password'] = password
    
    return True, "", sanitized_data

def create_error_response(message: str, status_code: int = 400) -> Tuple[Dict[str, str], int]:
    """
    Create a standardized error response.
    Returns: (response_dict, status_code)
    """
    return {"error": message, "status": "error"}, status_code

def create_success_response(data: Any = None, message: str = "Success") -> Dict[str, Any]:
    """
    Create a standardized success response.
    """
    response = {"status": "success", "message": message}
    if data is not None:
        response["data"] = data
    return response
