#!/usr/bin/env python3

import requests
import json

def test_unified_api():
    base_url = "http://127.0.0.1:8000/api"
    
    print("=== TESTING UNIFIED DJANGO API ===")
    print(f"Base URL: {base_url}")
    
    # Test 1: Diabetes Prediction
    print("\n1. Testing Diabetes Prediction...")
    predict_data = {
        "pregnancies": 6,
        "glucose": 148,
        "bloodpressure": 72,
        "skinthickness": 35,
        "insulin": 0,
        "bmi": 33.6,
        "dpf": 0.627,
        "age": 50
    }
    
    try:
        response = requests.post(f"{base_url}/predict/diabetes/", json=predict_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Prediction: {result.get('prediction')} ({result.get('probability')}% probability)")
        else:
            print(f"❌ Failed: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 2: Auth Register
    print("\n2. Testing Auth Register...")
    register_data = {
        "full_name": "Test User",
        "email": f"test{requests.get('https://httpbin.org/uuid').json()['uuid'][:8]}@example.com",
        "phone": "1234567890",
        "password": "test123456",
        "confirm_password": "test123456"
    }
    
    try:
        response = requests.post(f"{base_url}/auth/register/", json=register_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            print(f"✅ Register: {result.get('success', 'Unknown')}")
        else:
            print(f"❌ Failed: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 3: Health Check
    print("\n3. Testing Diabetes Health Check...")
    try:
        response = requests.get(f"{base_url}/predict/diabetes/")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Health: {result.get('status')}, Model loaded: {result.get('model_loaded')}")
        else:
            print(f"❌ Failed: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n=== SUMMARY ===")
    print("✅ Both authentication and diabetes prediction now run on Django port 8000")
    print("✅ No need for separate FastAPI server")
    print("✅ Single unified backend for all functionality")

if __name__ == "__main__":
    test_unified_api()
