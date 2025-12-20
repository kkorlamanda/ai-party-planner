import random
from typing import List, Dict, Any
from backend.services.ai_providers.base import BaseAIProvider

class MockAIProvider(BaseAIProvider):
    async def generate_text(self, prompt: str) -> str:
        prompt_lower = prompt.lower()
        if "theme" in prompt_lower:
            return "[MOCK] How about a 'Space Odyssey' theme? It's futuristic and fun!"
        elif "food" in prompt_lower:
            return "[MOCK] For a space theme, you could serve 'Galaxy Cupcakes' and 'Rocket Dogs'."
        elif "music" in prompt_lower:
            return "[MOCK] I recommend a playlist with David Bowie, Elton John, and some synth-wave tracks."
        else:
            return f"[MOCK] That's a great idea! Tell me more about your preferences for '{prompt}'."

    async def generate_image(self, prompt: str) -> str:
        width = 512
        height = 512
        seed = random.randint(1, 1000)
        return f"https://picsum.photos/seed/{seed}/{width}/{height}"

    async def get_suggestions(self, category: str, context: str) -> List[Dict[str, Any]]:
        if category == "products":
            return [
                {"name": "[MOCK] Space Helmet", "price": 25.0, "description": "Plastic helmet for costumes"},
                {"name": "[MOCK] Star Projector", "price": 45.0, "description": "Projects stars on the ceiling"},
            ]
        elif category == "venues":
            return [
                {"name": "[MOCK] Planetarium Hall", "location": "Downtown", "price": 500},
                {"name": "[MOCK] Rooftop Garden", "location": "Uptown", "price": 300},
            ]
        return []
