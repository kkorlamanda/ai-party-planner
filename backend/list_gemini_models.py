#!/usr/bin/env python3
"""
List all available Gemini models
"""
import os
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
print("🔍 Available Gemini Models")
print("=" * 80)

# List all models
models = genai.list_models()

print(f"\nFound {len(list(genai.list_models()))} models:\n")

for model in models:
    print(f"📦 Model: {model.name}")
    print(f"   Display Name: {model.display_name}")
    print(f"   Description: {model.description}")
    
    # Check supported generation methods
    if hasattr(model, 'supported_generation_methods'):
        print(f"   Supported Methods: {', '.join(model.supported_generation_methods)}")
    
    # Check if it supports image generation
    if 'image' in model.name.lower() or 'imagen' in model.name.lower():
        print(f"   ⭐ IMAGE GENERATION MODEL!")
    
    print()

print("=" * 80)
