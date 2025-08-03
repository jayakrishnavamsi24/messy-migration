# app.py

"""
Refactored User Management System - Entry Point
Clean, modular Flask application with proper error handling and security.

Key improvements:
1. Modular architecture with separate modules for routes, database, and utilities
2. Fixed SQL injection vulnerabilities with parameterized queries
3. Proper input validation and error handling
4. Consistent JSON responses with appropriate HTTP status codes
5. Better code organization and maintainability
"""

from flask import Flask
import os
from routes import user_routes

def create_app():
    """Application factory pattern for better testing and configuration."""
    app = Flask(__name__)
    
    # Register blueprints
    app.register_blueprint(user_routes)
    
    # Check if database exists
    if not os.path.exists('users.db'):
        print("Warning: Database file 'users.db' not found!")
        print("Please run 'python init_db.py' to initialize the database.")
    
    return app

# Create the Flask application
app = create_app()

if __name__ == '__main__':
    print("Starting User Management System...")
    print("Database: SQLite (users.db)")
    print("Available endpoints:")
    print("  GET    /             - Home")
    print("  GET    /users        - Get all users")
    print("  GET    /user/<id>    - Get specific user")
    print("  POST   /users        - Create new user")
    print("  PUT    /user/<id>    - Update user")
    print("  DELETE /user/<id>    - Delete user")
    print("  GET    /search?name= - Search users by name")
    print("  POST   /login        - User authentication")
    print("\nRunning on http://0.0.0.0:5009")
    
    app.run(host='0.0.0.0', port=5009, debug=True)