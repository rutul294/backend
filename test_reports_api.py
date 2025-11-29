#!/usr/bin/env python3
"""
Test script for the Reports API
"""

import requests
import json
from getpass import getpass

# Configuration
BASE_URL = "http://localhost:8001/api"

def test_reports_api():
    print("=== Testing Reports API ===")
    
    # Test 1: Check if reports endpoint requires authentication
    print("\n1. Testing GET /api/reports/ without authentication...")
    response = requests.get(f"{BASE_URL}/reports/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 2: Try to login (if user provides credentials)
    print("\n2. Testing authentication...")
    username = input("Enter username (or press Enter to skip): ").strip()
    if username:
        password = getpass("Enter password: ")
        
        # Login to get token
        login_data = {"username": username, "password": password}
        response = requests.post(f"{BASE_URL}/auth/login/", json=login_data)
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get('access')
            refresh_token = token_data.get('refresh')
            
            print("✓ Login successful!")
            print(f"Access token: {access_token[:20]}..." if access_token else "No access token")
            
            if access_token:
                headers = {"Authorization": f"Bearer {access_token}"}
                
                # Test 3: Get user reports
                print("\n3. Testing GET /api/reports/ with authentication...")
                response = requests.get(f"{BASE_URL}/reports/", headers=headers)
                print(f"Status: {response.status_code}")
                print(f"Response: {response.json()}")
                
                # Test 4: Upload a test report (if we have a file)
                print("\n4. Testing POST /api/reports/ (file upload)...")
                
                # Create a simple test file
                test_file_content = b"This is a test medical report content"
                files = {'file': ('test_report.txt', test_file_content, 'text/plain')}
                data = {
                    'report_type': 'Blood Report',
                    'notes': 'Test report uploaded via API test'
                }
                
                response = requests.post(f"{BASE_URL}/reports/", 
                                       files=files, 
                                       data=data, 
                                       headers=headers)
                print(f"Status: {response.status_code}")
                print(f"Response: {response.json()}")
                
                # If upload successful, test deletion
                if response.status_code == 201:
                    report_data = response.json()
                    if report_data.get('success') and report_data.get('data'):
                        report_id = report_data['data'].get('id')
                        if report_id:
                            print(f"\n5. Testing DELETE /api/reports/{report_id}/")
                            response = requests.delete(f"{BASE_URL}/reports/{report_id}/", headers=headers)
                            print(f"Status: {response.status_code}")
                            print(f"Response: {response.json()}")
        else:
            print(f"✗ Login failed: {response.status_code}")
            print(f"Response: {response.json()}")
    else:
        print("Skipping authentication tests")
    
    # Test 6: Check Swagger documentation
    print("\n6. Testing Swagger documentation...")
    response = requests.get(f"{BASE_URL.replace('/api', '')}/swagger.json")
    if response.status_code == 200:
        swagger_data = response.json()
        report_paths = [path for path in swagger_data.get('paths', {}).keys() if 'reports' in path]
        print(f"✓ Swagger accessible. Report endpoints: {report_paths}")
    else:
        print(f"✗ Swagger not accessible: {response.status_code}")

if __name__ == "__main__":
    test_reports_api()
