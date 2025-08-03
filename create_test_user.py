#!/usr/bin/env python3

import requests
import json

def create_test_user():
    """Create a test user via the backend API"""
    try:
        print("Creating test user...")
        
        # Test user data
        user_data = {
            "name": "Test User",
            "email": "test@example.com",
            "phone": "+1234567890",
            "password": "testpassword123"
        }
        
        # Register user
        response = requests.post("http://localhost:8001/register", json=user_data)
        print(f"Registration status: {response.status_code}")
        print(f"Registration response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Test user created successfully!")
            print("You can now log in with:")
            print(f"Email: {user_data['email']}")
            print(f"Password: {user_data['password']}")
        else:
            print("❌ Failed to create test user")
            
    except Exception as e:
        print(f"Error creating test user: {e}")

if __name__ == "__main__":
    create_test_user()