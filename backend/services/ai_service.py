from backend.core.config import settings
from backend.services.ai_providers.base import BaseAIProvider
from backend.services.ai_providers.mock_provider import MockAIProvider
from backend.services.ai_providers.openai_provider import OpenAIProvider
from backend.services.ai_providers.gemini_provider import GeminiProvider

class AIService:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AIService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self.providers = {
            "mock": MockAIProvider(),
        }
        
        if settings.OPENAI_API_KEY:
            self.providers["openai"] = OpenAIProvider(settings.OPENAI_API_KEY)
            
        if settings.GEMINI_API_KEY:
            self.providers["gemini"] = GeminiProvider(settings.GEMINI_API_KEY)
            
        self.active_provider_name = settings.ACTIVE_AI_PROVIDER
        if self.active_provider_name not in self.providers:
            print(f"Warning: Provider '{self.active_provider_name}' not found. Falling back to 'mock'.")
            self.active_provider_name = "mock"

    def set_provider(self, provider_name: str):
        if provider_name in self.providers:
            self.active_provider_name = provider_name
            return True
        return False

    def get_active_provider(self) -> BaseAIProvider:
        return self.providers.get(self.active_provider_name, self.providers["mock"])

    async def generate_response(self, prompt: str) -> str:
        return await self.get_active_provider().generate_text(prompt)
    
    async def generate_text(self, prompt: str) -> str:
        """Alias for generate_response for consistency"""
        return await self.generate_response(prompt)

    async def generate_image(self, prompt: str) -> str:
        return await self.get_active_provider().generate_image(prompt)

    async def get_suggestions(self, category: str, context: str) -> list:
        return await self.get_active_provider().get_suggestions(category, context)
