# test_app.py

"""
Test cases for the refactored User Management System.
Tests basic API functionality for all endpoints.
"""

import unittest
import json
import os
import sys
import tempfile
import sqlite3
from unittest.mock import patch

# Add the current directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
import db

class UserManagementTestCase(unittest.TestCase):
    """Test cases for the User Management API."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create a temporary database for testing
        self.db_fd, self.db_path = tempfile.mkstemp(suffix='.db')
        os.close(self.db_fd)
        
        # Patch the DATABASE_PATH in db module
        self.original_db_path = db.DATABASE_PATH
        db.DATABASE_PATH = self.db_path
        
        # Initialize test database
        self._init_test_db()
        
        # Create test app
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def tearDown(self):
        """Clean up after each test method."""
        # Restore original database path
        db.DATABASE_PATH = self.original_db_path
        
        # Remove temporary database
        try:
            os.unlink(self.db_path)
        except OSError:
            pass

    def _init_test_db(self):
        """Initialize the test database with sample data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            password TEXT NOT NULL
        )
        ''')
        
        # Insert test users
        test_users = [
            ('John Doe', 'john@example.com', 'password123'),
            ('Jane Smith', 'jane@example.com', 'secret456'),
            ('Bob Johnson', 'bob@example.com', 'qwerty789')
        ]
        
        cursor.executemany(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            test_users
        )
        
        conn.commit()
        conn.close()

    def test_home_endpoint(self):
        """Test the home endpoint."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertIn('User Management System', data['message'])

    def test_get_all_users(self):
        """Test getting all users."""
        response = self.client.get('/users')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertIsInstance(data['data'], list)
        self.assertEqual(len(data['data']), 3)  # We inserted 3 test users

    def test_get_user_by_id_success(self):
        """Test getting a specific user by ID (success case)."""
        response = self.client.get('/user/1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertEqual(data['data']['name'], 'John Doe')
        self.assertEqual(data['data']['email'], 'john@example.com')
        # Password should not be in the response
        self.assertNotIn('password', data['data'])

    def test_get_user_by_id_not_found(self):
        """Test getting a non-existent user."""
        response = self.client.get('/user/999')
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')
        self.assertIn('not found', data['error'].lower())

    def test_get_user_invalid_id(self):
        """Test getting a user with invalid ID format."""
        response = self.client.get('/user/invalid')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')

    def test_create_user_success(self):
        """Test creating a new user (success case)."""
        new_user = {
            'name': 'Alice Cooper',
            'email': 'alice@example.com',
            'password': 'securepass'
        }
        response = self.client.post('/users', 
                                  data=json.dumps(new_user),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertIn('user_id', data['data'])

    def test_create_user_missing_fields(self):
        """Test creating a user with missing required fields."""
        incomplete_user = {
            'name': 'Alice Cooper'
            # Missing email and password
        }
        response = self.client.post('/users', 
                                  data=json.dumps(incomplete_user),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')

    def test_create_user_duplicate_email(self):
        """Test creating a user with existing email."""
        duplicate_user = {
            'name': 'Another John',
            'email': 'john@example.com',  # This email already exists
            'password': 'password'
        }
        response = self.client.post('/users', 
                                  data=json.dumps(duplicate_user),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 409)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')

    def test_update_user_success(self):
        """Test updating a user (success case)."""
        update_data = {
            'name': 'Johnny Doe',
            'email': 'johnny@example.com'
        }
        response = self.client.put('/user/1', 
                                 data=json.dumps(update_data),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')

    def test_update_user_not_found(self):
        """Test updating a non-existent user."""
        update_data = {
            'name': 'Non Existent',
            'email': 'nonexistent@example.com'
        }
        response = self.client.put('/user/999', 
                                 data=json.dumps(update_data),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')

    def test_delete_user_success(self):
        """Test deleting a user (success case)."""
        response = self.client.delete('/user/1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')

    def test_delete_user_not_found(self):
        """Test deleting a non-existent user."""
        response = self.client.delete('/user/999')
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')

    def test_search_users_success(self):
        """Test searching users by name (success case)."""
        response = self.client.get('/search?name=John')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertIsInstance(data['data'], list)
        # Should find at least one user with "John" in the name
        self.assertGreater(len(data['data']), 0)

    def test_search_users_no_query(self):
        """Test searching without providing a query."""
        response = self.client.get('/search')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')

    def test_login_success(self):
        """Test user login (success case)."""
        login_data = {
            'email': 'john@example.com',
            'password': 'password123'
        }
        response = self.client.post('/login', 
                                  data=json.dumps(login_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertIn('user_id', data)

    def test_login_invalid_credentials(self):
        """Test login with invalid credentials."""
        login_data = {
            'email': 'john@example.com',
            'password': 'wrongpassword'
        }
        response = self.client.post('/login', 
                                  data=json.dumps(login_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')

    def test_login_missing_credentials(self):
        """Test login with missing credentials."""
        login_data = {
            'email': 'john@example.com'
            # Missing password
        }
        response = self.client.post('/login', 
                                  data=json.dumps(login_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')

    def test_invalid_json(self):
        """Test sending invalid JSON data."""
        response = self.client.post('/users', 
                                  data='invalid json',
                                  content_type='application/json')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'error')


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)
