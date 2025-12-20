import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Party Planner API"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecretkey")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI Config
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    ACTIVE_AI_PROVIDER: str = os.getenv("ACTIVE_AI_PROVIDER", "mock")
    
    # Product Search APIs
    SERP_API_KEY: str = os.getenv("SERP_API_KEY", "")
    RAPIDAPI_KEY: str = os.getenv("RAPIDAPI_KEY", "")
    WALMART_API_HOST: str = os.getenv("WALMART_API_HOST", "walmart28.p.rapidapi.com")
    AMAZON_API_HOST: str = os.getenv("AMAZON_API_HOST", "real-time-amazon-data.p.rapidapi.com")

    # eBay API
    EBAY_CLIENT_ID: str = os.getenv("EBAY_CLIENT_ID", "")
    EBAY_CLIENT_SECRET: str = os.getenv("EBAY_CLIENT_SECRET", "")

    class Config:
        env_file = "backend/.env"

settings = Settings()
