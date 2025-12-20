from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.db_models import RoomDB, PartyPlanDB
from backend.database import get_db
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()

class RoomCreate(BaseModel):
    name: str
    description: Optional[str] = None
    theme: Optional[str] = None

class Room(BaseModel):
    id: int
    party_plan_id: int
    name: str
    description: Optional[str]
    theme: Optional[str]
    image_url: Optional[str]
    
    class Config:
        from_attributes = True

@router.post("/{plan_id}/rooms", response_model=Room)
async def add_room(plan_id: int, room: RoomCreate, db: Session = Depends(get_db)):
    # Verify plan exists
    plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    db_room = RoomDB(
        party_plan_id=plan_id,
        name=room.name,
        description=room.description,
        theme=room.theme
    )
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    return db_room

@router.get("/{plan_id}/rooms", response_model=List[Room])
async def get_rooms(plan_id: int, db: Session = Depends(get_db)):
    rooms = db.query(RoomDB).filter(RoomDB.party_plan_id == plan_id).all()
    return rooms

@router.delete("/{plan_id}/rooms/{room_id}")
async def delete_room(plan_id: int, room_id: int, db: Session = Depends(get_db)):
    room = db.query(RoomDB).filter(
        RoomDB.id == room_id,
        RoomDB.party_plan_id == plan_id
    ).first()
    
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    db.delete(room)
    db.commit()
    return {"message": "Room deleted successfully"}
