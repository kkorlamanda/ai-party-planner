#!/usr/bin/env python3
"""
Direct test of Nano Banana in Gemini Provider
"""
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

# Import the provider
from backend.services.ai_providers.gemini_provider import GeminiProvider

async def test():
    print("=" * 80)
    print("🧪 Direct Test of Nano Banana in Gemini Provider")
    print("=" * 80)
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ No GEMINI_API_KEY found")
        return
    
    provider = GeminiProvider(api_key)
    
    print("\n📸 Generating image...")
    prompt = "A vibrant birthday party with colorful balloons"
    
    try:
        image_url = await provider.generate_image(prompt)
        print(f"\n✅ Image generated!")
        print(f"URL: {image_url}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    asyncio.run(test())
