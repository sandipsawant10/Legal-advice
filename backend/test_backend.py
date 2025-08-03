#!/usr/bin/env python3
"""
Comprehensive Backend Test Script
Tests all endpoints with fallback authentication
"""

import requests
import json
import base64
from datetime import datetime

# Base URL for the backend
BASE_URL = "http://localhost:8001"

# Test credentials provided by user
TEST_EMAIL = "karanravirajput@gmail.com"
TEST_PASSWORD = "12345678"

# Mock JWT token for testing (this would normally come from Firebase Auth)
# This is a simple base64 encoded payload for testing fallback authentication
mock_payload = {
    "user_id": "xnKeFccga9MjfJSRLeU55GNdo1e2",  # Using a realistic Firebase user ID
    "uid": "xnKeFccga9MjfJSRLeU55GNdo1e2", 
    "email": TEST_EMAIL,
    "exp": 9999999999  # Far future expiration
}

# Create a mock JWT token (header.payload.signature format)
header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()).decode()
payload = base64.urlsafe_b64encode(json.dumps(mock_payload).encode()).decode()
signature = base64.urlsafe_b64encode(b"mock_signature").decode()
mock_token = f"{header}.{payload}.{signature}"

def test_endpoint(endpoint, method="GET", data=None, files=None, headers=None):
    """Test an endpoint and return the response"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            if files:
                response = requests.post(url, data=data, files=files, headers=headers)
            else:
                response = requests.post(url, json=data, headers=headers)
        
        print(f"\n{'='*60}")
        print(f"Testing {method} {endpoint}")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:500]}...")
        
        return response
    except Exception as e:
        print(f"\n{'='*60}")
        print(f"Error testing {method} {endpoint}: {str(e)}")
        return None

def main():
    print("🚀 Starting Backend Comprehensive Test")
    print(f"Backend URL: {BASE_URL}")
    
    # Headers with mock authentication
    auth_headers = {
        "Authorization": f"Bearer {mock_token}",
        "Content-Type": "application/json"
    }
    
    # Test 1: Health Check
    print("\n📋 Test 1: Health Check")
    response = test_endpoint("/", "GET")
    
    # Test 2: Register endpoint
    print("\n📋 Test 2: Register Endpoint")
    register_data = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "name": "Test User"
    }
    response = test_endpoint("/register", "POST", data=register_data)
    
    # Test 3: Login endpoint
    print("\n📋 Test 3: Login Endpoint")
    login_data = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    response = test_endpoint("/login", "POST", data=login_data)
    
    # Test authenticated endpoints
    print("\n=== Testing Authenticated Endpoints ===")
    
    user_id = "xnKeFccga9MjfJSRLeU55GNdo1e2"  # Using the realistic Firebase user ID
    
    # Test history endpoint
    print("\n📋 Test 4: History Endpoint")
    response = test_endpoint(f"/history?user_id={user_id}&limit=20", "GET", headers=auth_headers)
    
    # Test documents endpoint
    print("\n📋 Test 5: Documents Endpoint")
    response = test_endpoint(f"/documents?user_id={user_id}", "GET", headers=auth_headers)
    
    # Test profile endpoint
    print("\n📋 Test 6: Profile Endpoints")
    response = test_endpoint(f"/profile?user_id={user_id}", "GET", headers=auth_headers)
    
    # Test upload document endpoint
    print("\n📋 Test 7: Upload Document Endpoint (Mock)")
    # Create a small test file
    test_file_content = b"This is a test PDF content for testing purposes."
    
    upload_headers = {
        "Authorization": f"Bearer {mock_token}"
    }
    
    files = {
        'file': ('test_document.pdf', test_file_content, 'application/pdf')
    }
    data = {
        'doc_name': 'test_document'
    }
    
    response = test_endpoint("/upload_document", "POST", data=data, files=files, headers=upload_headers)
    
    # Test process query endpoint
    print("\n📋 Test 8: Process Query Endpoint")
    query_data = {
        "user_id": user_id,
        "query": "What is covered under this policy?",
        "doc_name": "test_document"  # Remove .pdf extension to avoid Firebase path issues
    }
    response = test_endpoint("/process_query", "POST", data=query_data, headers=auth_headers)
    
    print("\n🎉 Backend Testing Complete!")
    print("Check the responses above to verify all endpoints are working correctly.")

if __name__ == "__main__":
    main()