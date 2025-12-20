from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.ai_service import AIService
from typing import List

router = APIRouter()
ai_service = AIService()

class ProviderConfig(BaseModel):
    provider: str

@router.get("/provider")
async def get_active_provider():
    return {
        "active_provider": ai_service.active_provider_name,
        "available_providers": list(ai_service.providers.keys())
    }

@router.post("/provider")
async def set_active_provider(config: ProviderConfig):
    success = ai_service.set_provider(config.provider)
    if not success:
        raise HTTPException(status_code=400, detail=f"Provider '{config.provider}' not found or not configured.")
    return {"message": f"Switched to provider: {config.provider}"}
