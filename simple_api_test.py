#!/usr/bin/env python3
"""
Simple test for the Reports API without authentication
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8001/api"

def test_reports_endpoints():
    print("=== Testing Reports API Endpoints ===")
    
    # Test 1: Check if reports endpoint requires authentication
    print("\n1. Testing GET /api/reports/ without authentication...")
    response = requests.get(f"{BASE_URL}/reports/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 2: Check if POST requires authentication
    print("\n2. Testing POST /api/reports/ without authentication...")
    test_file_content = b"This is a test medical report content"
    files = {'file': ('test_report.txt', test_file_content, 'text/plain')}
    data = {
        'report_type': 'Blood Report',
        'notes': 'Test report uploaded via API test'
    }
    
    response = requests.post(f"{BASE_URL}/reports/", files=files, data=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 3: Check if DELETE requires authentication
    print("\n3. Testing DELETE /api/reports/1/ without authentication...")
    response = requests.delete(f"{BASE_URL}/reports/1/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 4: Check Swagger documentation
    print("\n4. Testing Swagger documentation...")
    response = requests.get(f"{BASE_URL.replace('/api', '')}/swagger.json")
    if response.status_code == 200:
        swagger_data = response.json()
        report_paths = [path for path in swagger_data.get('paths', {}).keys() if 'reports' in path]
        print(f"✓ Swagger accessible. Report endpoints: {report_paths}")
        
        # Show details of report endpoints
        for path in report_paths:
            methods = list(swagger_data['paths'][path].keys())
            print(f"  {path}: {methods}")
    else:
        print(f"✗ Swagger not accessible: {response.status_code}")
    
    # Test 5: Check if backend is running
    print("\n5. Testing backend health...")
    response = requests.get(f"{BASE_URL.replace('/api', '')}/admin/")
    print(f"Admin panel status: {response.status_code}")

if __name__ == "__main__":
    test_reports_endpoints()
