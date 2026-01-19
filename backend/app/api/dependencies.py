from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.middleware import get_current_user
from app.models.user import User


def get_current_client_id(current_user: User = Depends(get_current_user)) -> int:
    """Get current user's client_id"""
    return current_user.client_id


def get_db_session(db: Session = Depends(get_db)) -> Session:
    """Get database session"""
    return db



