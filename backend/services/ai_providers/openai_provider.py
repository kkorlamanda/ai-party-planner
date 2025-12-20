import os
from typing import List, Dict, Any
from backend.services.ai_providers.base import BaseAIProvider
from openai import AsyncOpenAI
import json

class OpenAIProvider(BaseAIProvider):
    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(api_key=api_key)

    async def generate_text(self, prompt: str) -> str:
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful party planning assistant."},
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            return f"Error generating text with OpenAI: {str(e)}"

    async def generate_image(self, prompt: str) -> str:
        try:
            response = await self.client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                quality="standard",
                n=1,
            )
            return response.data[0].url or ""
        except Exception as e:
            return f"Error generating image with OpenAI: {str(e)}"

    async def get_suggestions(self, category: str, context: str) -> List[Dict[str, Any]]:
        try:
            prompt = f"Suggest 3 {category} for a party with context: '{context}'. Return ONLY a JSON array of objects with keys: name, price (number), description, location (if applicable)."
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a JSON generator. Output only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            if content:
                data = json.loads(content)
                # Handle potential different root keys if the model wraps the array
                if isinstance(data, list):
                    return data
                elif isinstance(data, dict):
                    # Look for the first list value
                    for key, value in data.items():
                        if isinstance(value, list):
                            return value
            return []
        except Exception as e:
            print(f"OpenAI Suggestion Error: {e}")
            return []
