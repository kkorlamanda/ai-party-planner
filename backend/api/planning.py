from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.models import PartyPlanCreate, PartyPlan
from backend.db_models import PartyPlanDB, UserDB
from backend.database import get_db
from typing import List
from datetime import datetime

router = APIRouter()

# Mock user dependency (replace with real auth later)
def get_current_user():
    return {"id": 1, "username": "demo_user"}

@router.post("/", response_model=PartyPlan)
async def create_party_plan(plan: PartyPlanCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_plan = PartyPlanDB(
        owner_id=current_user["id"],
        title=plan.title,
        description=plan.description,
        budget=plan.budget,
        currency=plan.currency,
        event_date=plan.event_date,
        location=plan.location,
        preferences=plan.preferences
    )
    db.add(db_plan)
    db.commit()
    db.refresh(db_plan)
    return db_plan

@router.get("/", response_model=List[PartyPlan])
async def list_party_plans(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    plans = db.query(PartyPlanDB).filter(PartyPlanDB.owner_id == current_user["id"]).all()
    return plans

@router.get("/{plan_id}", response_model=PartyPlan)
async def get_party_plan(plan_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id, PartyPlanDB.owner_id == current_user["id"]).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    return plan

@router.put("/{plan_id}", response_model=PartyPlan)
async def update_party_plan(plan_id: int, plan_update: PartyPlanCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id, PartyPlanDB.owner_id == current_user["id"]).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    for key, value in plan_update.dict().items():
        setattr(plan, key, value)
    
    plan.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(plan)
    return plan

@router.delete("/{plan_id}")
async def delete_party_plan(plan_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id, PartyPlanDB.owner_id == current_user["id"]).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    db.delete(plan)
    db.commit()
    return {"message": "Party plan deleted successfully"}

# Social Features
@router.post("/{plan_id}/like")
async def like_party_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    plan.likes += 1
    db.commit()
    return {"likes": plan.likes}

@router.post("/{plan_id}/share")
async def share_party_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    plan.shares += 1
    db.commit()
    return {"shares": plan.shares, "share_url": f"/plans/{plan_id}"}
