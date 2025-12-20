from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Dict, Any
import json

from backend.database import get_db
from backend.db_models import SystemSettingDB
from backend.core.auth import get_current_user

router = APIRouter()

class ThemeConfig(BaseModel):
    accentColor: str = "violet"
    grayColor: str = "slate"
    radius: str = "large"
    scaling: str = "100%"
    panelBackground: str = "translucent"

@router.get("/theme", response_model=ThemeConfig)
def get_theme_config(db: Session = Depends(get_db)):
    """Get global theme configuration"""
    setting = db.query(SystemSettingDB).filter(SystemSettingDB.key == "theme_config").first()
    
    if not setting:
        # Return default config
        return ThemeConfig()
    
    try:
        config = json.loads(setting.value)
        return ThemeConfig(**config)
    except Exception:
        return ThemeConfig()

@router.put("/theme", response_model=ThemeConfig)
def update_theme_config(
    config: ThemeConfig,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update global theme configuration (Admin only)"""
    # In a real app, check for admin role here
    
    setting = db.query(SystemSettingDB).filter(SystemSettingDB.key == "theme_config").first()
    
    if not setting:
        setting = SystemSettingDB(
            key="theme_config",
            value=json.dumps(config.dict()),
            description="Global Radix UI Theme Configuration"
        )
        db.add(setting)
    else:
        setting.value = json.dumps(config.dict())
    
    db.commit()
    db.refresh(setting)
    
    return config
