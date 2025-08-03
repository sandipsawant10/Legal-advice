#!/usr/bin/env python3

import requests
import json

def test_backend_connectivity():
    """Test if backend is accessible"""
    try:
        print("Testing backend connectivity...")
        response = requests.get("http://localhost:8001/health")
        print(f"Health check status: {response.status_code}")
        print(f"Health check response: {response.json()}")
        return True
    except Exception as e:
        print(f"Backend connectivity failed: {e}")
        return False

def test_cors_preflight():
    """Test CORS preflight request"""
    try:
        print("\nTesting CORS preflight...")
        headers = {
            'Origin': 'http://localhost:3000',
            'Access-Control-Request-Method': 'GET',
            'Access-Control-Request-Headers': 'authorization,content-type'
        }
        response = requests.options("http://localhost:8001/history", headers=headers)
        print(f"CORS preflight status: {response.status_code}")
        print(f"CORS headers: {dict(response.headers)}")
        return True
    except Exception as e:
        print(f"CORS preflight failed: {e}")
        return False

def test_authenticated_request():
    """Test authenticated request with mock token"""
    try:
        print("\nTesting authenticated request...")
        # Create a simple mock token (this should work with our fallback auth)
        mock_token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoidGVzdF91c2VyXzEyMyIsImVtYWlsIjoidGVzdEBleGFtcGxlLmNvbSIsImV4cCI6OTk5OTk5OTk5OX0.test_signature"
        
        headers = {
            'Authorization': f'Bearer {mock_token}',
            'Content-Type': 'application/json',
            'Origin': 'http://localhost:3000'
        }
        
        response = requests.get("http://localhost:8001/history?user_id=test_user_123&limit=20", headers=headers)
        print(f"Authenticated request status: {response.status_code}")
        print(f"Response: {response.text}")
        return True
    except Exception as e:
        print(f"Authenticated request failed: {e}")
        return False

if __name__ == "__main__":
    print("=== Frontend-Backend Connectivity Test ===")
    
    # Test basic connectivity
    if not test_backend_connectivity():
        print("❌ Backend is not accessible")
        exit(1)
    
    # Test CORS
    test_cors_preflight()
    
    # Test authenticated request
    test_authenticated_request()
    
    print("\n=== Test Complete ===")