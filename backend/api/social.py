from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.db_models import CommentDB, RatingDB
from backend.database import get_db
from pydantic import BaseModel
from typing import List

router = APIRouter()

# Mock user dependency
def get_current_user():
    return {"id": 1, "username": "demo_user"}

# Pydantic models for request/response
class CommentCreate(BaseModel):
    content: str

class Comment(BaseModel):
    id: int
    user_id: int
    content: str
    
    class Config:
        from_attributes = True

class RatingCreate(BaseModel):
    score: int  # 1-5

class Rating(BaseModel):
    id: int
    user_id: int
    score: int
    
    class Config:
        from_attributes = True

# Comment endpoints
@router.post("/{plan_id}/comments", response_model=Comment)
async def add_comment(plan_id: int, comment: CommentCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_comment = CommentDB(
        party_plan_id=plan_id,
        user_id=current_user["id"],
        content=comment.content
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment

@router.get("/{plan_id}/comments", response_model=List[Comment])
async def get_comments(plan_id: int, db: Session = Depends(get_db)):
    comments = db.query(CommentDB).filter(CommentDB.party_plan_id == plan_id).all()
    return comments

# Rating endpoints
@router.post("/{plan_id}/ratings", response_model=Rating)
async def add_rating(plan_id: int, rating: RatingCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if rating.score < 1 or rating.score > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    # Check if user already rated
    existing = db.query(RatingDB).filter(
        RatingDB.party_plan_id == plan_id,
        RatingDB.user_id == current_user["id"]
    ).first()
    
    if existing:
        existing.score = rating.score
        db.commit()
        db.refresh(existing)
        return existing
    
    db_rating = RatingDB(
        party_plan_id=plan_id,
        user_id=current_user["id"],
        score=rating.score
    )
    db.add(db_rating)
    db.commit()
    db.refresh(db_rating)
    return db_rating

@router.get("/{plan_id}/ratings/average")
async def get_average_rating(plan_id: int, db: Session = Depends(get_db)):
    ratings = db.query(RatingDB).filter(RatingDB.party_plan_id == plan_id).all()
    if not ratings:
        return {"average": 0, "count": 0}
    
    avg = sum(r.score for r in ratings) / len(ratings)
    return {"average": round(avg, 2), "count": len(ratings)}
