from backend.database import SessionLocal
from backend.db_models import UserDB
from backend.core.security import get_password_hash

def create_demo_user():
    db = SessionLocal()
    try:
        # Check if user exists
        user = db.query(UserDB).filter(UserDB.email == "demo@example.com").first()
        if not user:
            print("Creating demo user...")
            user = UserDB(
                email="demo@example.com",
                username="demo_user",
                hashed_password=get_password_hash("password123")
            )
            db.add(user)
            db.commit()
            print("Demo user created!")
        else:
            print("Demo user already exists.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_demo_user()
