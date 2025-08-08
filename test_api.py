#!/usr/bin/env python3
"""
Test script to make API calls and show responses
"""
import requests
import json

def test_api():
    """Test the RAG API endpoints"""
    
    base_url = "http://localhost:8002"
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer 926344ca505910f06ad9291fea904c3e6a5bb13c705b2287b8b8de36e2a870e9"
    }
    
    print("🧪 Testing RAG API...")
    print("=" * 50)
    
    # Test 1: Health Check
    print("\n1️⃣ Testing Health Check...")
    try:
        response = requests.post(f"{base_url}/", headers=headers, json={})
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        print(f"JSON: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 2: RAG Query with Multiple Questions
    print("\n2️⃣ Testing RAG Query with Multiple Questions...")
    try:
        payload = {
            "documents": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D",
            "questions": [
                "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
                "What is the waiting period for pre-existing diseases (PED) to be covered?",
                "Does this policy cover maternity expenses, and what are the conditions?"
            ],
            "window_size": 1000,
            "overlap_size": 200
        }
        response = requests.post(f"{base_url}/hackrx/run", headers=headers, json=payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        if response.status_code == 200:
            print(f"JSON: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 3: Full Question Set
    print("\n3️⃣ Testing Full Question Set...")
    try:
        payload = {
            "documents": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D",
            "questions": [
                "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
                "What is the waiting period for pre-existing diseases (PED) to be covered?",
                "Does this policy cover maternity expenses, and what are the conditions?",
                "What is the waiting period for cataract surgery?",
                "Are the medical expenses for an organ donor covered under this policy?",
                "What is the No Claim Discount (NCD) offered in this policy?",
                "Is there a benefit for preventive health check-ups?",
                "How does the policy define a 'Hospital'?",
                "What is the extent of coverage for AYUSH treatments?",
                "Are there any sub-limits on room rent and ICU charges for Plan A?"
            ]
        }
        response = requests.post(f"{base_url}/hackrx/run", headers=headers, json=payload)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Total answers: {len(result.get('answers', []))}")
            print("First 3 answers:")
            for i, answer in enumerate(result.get('answers', [])[:3]):
                print(f"  A{i+1}: {answer[:200]}...")
        else:
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api() 