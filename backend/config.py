"""
Configuration and Firebase initialization module
"""
import os
import logging
import firebase_admin
from firebase_admin import credentials, auth, storage, db

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Firebase initialization status
firebase_initialized = False

def initialize_firebase():
    """Initialize Firebase Admin SDK with environment variables or default config"""
    global firebase_initialized
    
    try:
        # Check if Firebase is already initialized
        try:
            firebase_admin.get_app()
            print("Firebase already initialized")
            firebase_initialized = True
            return True
        except ValueError:
            # Firebase not initialized, proceed with initialization
            if os.path.exists("firebase_credentials.json"):
                try:
                    cred = credentials.Certificate("firebase_credentials.json")
                    firebase_admin.initialize_app(cred, {
                        'databaseURL': 'https://hostelease-bb467-default-rtdb.firebaseio.com/',
                        'storageBucket': 'hostelease-bb467.firebasestorage.app'
                    })
                    print("Firebase initialized with firebase_credentials.json")
                    firebase_initialized = True
                    return True
                except Exception as cred_error:
                    print(f"Error with firebase_credentials.json: {cred_error}")
                    print("Please check if your Firebase credentials are valid")
                    firebase_initialized = False
                    return False
            elif os.path.exists("firebase-service-account.json"):
                try:
                    cred = credentials.Certificate("firebase-service-account.json")
                    firebase_admin.initialize_app(cred, {
                        'databaseURL': 'https://hostelease-bb467-default-rtdb.firebaseio.com/',
                        'storageBucket': 'hostelease-bb467.firebasestorage.app'
                    })
                    print("Firebase initialized with service account file")
                    firebase_initialized = True
                    return True
                except Exception as cred_error:
                    print(f"Error with firebase-service-account.json: {cred_error}")
                    print("Please check if your Firebase credentials are valid")
                    firebase_initialized = False
                    return False
            else:
                print("WARNING: No Firebase credentials file found (firebase_credentials.json or firebase-service-account.json)")
                print("Please create a valid Firebase credentials file to enable Firebase storage")
                print("Template available at: firebase_credentials_template.json")
                firebase_initialized = False
                return False
    except Exception as e:
        print(f"Firebase initialization error: {e}")
        print("Firebase features will not work without proper configuration")
        firebase_initialized = False
        return False

def is_firebase_initialized():
    """Check if Firebase is properly initialized"""
    return firebase_initialized

# CORS settings
CORS_ORIGINS = ["http://localhost:3000", "http://localhost:3001"]

# App settings
APP_HOST = "0.0.0.0"
APP_PORT = 8001

def get_cors_origins():
    """Get CORS origins configuration"""
    return CORS_ORIGINS

def get_app_config():
    """Get application configuration"""
    return {
        "host": APP_HOST,
        "port": APP_PORT
    }

# Initialize Firebase on module import
initialize_firebase()