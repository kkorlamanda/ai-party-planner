#!/usr/bin/env python3
"""
Test Nano Banana integration via API
"""
import requests
import json

API_URL = "http://localhost:8000"

print("=" * 80)
print("🧪 Testing Nano Banana Image Generation via API")
print("=" * 80)

# Test image generation
print("\n📸 Testing image generation endpoint...")
response = requests.post(
    f"{API_URL}/api/images/generate",
    json={
        "prompt": "A colorful birthday party with balloons and cake",
        "plan_id": 1
    }
)

print(f"Status Code: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    print(f"✅ SUCCESS!")
    print(f"Image URL: {data['url']}")
    print(f"Prompt: {data['prompt']}")
    
    # Try to access the image
    if data['url'].startswith('/images/'):
        image_url = f"{API_URL}{data['url']}"
        print(f"\n🔗 Full URL: {image_url}")
        
        img_response = requests.get(image_url)
        if img_response.status_code == 200:
            print(f"✅ Image accessible! Size: {len(img_response.content)} bytes")
        else:
            print(f"❌ Image not accessible: {img_response.status_code}")
else:
    print(f"❌ FAILED: {response.text}")

print("\n" + "=" * 80)
