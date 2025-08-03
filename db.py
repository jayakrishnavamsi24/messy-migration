# db.py

"""
Database operations module with parameterized queries to prevent SQL injection.
Handles all SQLite database interactions for the user management system.
"""

import sqlite3
import os
from typing import List, Dict, Optional, Tuple

DATABASE_PATH = 'users.db'

def get_db_connection():
    """Get a database connection with row factory for dictionary-like access."""
    if not os.path.exists(DATABASE_PATH):
        raise FileNotFoundError(f"Database file {DATABASE_PATH} not found. Run init_db.py first.")
    
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # This allows dict-like access to rows
    return conn

def get_all_users() -> List[Dict]:
    """Retrieve all users from the database."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email FROM users")
            users = cursor.fetchall()
            return [dict(user) for user in users]
    except sqlite3.Error as e:
        raise Exception(f"Database error while fetching users: {str(e)}")

def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Retrieve a specific user by ID."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            return dict(user) if user else None
    except sqlite3.Error as e:
        raise Exception(f"Database error while fetching user {user_id}: {str(e)}")

def create_user(name: str, email: str, password: str) -> int:
    """Create a new user and return the user ID."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )
            conn.commit()
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError("User with this email might already exist")
    except sqlite3.Error as e:
        raise Exception(f"Database error while creating user: {str(e)}")

def update_user(user_id: int, name: str = None, email: str = None) -> bool:
    """Update user information. Returns True if user was found and updated."""
    if not name and not email:
        raise ValueError("At least one field (name or email) must be provided for update")
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Build dynamic update query based on provided fields
            update_fields = []
            values = []
            
            if name:
                update_fields.append("name = ?")
                values.append(name)
            if email:
                update_fields.append("email = ?")
                values.append(email)
            
            values.append(user_id)  # For WHERE clause
            
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()
            
            return cursor.rowcount > 0
    except sqlite3.Error as e:
        raise Exception(f"Database error while updating user {user_id}: {str(e)}")

def delete_user(user_id: int) -> bool:
    """Delete a user. Returns True if user was found and deleted."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            return cursor.rowcount > 0
    except sqlite3.Error as e:
        raise Exception(f"Database error while deleting user {user_id}: {str(e)}")

def search_users_by_name(name: str) -> List[Dict]:
    """Search users by name (partial match)."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email FROM users WHERE name LIKE ?",
                (f"%{name}%",)
            )
            users = cursor.fetchall()
            return [dict(user) for user in users]
    except sqlite3.Error as e:
        raise Exception(f"Database error while searching users: {str(e)}")

def authenticate_user(email: str, password: str) -> Optional[Dict]:
    """Authenticate user login credentials."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email FROM users WHERE email = ? AND password = ?",
                (email, password)
            )
            user = cursor.fetchone()
            return dict(user) if user else None
    except sqlite3.Error as e:
        raise Exception(f"Database error during authentication: {str(e)}")

def check_email_exists(email: str) -> bool:
    """Check if an email already exists in the database."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM users WHERE email = ?", (email,))
            return cursor.fetchone() is not None
    except sqlite3.Error as e:
        raise Exception(f"Database error while checking email: {str(e)}")
