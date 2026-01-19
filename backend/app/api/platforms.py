from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.platform import Platform
from app.core.middleware import get_current_user
from app.schemas.platform import PlatformResponse

router = APIRouter(prefix="/platforms", tags=["platforms"])


@router.get("", response_model=List[PlatformResponse])
async def get_platforms(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get all available platforms"""
    platforms = db.query(Platform).filter(Platform.status == "active").all()
    return platforms


@router.get("/{platform_id}", response_model=PlatformResponse)
async def get_platform(
    platform_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get a specific platform"""
    platform = db.query(Platform).filter(Platform.id == platform_id).first()
    if not platform:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platform not found"
        )
    return platform



