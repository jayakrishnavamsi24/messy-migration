# routes.py

"""
Flask routes for the user management system.
Handles all HTTP endpoints with proper error handling and validation.
"""

from flask import Blueprint, request, jsonify
import json
from typing import Dict, Any

from db import (
    get_all_users, get_user_by_id, create_user, update_user, 
    delete_user, search_users_by_name, authenticate_user, check_email_exists
)
from utils import (
    validate_user_id, validate_search_query, validate_user_data,
    create_error_response, create_success_response
)

# Create Blueprint for user routes
user_routes = Blueprint('user_routes', __name__)

@user_routes.route('/')
def home():
    """Home endpoint."""
    return jsonify(create_success_response(message="User Management System"))

@user_routes.route('/users', methods=['GET'])
def get_all_users_route():
    """Get all users endpoint."""
    try:
        users = get_all_users()
        return jsonify(create_success_response(
            data=users, 
            message=f"Retrieved {len(users)} users"
        ))
    except Exception as e:
        error_response, status_code = create_error_response(f"Failed to retrieve users: {str(e)}", 500)
        return jsonify(error_response), status_code

@user_routes.route('/user/<user_id>', methods=['GET'])
def get_user_route(user_id: str):
    """Get specific user by ID endpoint."""
    # Validate user ID
    is_valid, error_msg, user_id_int = validate_user_id(user_id)
    if not is_valid:
        error_response, status_code = create_error_response(error_msg, 400)
        return jsonify(error_response), status_code
    
    try:
        user = get_user_by_id(user_id_int)
        if user:
            return jsonify(create_success_response(data=user, message="User found"))
        else:
            error_response, status_code = create_error_response("User not found", 404)
            return jsonify(error_response), status_code
    except Exception as e:
        error_response, status_code = create_error_response(f"Failed to retrieve user: {str(e)}", 500)
        return jsonify(error_response), status_code

@user_routes.route('/users', methods=['POST'])
def create_user_route():
    """Create new user endpoint."""
    try:
        # Parse JSON data
        try:
            data = request.get_json()
            if not data:
                # Fallback to manual parsing for compatibility
                raw_data = request.get_data()
                if raw_data:
                    data = json.loads(raw_data)
                else:
                    error_response, status_code = create_error_response("No data provided", 400)
                    return jsonify(error_response), status_code
        except json.JSONDecodeError:
            error_response, status_code = create_error_response("Invalid JSON format", 400)
            return jsonify(error_response), status_code
        
        # Validate required fields
        required_fields = ['name', 'email', 'password']
        for field in required_fields:
            if field not in data:
                error_response, status_code = create_error_response(f"Missing required field: {field}", 400)
                return jsonify(error_response), status_code
        
        # Validate user data
        is_valid, error_msg, sanitized_data = validate_user_data(data)
        if not is_valid:
            error_response, status_code = create_error_response(error_msg, 400)
            return jsonify(error_response), status_code
        
        # Check if email already exists
        if check_email_exists(sanitized_data['email']):
            error_response, status_code = create_error_response("Email already exists", 409)
            return jsonify(error_response), status_code
        
        # Create user
        user_id = create_user(
            sanitized_data['name'], 
            sanitized_data['email'], 
            sanitized_data['password']
        )
        
        return jsonify(create_success_response(
            data={"user_id": user_id}, 
            message="User created successfully"
        )), 201
        
    except Exception as e:
        error_response, status_code = create_error_response(f"Failed to create user: {str(e)}", 500)
        return jsonify(error_response), status_code

@user_routes.route('/user/<user_id>', methods=['PUT'])
def update_user_route(user_id: str):
    """Update user endpoint."""
    # Validate user ID
    is_valid, error_msg, user_id_int = validate_user_id(user_id)
    if not is_valid:
        error_response, status_code = create_error_response(error_msg, 400)
        return jsonify(error_response), status_code
    
    try:
        # Parse JSON data
        try:
            data = request.get_json()
            if not data:
                # Fallback to manual parsing for compatibility
                raw_data = request.get_data()
                if raw_data:
                    data = json.loads(raw_data)
                else:
                    error_response, status_code = create_error_response("No data provided", 400)
                    return jsonify(error_response), status_code
        except json.JSONDecodeError:
            error_response, status_code = create_error_response("Invalid JSON format", 400)
            return jsonify(error_response), status_code
        
        # Check if at least one updatable field is provided
        updatable_fields = ['name', 'email']
        if not any(field in data for field in updatable_fields):
            error_response, status_code = create_error_response("At least one field (name or email) must be provided", 400)
            return jsonify(error_response), status_code
        
        # Validate user data
        is_valid, error_msg, sanitized_data = validate_user_data(data)
        if not is_valid:
            error_response, status_code = create_error_response(error_msg, 400)
            return jsonify(error_response), status_code
        
        # Check if email already exists for another user
        if 'email' in sanitized_data:
            existing_user = get_user_by_id(user_id_int)
            if not existing_user:
                error_response, status_code = create_error_response("User not found", 404)
                return jsonify(error_response), status_code
            
            if sanitized_data['email'] != existing_user['email'] and check_email_exists(sanitized_data['email']):
                error_response, status_code = create_error_response("Email already exists", 409)
                return jsonify(error_response), status_code
        
        # Update user
        updated = update_user(
            user_id_int,
            name=sanitized_data.get('name'),
            email=sanitized_data.get('email')
        )
        
        if updated:
            return jsonify(create_success_response(message="User updated successfully"))
        else:
            error_response, status_code = create_error_response("User not found", 404)
            return jsonify(error_response), status_code
            
    except Exception as e:
        error_response, status_code = create_error_response(f"Failed to update user: {str(e)}", 500)
        return jsonify(error_response), status_code

@user_routes.route('/user/<user_id>', methods=['DELETE'])
def delete_user_route(user_id: str):
    """Delete user endpoint."""
    # Validate user ID
    is_valid, error_msg, user_id_int = validate_user_id(user_id)
    if not is_valid:
        error_response, status_code = create_error_response(error_msg, 400)
        return jsonify(error_response), status_code
    
    try:
        deleted = delete_user(user_id_int)
        if deleted:
            return jsonify(create_success_response(message=f"User {user_id} deleted successfully"))
        else:
            error_response, status_code = create_error_response("User not found", 404)
            return jsonify(error_response), status_code
    except Exception as e:
        error_response, status_code = create_error_response(f"Failed to delete user: {str(e)}", 500)
        return jsonify(error_response), status_code

@user_routes.route('/search', methods=['GET'])
def search_users_route():
    """Search users by name endpoint."""
    name = request.args.get('name')
    
    # Validate search query
    is_valid, error_msg = validate_search_query(name)
    if not is_valid:
        error_response, status_code = create_error_response(error_msg, 400)
        return jsonify(error_response), status_code
    
    try:
        users = search_users_by_name(name.strip())
        return jsonify(create_success_response(
            data=users, 
            message=f"Found {len(users)} users matching '{name}'"
        ))
    except Exception as e:
        error_response, status_code = create_error_response(f"Search failed: {str(e)}", 500)
        return jsonify(error_response), status_code

@user_routes.route('/login', methods=['POST'])
def login_route():
    """User login endpoint."""
    try:
        # Parse JSON data
        try:
            data = request.get_json()
            if not data:
                # Fallback to manual parsing for compatibility
                raw_data = request.get_data()
                if raw_data:
                    data = json.loads(raw_data)
                else:
                    error_response, status_code = create_error_response("No data provided", 400)
                    return jsonify(error_response), status_code
        except json.JSONDecodeError:
            error_response, status_code = create_error_response("Invalid JSON format", 400)
            return jsonify(error_response), status_code
        
        # Validate required fields
        if 'email' not in data or 'password' not in data:
            error_response, status_code = create_error_response("Email and password are required", 400)
            return jsonify(error_response), status_code
        
        email = data['email'].strip().lower() if isinstance(data['email'], str) else ""
        password = data['password'] if isinstance(data['password'], str) else ""
        
        if not email or not password:
            error_response, status_code = create_error_response("Email and password cannot be empty", 400)
            return jsonify(error_response), status_code
        
        # Authenticate user
        user = authenticate_user(email, password)
        if user:
            return jsonify({
                "status": "success",
                "message": "Login successful",
                "user_id": user['id'],
                "name": user['name']
            })
        else:
            error_response, status_code = create_error_response("Invalid email or password", 401)
            return jsonify(error_response), status_code
            
    except Exception as e:
        error_response, status_code = create_error_response(f"Login failed: {str(e)}", 500)
        return jsonify(error_response), status_code
