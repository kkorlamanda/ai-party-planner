from fastapi import APIRouter, Depends
from typing import List, Dict, Any
from backend.services.ai_service import AIService

router = APIRouter()
ai_service = AIService()

@router.get("/products")
async def get_products(query: str):
    return await ai_service.get_suggestions("products", query)

@router.get("/venues")
async def get_venues(location: str):
    return await ai_service.get_suggestions("venues", location)

@router.get("/decorations")
async def get_decorations(theme: str):
    # Mock logic for decorations since it wasn't in the initial mock service
    return [{"id": 1, "name": f"{theme} Balloons", "theme": theme, "price": 10.0}]
