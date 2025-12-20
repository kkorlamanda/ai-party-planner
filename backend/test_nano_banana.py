#!/usr/bin/env python3
"""
Test Gemini Nano Banana (Image Generation)
"""
import os
import base64
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("❌ ERROR: GEMINI_API_KEY not found in .env file")
    exit(1)

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

print("=" * 80)
print("🎨 Testing Gemini Nano Banana (Image Generation)")
print("=" * 80)

# Test different models
models_to_test = [
    "gemini-3-pro-image-preview",  # Nano Banana Pro
    "gemini-2.5-flash-image",      # Nano Banana
]

test_prompt = "A vibrant birthday party with colorful balloons, decorations, and a cake"

for model_name in models_to_test:
    print(f"\n📦 Testing: {model_name}")
    print("-" * 80)
    
    try:
        model = genai.GenerativeModel(model_name)
        
        print(f"🎯 Prompt: {test_prompt}")
        print("⏳ Generating image...")
        
        response = model.generate_content(test_prompt)
        
        # Check if response contains image data
        if hasattr(response, 'candidates') and response.candidates:
            candidate = response.candidates[0]
            
            if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                for part in candidate.content.parts:
                    # Check for inline_data (image)
                    if hasattr(part, 'inline_data'):
                        print("✅ SUCCESS! Image generated!")
                        
                        # Save the image
                        image_data = part.inline_data.data
                        mime_type = part.inline_data.mime_type
                        
                        # Determine file extension
                        ext = mime_type.split('/')[-1] if '/' in mime_type else 'png'
                        
                        # Create output directory
                        output_dir = Path("backend/test_images")
                        output_dir.mkdir(exist_ok=True)
                        
                        # Save image
                        output_path = output_dir / f"nano_banana_{model_name.split('-')[-1]}.{ext}"
                        
                        with open(output_path, 'wb') as f:
                            f.write(image_data)
                        
                        print(f"💾 Saved to: {output_path}")
                        print(f"📏 Size: {len(image_data)} bytes")
                        print(f"🖼️  MIME type: {mime_type}")
                        
                    elif hasattr(part, 'text'):
                        print(f"📝 Text response: {part.text[:200]}")
            else:
                print("⚠️  No content parts in response")
        else:
            print("⚠️  No candidates in response")
            print(f"Response: {response}")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        print(f"Error type: {type(e).__name__}")

print("\n" + "=" * 80)
print("✅ Test complete!")
print("=" * 80)
