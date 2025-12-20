"""
Database initialization script.
Run this to create all tables in the database.
"""
from backend.database import engine, Base
from backend.db_models import (
    UserDB, PartyPlanDB, RoomDB, GuestTableDB, CommentDB, RatingDB, UserLikeDB,
    AgentExecutionDB, ProductRecommendationDB, VenueOptionDB, FoodOptionDB, EntertainmentOptionDB
)

def init_db():
    """Create all database tables."""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_db()
