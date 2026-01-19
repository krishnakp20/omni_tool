from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.core.middleware import get_current_user
from app.api.dependencies import get_current_client_id
from app.schemas.lead import LeadResponse, LeadCreate, LeadStats
from app.services.lead_service import LeadService

router = APIRouter(prefix="/leads", tags=["leads"])


@router.post("", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(
    lead_data: LeadCreate,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a new lead (webhook endpoint)"""
    try:
        lead = await LeadService.ingest_lead(
            db=db,
            client_id=client_id,
            platform_id=lead_data.platform_id,
            payload=lead_data.payload,
            source_id=lead_data.source_id,
            webhook_signature=lead_data.webhook_signature
        )
        return lead
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("", response_model=List[LeadResponse])
async def get_leads(
    platform_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get leads with filtering"""
    leads, total = LeadService.get_leads(
        db=db,
        client_id=client_id,
        platform_id=platform_id,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset
    )
    
    return leads


@router.get("/stats", response_model=LeadStats)
async def get_lead_stats(
    days: int = Query(30, ge=1, le=365),
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get lead statistics"""
    stats = LeadService.get_lead_stats(db=db, client_id=client_id, days=days)
    return stats


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: int,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get a specific lead"""
    from app.models.lead import Lead
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.client_id == client_id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    return lead



