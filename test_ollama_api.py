import requests
import json
import time
from typing import Dict, Any

# Base URL for the API
BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_root():
    """Test root endpoint"""
    print("\nTesting root endpoint...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Root Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_list_models():
    """Test listing models"""
    print("\nTesting list models endpoint...")
    response = requests.get(f"{BASE_URL}/api/tags")
    print(f"List Models Status: {response.status_code}")
    if response.status_code == 200:
        models = response.json()
        print(f"Found {len(models.get('models', []))} models")
        for model in models.get('models', [])[:3]:  # Show first 3 models
            print(f"  - {model.get('name', 'Unknown')}")
    else:
        print(f"Error: {response.text}")
    return response.status_code == 200

def test_show_model(model_name: str = "rsb:latest"):
    """Test showing model information"""
    print(f"\nTesting show model endpoint for {model_name}...")
    payload = {"model": model_name}
    response = requests.post(f"{BASE_URL}/api/show", json=payload)
    print(f"Show Model Status: {response.status_code}")
    if response.status_code == 200:
        info = response.json()
        print(f"Model: {info.get('modelfile', 'No modelfile info')[:100]}...")
    else:
        print(f"Error: {response.text}")
    return response.status_code == 200

def test_generate_simple(model_name: str = "rsb:latest"):
    """Test simple text generation (non-streaming)"""
    print(f"\nTesting generate endpoint with {model_name}...")
    payload = {
        "model": model_name,
        "prompt": "What is numerology?",
        "stream": False
    }
    response = requests.post(f"{BASE_URL}/api/generate", json=payload)
    print(f"Generate Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Response: {result.get('response', 'No response')[:100]}...")
    else:
        print(f"Error: {response.text}")
    return response.status_code == 200

def test_chat_simple(model_name: str = "rsb:latest"):
    """Test simple chat (non-streaming)"""
    print(f"\nTesting chat endpoint with {model_name}...")
    payload = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": "What is my life path number if I was born on 01/15/1990?"}
        ],
        "stream": False
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=payload)
    print(f"Chat Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Response: {result.get('response', 'No response')[:100]}...")
    else:
        print(f"Error: {response.text}")
    return response.status_code == 200

def test_copy_model():
    """Test copying a model"""
    print("\nTesting copy model endpoint...")
    payload = {
        "source": "rsb:latest",
        "destination": "rsb:test-copy"
    }
    response = requests.post(f"{BASE_URL}/api/copy", json=payload)
    print(f"Copy Status: {response.status_code}")
    if response.status_code == 200:
        print("Model copied successfully")
    else:
        print(f"Error: {response.text}")
    return response.status_code == 200

def test_delete_model():
    """Test deleting a model"""
    print("\nTesting delete model endpoint...")
    payload = {
        "model": "rsb:test-copy"
    }
    response = requests.post(f"{BASE_URL}/api/delete", json=payload)
    print(f"Delete Status: {response.status_code}")
    if response.status_code == 200:
        print("Model deleted successfully")
    else:
        print(f"Error: {response.text}")
    return response.status_code == 200

def test_version():
    """Test version endpoint"""
    print("\nTesting version endpoint...")
    response = requests.get(f"{BASE_URL}/api/version")
    print(f"Version Status: {response.status_code}")
    if response.status_code == 200:
        version_info = response.json()
        print(f"Version: {version_info}")
    else:
        print(f"Error: {response.text}")
    return response.status_code == 200

def test_running_models():
    """Test listing running models"""
    print("\nTesting running models endpoint...")
    response = requests.get(f"{BASE_URL}/api/ps")
    print(f"Running Models Status: {response.status_code}")
    if response.status_code == 200:
        models = response.json()
        print(f"Running models: {models}")
    else:
        print(f"Error: {response.text}")
    return response.status_code == 200

def run_all_tests():
    """Run all tests"""
    print("=" * 50)
    print("OLLAMA API TEST SUITE")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health),
        ("Root Endpoint", test_root),
        ("List Models", test_list_models),
        ("Show Model", test_show_model),
        ("Generate Text", test_generate_simple),
        ("Chat", test_chat_simple),
        ("Version", test_version),
        ("Running Models", test_running_models),
        ("Copy Model", test_copy_model),
        ("Delete Model", test_delete_model),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, "PASS" if result else "FAIL"))
        except Exception as e:
            print(f"Error in {test_name}: {e}")
            results.append((test_name, "ERROR"))
        
        time.sleep(1)  # Small delay between tests
    
    print("\n" + "=" * 50)
    print("TEST RESULTS")
    print("=" * 50)
    for test_name, status in results:
        print(f"{test_name:<20} {status}")
    
    passed = sum(1 for _, status in results if status == "PASS")
    total = len(results)
    print(f"\nPassed: {passed}/{total}")

if __name__ == "__main__":
    run_all_tests()