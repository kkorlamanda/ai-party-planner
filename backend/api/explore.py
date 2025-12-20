from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import  desc, func
from typing import List, Optional
from backend.database import get_db
from backend.db_models import PartyPlanDB, UserDB, UserLikeDB, CommentDB
from backend.models import ExplorePartyPlan
from backend.core.auth import get_current_user
from pydantic import BaseModel

router = APIRouter()

class CommentCreate(BaseModel):
    content: str

class CommentResponse(BaseModel):
    id: int
    content: str
    user_id: int
    username: str
    created_at: str
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[ExplorePartyPlan])
async def get_explore_catalog(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, le=100),
    theme: Optional[str] = None,
    min_budget: Optional[float] = None,
    max_budget: Optional[float] = None,
    sort_by: str = Query("popular", regex="^(popular|recent)$"),
    db: Session = Depends(get_db)
):
    """Get public party plans for explore catalog"""
    query = db.query(PartyPlanDB).filter(PartyPlanDB.is_public == True)
    
    # Apply filters
    if theme:
        query = query.filter(PartyPlanDB.theme.ilike(f"%{theme}%"))
    
    if min_budget is not None:
        query = query.filter(PartyPlanDB.budget >= min_budget)
    
    if max_budget is not None:
        query = query.filter(PartyPlanDB.budget <= max_budget)
    
    # Apply sorting
    if sort_by == "popular":
        query = query.order_by(desc(PartyPlanDB.likes))
    else:  # recent
        query = query.order_by(desc(PartyPlanDB.created_at))
    
    plans = query.offset(skip).limit(limit).all()
    
    # Convert to public-safe format
    result = []
    for plan in plans:
        owner = db.query(UserDB).filter(UserDB.id == plan.owner_id).first()
        plan_dict = {
            "id": plan.id,
            "title": plan.title,
            "description": plan.description,
            "theme": plan.theme,
            "num_guests": plan.num_guests,
            "budget": plan.budget,
            "currency": plan.currency,
            "image_urls": plan.image_urls or [],
            "real_party_photos": plan.real_party_photos or [],
            "likes": plan.likes,
            "shares": plan.shares,
            "status": plan.status,
            "created_at": plan.created_at,
            "owner_username": owner.username if owner else "Unknown"
        }
        result.append(ExplorePartyPlan(**plan_dict))
    
    return result


@router.post("/{plan_id}/like")
async def toggle_like(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Like or unlike a party plan"""
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    if not plan.is_public:
        raise HTTPException(status_code=403, detail="Plan is not public")
    
    # Check if already liked
    existing_like = db.query(UserLikeDB).filter(
        UserLikeDB.user_id == current_user["id"],
        UserLikeDB.party_plan_id == plan_id
    ).first()
    
    if existing_like:
        # Unlike
        db.delete(existing_like)
        plan.likes = max(0, plan.likes - 1)
        is_liked = False
    else:
        # Like
        new_like = UserLikeDB(user_id=current_user["id"], party_plan_id=plan_id)
        db.add(new_like)
        plan.likes += 1
        is_liked = True
    
    db.commit()
    db.refresh(plan)
    
    return {"is_liked": is_liked, "total_likes": plan.likes}


@router.post("/{plan_id}/comment", response_model=CommentResponse)
async def add_comment(
    plan_id: int,
    comment: CommentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Add a comment to a party plan"""
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    if not plan.is_public:
        raise HTTPException(status_code=403, detail="Plan is not public")
    
    new_comment = CommentDB(
        party_plan_id=plan_id,
        user_id=current_user["id"],
        content=comment.content
    )
    
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    
    return CommentResponse(
        id=new_comment.id,
        content=new_comment.content,
        user_id=new_comment.user_id,
        username=current_user["username"],
        created_at=new_comment.created_at.isoformat()
    )


@router.get("/{plan_id}/comments", response_model=List[CommentResponse])
async def get_comments(
    plan_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    db: Session = Depends(get_db)
):
    """Get all comments for a party plan"""
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    
    if not plan or not plan.is_public:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    comments = db.query(CommentDB).join(UserDB).filter(
        CommentDB.party_plan_id == plan_id
    ).order_by(desc(CommentDB.created_at)).offset(skip).limit(limit).all()
    
    result = []
    for comment in comments:
        user = db.query(UserDB).filter(UserDB.id == comment.user_id).first()
        result.append(CommentResponse(
            id=comment.id,
            content=comment.content,
            user_id=comment.user_id,
            username=user.username if user else "Unknown",
            created_at=comment.created_at.isoformat()
        ))
    
    return result
