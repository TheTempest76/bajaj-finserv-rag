#!/usr/bin/env python3
"""
Script to call the RAG API and print out the answers array
"""
import requests
import json

def print_answers():
    """Call the API and print the answers array"""
    
    base_url = "http://localhost:8004"
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer 926344ca505910f06ad9291fea904c3e6a5bb13c705b2287b8b8de36e2a870e9"
    }
    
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
    
    try:
        print("🔄 Calling RAG API...")
        response = requests.post(f"{base_url}/hackrx/run", headers=headers, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            answers = result.get('answers', [])
            
            print(f"\n📋 ANSWERS ARRAY ({len(answers)} answers):")
            print("=" * 80)
            
            for i, answer in enumerate(answers, 1):
                print(f"\n{i}. {answer}")
                print("-" * 80)
            
            print(f"\n✅ Successfully retrieved {len(answers)} answers!")
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print_answers()
