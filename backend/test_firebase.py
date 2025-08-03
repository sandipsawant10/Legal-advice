#!/usr/bin/env python3
"""
Simple Firebase credentials test to isolate JWT signature issues
"""

import firebase_admin
from firebase_admin import auth, credentials, db
import os

def test_firebase_initialization():
    """Test Firebase Admin SDK initialization"""
    try:
        # Check if Firebase is already initialized
        try:
            app = firebase_admin.get_app()
            print("✓ Firebase already initialized")
            return True
        except ValueError:
            pass
        
        # Try to initialize Firebase
        if os.path.exists("firebase_credentials.json"):
            print("✓ Found firebase_credentials.json")
            cred = credentials.Certificate("firebase_credentials.json")
            app = firebase_admin.initialize_app(cred, {
                'databaseURL': 'https://hostelease-bb467-default-rtdb.firebaseio.com/',
                'storageBucket': 'hostelease-bb467.firebasestorage.app'
            })
            print("✓ Firebase initialized successfully")
            return True
        else:
            print("✗ firebase_credentials.json not found")
            return False
            
    except Exception as e:
        print(f"✗ Firebase initialization failed: {e}")
        return False

def test_auth_operations():
    """Test Firebase Auth operations"""
    try:
        # Try to list users (this will test if the credentials work)
        users = auth.list_users(max_results=1)
        print("✓ Firebase Auth operations working")
        return True
    except Exception as e:
        print(f"✗ Firebase Auth test failed: {e}")
        return False

def test_database_operations():
    """Test Firebase Realtime Database operations"""
    try:
        db_ref = db.reference()
        # Try a simple read operation
        test_data = db_ref.child("test").get()
        print("✓ Firebase Database operations working")
        return True
    except Exception as e:
        print(f"✗ Firebase Database test failed: {e}")
        return False

if __name__ == "__main__":
    print("=== Firebase Credentials Test ===")
    
    # Test initialization
    if not test_firebase_initialization():
        print("Cannot proceed without proper Firebase initialization")
        exit(1)
    
    # Test auth operations
    test_auth_operations()
    
    # Test database operations
    test_database_operations()
    
    print("=== Test Complete ===")