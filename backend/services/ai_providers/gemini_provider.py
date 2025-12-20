import os
import base64
import tempfile
from pathlib import Path
from typing import List, Dict, Any
from backend.services.ai_providers.base import BaseAIProvider
import google.generativeai as genai
import json

class GeminiProvider(BaseAIProvider):
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        # Use the model name specified by user for text
        self.text_model = genai.GenerativeModel('gemini-3-pro-preview')
        # Use Nano Banana Pro for image generation
        self.image_model = genai.GenerativeModel('gemini-3-pro-image-preview')

    async def generate_text(self, prompt: str) -> str:
        try:
            # Add system instruction as part of the prompt
            full_prompt = f"You are a helpful party planning assistant. {prompt}"
            response = await self.text_model.generate_content_async(full_prompt)
            return response.text
        except Exception as e:
            error_msg = str(e)
            print(f"Gemini Error: {error_msg}")
            return f"Error generating text with Gemini: {error_msg}"

    async def generate_image(self, prompt: str) -> str:
        """Generate image using Gemini Nano Banana"""
        try:
            print(f"🎨 Generating image with Nano Banana: {prompt}")
            
            # Generate image using Nano Banana
            response = await self.image_model.generate_content_async(prompt)
            
            # Extract image data from response
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                
                if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                    for part in candidate.content.parts:
                        # Check for inline_data (image)
                        if hasattr(part, 'inline_data'):
                            image_data = part.inline_data.data
                            mime_type = part.inline_data.mime_type
                            
                            # Determine file extension
                            ext = mime_type.split('/')[-1] if '/' in mime_type else 'png'
                            
                            # Create images directory if it doesn't exist
                            images_dir = Path("backend/generated_images")
                            images_dir.mkdir(exist_ok=True)
                            
                            # Generate unique filename
                            import uuid
                            filename = f"party_{uuid.uuid4().hex[:8]}.{ext}"
                            filepath = images_dir / filename
                            
                            # Save image
                            with open(filepath, 'wb') as f:
                                f.write(image_data)
                            
                            # Return relative URL path
                            image_url = f"/images/{filename}"
                            print(f"✅ Image generated and saved: {image_url}")
                            return image_url
            
            # If we get here, no image was generated
            print("⚠️  No image data in response")
            return "https://via.placeholder.com/512?text=Image+Generation+Failed"
            
        except Exception as e:
            error_msg = str(e)
            print(f"Nano Banana Error: {error_msg}")
            return f"https://via.placeholder.com/512?text=Error:+{error_msg[:20]}"

    async def get_suggestions(self, category: str, context: str) -> List[Dict[str, Any]]:
        try:
            prompt = f"Suggest 3 {category} for a party with context: '{context}'. Return ONLY a JSON array of objects with keys: name, price (number), description, location (if applicable). Do not include markdown formatting."
            response = await self.text_model.generate_content_async(prompt)
            text = response.text
            # Clean up potential markdown code blocks
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            
            text = text.strip()
            data = json.loads(text)
            if isinstance(data, list):
                return data
            return []
        except Exception as e:
            print(f"Gemini Suggestion Error: {e}")
            return []
