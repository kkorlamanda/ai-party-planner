from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

# User Models
class UserBase(BaseModel):
    email: str
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool = True

    class Config:
        orm_mode = True

# Party Plan Models
class PartyPlanBase(BaseModel):
    title: str
    description: Optional[str] = None
    theme: Optional[str] = None
    num_guests: Optional[int] = None
    budget: float
    currency: str = "USD"
    event_date: Optional[datetime] = None
    location: Optional[str] = None
    preferences: Dict[str, Any] = {}

class PartyPlanCreate(PartyPlanBase):
    """Create a new party plan"""
    chat_context: Dict[str, Any] = {}
    ai_response_raw: Optional[str] = None
    ai_response_sections: Dict[str, Any] = {}

class PartyPlanUpdate(BaseModel):
    """Update an existing party plan"""
    title: Optional[str] = None
    description: Optional[str] = None
    theme: Optional[str] = None
    num_guests: Optional[int] = None
    budget: Optional[float] = None
    event_date: Optional[datetime] = None
    is_public: Optional[bool] = None
    status: Optional[str] = None

class PartyPlan(PartyPlanBase):
    """Full party plan with all fields"""
    id: int
    owner_id: int
    theme: Optional[str] = None
    num_guests: Optional[int] = None
    ai_response_raw: Optional[str] = None
    ai_response_sections: Dict[str, Any] = {}
    chat_context: Dict[str, Any] = {}
    image_urls: List[str] = []
    real_party_photos: List[str] = []
    is_public: bool = False
    likes: int = 0
    shares: int = 0
    status: str = "planning"
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ExplorePartyPlan(BaseModel):
    """Public-safe version for explore catalog (excludes private data)"""
    id: int
    title: str
    description: Optional[str] = None
    theme: Optional[str] = None
    num_guests: Optional[int] = None
    budget: float
    currency: str = "USD"
    image_urls: List[str] = []
    real_party_photos: List[str] = []
    likes: int = 0
    shares: int = 0
    status: str
    created_at: datetime
    owner_username: str  # Show username but not email
    
    class Config:
        from_attributes = True

class RealPartyPhoto(BaseModel):
    """Model for real party photo upload"""
    url: str
    caption: Optional[str] = None
    uploaded_at: datetime = datetime.now()

# Chat Models
class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = datetime.now()

class ChatSession(BaseModel):
    id: str
    messages: List[ChatMessage] = []

# Party Request Context
class PartyRequest(BaseModel):
    theme: Optional[str] = None
    budget: Optional[float] = None
    location: Optional[str] = None
    num_rooms: Optional[int] = None
    num_tables: Optional[int] = None
    num_guests: Optional[int] = None
    preferences: Dict[str, Any] = {}
    
    class Config:
        from_attributes = True
