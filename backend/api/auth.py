from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from backend.models import UserCreate, User, UserBase
from backend.core.security import get_password_hash, verify_password, create_access_token
from backend.core.config import settings
from datetime import timedelta

router = APIRouter()

# Mock Database
fake_users_db = {}

@router.post("/register", response_model=User)
async def register(user: UserCreate):
    if user.email in fake_users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user.password)
    user_id = len(fake_users_db) + 1
    new_user = User(
        id=user_id,
        email=user.email,
        username=user.username,
        is_active=True
    )
    # Store with password (in real DB, store hash)
    fake_users_db[user.email] = {
        "email": user.email,
        "username": user.username,
        "hashed_password": hashed_password,
        "id": user_id,
        "is_active": True
    }
    return new_user

@router.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user_dict = fake_users_db.get(form_data.username) # Assuming username field is email for login
    if not user_dict:
        # Try finding by actual username if email failed
        found = False
        for email, u in fake_users_db.items():
            if u["username"] == form_data.username:
                user_dict = u
                found = True
                break
        if not found:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
    if not verify_password(form_data.password, user_dict["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_dict["email"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}
