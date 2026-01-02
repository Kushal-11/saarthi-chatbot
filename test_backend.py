#!/usr/bin/env python3
"""
Quick test script to verify the backend is working correctly.
Run this after starting the FastAPI server.
"""

import requests
import json

def test_health():
    """Test the health endpoint"""
    try:
        response = requests.get("http://localhost:8000/health")
        print("[OK] Health Check:")
        print(json.dumps(response.json(), indent=2))
        return True
    except Exception as e:
        print(f"[ERROR] Health check failed: {e}")
        return False

def test_chat():
    """Test the chat endpoint"""
    try:
        response = requests.post(
            "http://localhost:8000/chat",
            json={"user_message": "What is the meaning of life?"},
            headers={"Content-Type": "application/json"}
        )
        print("\n[OK] Chat Test:")
        if response.status_code == 200:
            data = response.json()
            print(f"Reply: {data.get('reply', '')[:100]}...")
            print(f"Source: {data.get('source', '')[:100]}...")
            return True
        else:
            print(f"[ERROR] Error: {response.status_code}")
            print(response.text)
            return False
    except Exception as e:
        print(f"[ERROR] Chat test failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing Saarthi Backend...\n")
    health_ok = test_health()
    if health_ok:
        test_chat()
    else:
        print("\n[WARNING] Backend is not running. Start it with: uvicorn main:app --reload --port 8000")

