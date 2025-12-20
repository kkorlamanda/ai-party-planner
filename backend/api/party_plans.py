from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.database import get_db
from backend.db_models import PartyPlanDB, UserDB
from backend.models import (
    PartyPlanCreate,
    PartyPlanUpdate,
    PartyPlan,
    ExplorePartyPlan
)
from backend.core.auth import get_current_user
from datetime import datetime

router = APIRouter()

@router.post("/", response_model=PartyPlan)
async def create_party_plan(
    plan: PartyPlanCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new party plan"""
    db_plan = PartyPlanDB(
        owner_id=current_user["id"],
        title=plan.title,
        description=plan.description,
        theme=plan.theme,
        num_guests=plan.num_guests,
        budget=plan.budget,
        currency=plan.currency,
        event_date=plan.event_date,
        location=plan.location,
        preferences=plan.preferences,
        chat_context=plan.chat_context,
        ai_response_raw=plan.ai_response_raw,
        ai_response_sections=plan.ai_response_sections,
    )
    
    db.add(db_plan)
    db.commit()
    db.refresh(db_plan)
    return db_plan


@router.get("/history", response_model=List[PartyPlan])
async def get_user_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, le=100),
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get current user's party plan history"""
    query = db.query(PartyPlanDB).filter(PartyPlanDB.owner_id == current_user["id"])
    
    if status:
        query = query.filter(PartyPlanDB.status == status)
    
    plans = query.order_by(PartyPlanDB.created_at.desc()).offset(skip).limit(limit).all()
    return plans


@router.get("/{plan_id}", response_model=PartyPlan)
async def get_party_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get details of a specific party plan"""
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    # Check ownership or public status
    if plan.owner_id != current_user["id"] and not plan.is_public:
        raise HTTPException(status_code=403, detail="Not authorized to view this plan")
    
    return plan


@router.put("/{plan_id}", response_model=PartyPlan)
async def update_party_plan(
    plan_id: int,
    plan_update: PartyPlanUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update an existing party plan"""
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    if plan.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to update this plan")
    
    # Update fields
    update_data = plan_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(plan, field, value)
    
    plan.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(plan)
    return plan


@router.delete("/{plan_id}")
async def delete_party_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Delete a party plan"""
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    if plan.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to delete this plan")
    
    db.delete(plan)
    db.commit()
    return {"message": "Party plan deleted successfully"}


@router.post("/{plan_id}/photos")
async def upload_party_photo(
    plan_id: int,
    photo_url: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Add a real party photo to a plan"""
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    if plan.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if not plan.real_party_photos:
        plan.real_party_photos = []
    
    plan.real_party_photos.append(photo_url)
    db.commit()
    db.refresh(plan)
    
    return {"message": "Photo added successfully", "photos": plan.real_party_photos}
