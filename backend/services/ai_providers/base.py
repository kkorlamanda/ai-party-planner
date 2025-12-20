from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseAIProvider(ABC):
    @abstractmethod
    async def generate_text(self, prompt: str) -> str:
        """Generate a text response from the AI model."""
        pass

    @abstractmethod
    async def generate_image(self, prompt: str) -> str:
        """Generate an image URL from the AI model."""
        pass

    @abstractmethod
    async def get_suggestions(self, category: str, context: str) -> List[Dict[str, Any]]:
        """Get structured suggestions (products, venues, etc.)."""
        pass
