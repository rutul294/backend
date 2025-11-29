#!/usr/bin/env python3
"""
Test authentication and reports API
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8001/api"

def get_auth_token(identifier="test@example.com", password="testpass123"):
    """Get authentication token"""
    login_data = {"identifier": identifier, "password": password}
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login/", json=login_data)
        print(f"Login attempt - Status: {response.status_code}")
        
        if response.status_code == 200:
            token_data = response.json()
            print(f"Login successful: {token_data.get('message', 'Success')}")
            print(f"Full response: {token_data}")
            
            # Extract tokens from nested structure
            tokens = token_data.get('data', {}).get('tokens', {})
            access_token = tokens.get('access')
            refresh_token = tokens.get('refresh')
            
            return access_token, refresh_token
        else:
            print(f"Login failed: {response.json()}")
            return None, None
    except Exception as e:
        print(f"Login error: {e}")
        return None, None

def test_reports_with_auth(access_token):
    """Test reports API with authentication"""
    if not access_token:
        print("No access token available")
        return
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    print("\n=== Testing Reports API with Authentication ===")
    
    # Test GET reports
    print("\n1. GET /api/reports/")
    response = requests.get(f"{BASE_URL}/reports/", headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test POST report (upload file)
    print("\n2. POST /api/reports/ (upload test file)")
    # Create a minimal valid PDF content (PDF header)
    pdf_content = b"%PDF-1.4\n%test pdf content for upload testing\n"
    files = {'file': ('test_report.pdf', pdf_content, 'application/pdf')}
    data = {
        'report_type': 'Blood Report',
        'notes': 'Test report uploaded via API'
    }
    
    response = requests.post(f"{BASE_URL}/reports/", files=files, data=data, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # If upload successful, try to delete it
    if response.status_code == 201:
        report_data = response.json()
        if report_data.get('success') and report_data.get('data'):
            report_id = report_data['data'].get('id')
            if report_id:
                print(f"\n3. DELETE /api/reports/{report_id}/")
                response = requests.delete(f"{BASE_URL}/reports/{report_id}/", headers=headers)
                print(f"Status: {response.status_code}")
                print(f"Response: {response.json()}")

def main():
    print("=== Authentication and Reports API Test ===")
    
    # Try to get auth token
    access_token, refresh_token = get_auth_token()
    
    if access_token:
        print(f"✓ Got access token: {access_token[:20]}...")
        test_reports_with_auth(access_token)
    else:
        print("✗ Failed to get authentication token")
        print("\nYou may need to:")
        print("1. Check if user exists in database")
        print("2. Verify credentials")
        print("3. Create a test user if needed")

if __name__ == "__main__":
    main()
