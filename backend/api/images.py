from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.db_models import PartyPlanDB
from backend.database import get_db
from backend.services.ai_service import AIService
from pydantic import BaseModel
from typing import List

router = APIRouter()
ai_service = AIService()

class ImageGenerateRequest(BaseModel):
    prompt: str
    plan_id: int

class ImageResponse(BaseModel):
    url: str
    prompt: str

@router.post("/generate", response_model=ImageResponse)
async def generate_image(request: ImageGenerateRequest, db: Session = Depends(get_db)):
    """Generate an AI image for party planning"""
    try:
        # Generate image using active AI provider
        image_url = await ai_service.generate_image(request.prompt)
        
        # Save image URL to party plan if plan_id provided
        if request.plan_id:
            plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == request.plan_id).first()
            if plan:
                if not plan.image_urls:
                    plan.image_urls = []
                plan.image_urls.append(image_url)
                db.commit()
        
        return ImageResponse(url=image_url, prompt=request.prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image generation failed: {str(e)}")

@router.get("/plan/{plan_id}", response_model=List[str])
async def get_plan_images(plan_id: int, db: Session = Depends(get_db)):
    """Get all images for a party plan"""
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    if not plan:
        # Return empty list instead of 404 for better UX
        return []
    
    return plan.image_urls or []
