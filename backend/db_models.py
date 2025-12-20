from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON, func
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base

# User Table
class UserDB(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plans = relationship("PartyPlanDB", back_populates="owner")
    comments = relationship("CommentDB", back_populates="user")
    ratings = relationship("RatingDB", back_populates="user")
    likes = relationship("UserLikeDB", back_populates="user")  # NEW

# Party Plan Table
class PartyPlanDB(Base):
    __tablename__ = "party_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Basic Info
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    theme = Column(String, nullable=True)  # NEW: Party theme
    num_guests = Column(Integer, nullable=True)  # NEW: Expected guest count
    
    # Financial
    budget = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    
    # Event Details
    event_date = Column(DateTime, nullable=True)
    location = Column(String, nullable=True)
    
    # AI & Context Data - NEW
    ai_response_raw = Column(Text, nullable=True)  # Full AI response text
    ai_response_sections = Column(JSON, default={})  # Parsed sections (timeline, budget, etc.)
    chat_context = Column(JSON, default={})  # Request metadata (theme, budget, preferences)
    
    # Media
    image_urls = Column(JSON, default=[])  # AI-generated images
    real_party_photos = Column(JSON, default=[])  # NEW: Actual party photos uploaded by user
    view_360_url = Column(String, nullable=True)
    
    # Social Features
    is_public = Column(Boolean, default=False)  # NEW: Share to explore catalog
    likes = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    
    # Status & Metadata
    status = Column(String, default="planning")  # NEW: planning, completed, cancelled
    preferences = Column(JSON, default={})  # Personal preferences (private)
    
    # Final Plan Data (from Agent 5)
    budget_breakdown = Column(JSON, default={})  # Detailed budget by category
    timeline = Column(JSON, default=[])  # Planning timeline
    checklist = Column(JSON, default={})  # Comprehensive checklist
    final_summary = Column(Text, nullable=True)  # Executive summary
    total_estimated_cost = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("UserDB", back_populates="party_plans")
    rooms = relationship("RoomDB", back_populates="party_plan", cascade="all, delete-orphan")
    tables = relationship("GuestTableDB", back_populates="party_plan", cascade="all, delete-orphan")
    comments = relationship("CommentDB", back_populates="party_plan", cascade="all, delete-orphan")
    ratings = relationship("RatingDB", back_populates="party_plan", cascade="all, delete-orphan")
    likes_list = relationship("UserLikeDB", back_populates="party_plan", cascade="all, delete-orphan")  # NEW

# User Like Table - NEW
class UserLikeDB(Base):
    __tablename__ = "user_likes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("UserDB", back_populates="likes")
    party_plan = relationship("PartyPlanDB", back_populates="likes_list")

# Room Table
class RoomDB(Base):
    __tablename__ = "rooms"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    theme = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plan = relationship("PartyPlanDB", back_populates="rooms")

# Guest Table
class GuestTableDB(Base):
    __tablename__ = "guest_tables"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    table_number = Column(Integer, nullable=False)
    capacity = Column(Integer, nullable=False)
    guests = Column(JSON, default=[])  # List of guest names
    theme = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plan = relationship("PartyPlanDB", back_populates="tables")

# Comment Table
class CommentDB(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plan = relationship("PartyPlanDB", back_populates="comments")
    user = relationship("UserDB", back_populates="comments")

# Rating Table
class RatingDB(Base):
    __tablename__ = "ratings"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    score = Column(Integer, nullable=False)  # 1-5 stars
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plan = relationship("PartyPlanDB", back_populates="ratings")
    user = relationship("UserDB", back_populates="ratings")


# ============================================================================
# AGENT SYSTEM TABLES
# ============================================================================

# Agent Execution Tracking
class AgentExecutionDB(Base):
    """Track agent pipeline executions"""
    __tablename__ = "agent_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    status = Column(String, nullable=False)  # "pending", "running", "completed", "failed"
    current_agent = Column(String, nullable=True)  # Name of currently executing agent
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    party_plan = relationship("PartyPlanDB")


# Product Recommendations from Agent 2
class ProductRecommendationDB(Base):
    """Store product recommendations from Agent 2 (Product Search Agent)"""
    __tablename__ = "product_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    
    # Product Details
    product_name = Column(String, nullable=False)
    retailer = Column(String, nullable=False)  # "Amazon", "Walmart", etc.
    price = Column(Float, nullable=False)
    product_url = Column(Text, nullable=False)
    image_url = Column(Text, nullable=True)
    
    # Categorization
    category = Column(String, nullable=False)  # "decorations", "tableware", "party favors", etc.
    subcategory = Column(String, nullable=True)  # More specific categorization
    
    # Additional Info
    rating = Column(Float, nullable=True)  # Product rating if available
    in_stock = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plan = relationship("PartyPlanDB")


# Venue Options from Agent 3
class VenueOptionDB(Base):
    """Store venue options from Agent 3 (Venue/Food/Music Agent)"""
    __tablename__ = "venue_options"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    
    # Venue Details
    venue_name = Column(String, nullable=False)
    venue_type = Column(String, nullable=False)  # "indoor", "outdoor", "restaurant", "hall", etc.
    address = Column(String, nullable=False)
    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    zip_code = Column(String, nullable=True)
    
    # Pricing & Capacity
    price_range = Column(String, nullable=True)  # "$", "$$", "$$$", "$$$$"
    estimated_cost = Column(Float, nullable=True)
    capacity = Column(Integer, nullable=True)
    
    # Contact & Booking
    phone = Column(String, nullable=True)
    website = Column(Text, nullable=True)
    booking_url = Column(Text, nullable=True)
    
    # Ratings & Reviews
    rating = Column(Float, nullable=True)
    review_count = Column(Integer, nullable=True)
    
    # Additional Info
    amenities = Column(JSON, default=[])  # List of amenities
    photos = Column(JSON, default=[])  # List of photo URLs
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plan = relationship("PartyPlanDB")


# Food & Beverage Options from Agent 3
class FoodOptionDB(Base):
    """Store food and beverage options from Agent 3"""
    __tablename__ = "food_options"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    
    # Provider Details
    provider_name = Column(String, nullable=False)
    provider_type = Column(String, nullable=False)  # "catering", "restaurant", "bakery", etc.
    cuisine_type = Column(String, nullable=True)
    
    # Menu & Pricing
    menu_items = Column(JSON, default=[])  # List of menu items
    price_per_person = Column(Float, nullable=True)
    minimum_order = Column(Integer, nullable=True)
    
    # Contact
    phone = Column(String, nullable=True)
    website = Column(Text, nullable=True)
    
    # Ratings
    rating = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plan = relationship("PartyPlanDB")


# Entertainment Options from Agent 3
class EntertainmentOptionDB(Base):
    """Store entertainment options from Agent 3"""
    __tablename__ = "entertainment_options"
    
    id = Column(Integer, primary_key=True, index=True)
    party_plan_id = Column(Integer, ForeignKey("party_plans.id"), nullable=False)
    
    # Entertainment Details
    provider_name = Column(String, nullable=False)
    entertainment_type = Column(String, nullable=False)  # "DJ", "Band", "Magician", etc.
    price = Column(Float, nullable=True)
    duration_hours = Column(Float, nullable=True)
    
    # Contact
    phone = Column(String, nullable=True)
    website = Column(Text, nullable=True)
    
    # Additional Info
    specialties = Column(JSON, default=[])  # List of specialties
    rating = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    party_plan = relationship("PartyPlanDB")


# System Settings for Global Configuration
class SystemSettingDB(Base):
    __tablename__ = "system_settings"

    key = Column(String, primary_key=True, index=True)
    value = Column(String)  # JSON string
    description = Column(String, nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

