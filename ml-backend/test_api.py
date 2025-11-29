#!/usr/bin/env python3

import requests
import json

# Test the FastAPI endpoint
def test_api():
    url = "http://127.0.0.1:8000/predict"
    
    # Test data (typical high-risk case)
    test_data = {
        "pregnancies": 6,
        "glucose": 148,
        "bloodpressure": 72,
        "skinthickness": 35,
        "insulin": 0,
        "bmi": 33.6,
        "dpf": 0.627,
        "age": 50
    }
    
    print("Testing API endpoint...")
    print(f"URL: {url}")
    print(f"Test data: {json.dumps(test_data, indent=2)}")
    
    try:
        response = requests.post(url, json=test_data)
        print(f"Status code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Prediction: {result.get('prediction')}")
            print(f"Probability: {result.get('probability')}%")
            print("✅ API test successful!")
        else:
            print(f"❌ API test failed with status {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure the FastAPI server is running on http://127.0.0.1:8000")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_api()
