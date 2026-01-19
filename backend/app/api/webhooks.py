from fastapi import APIRouter, Depends, HTTPException, status, Request, Header
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.platform import Platform
from app.models.integration import Integration
from app.api.dependencies import get_current_client_id
from app.services.lead_service import LeadService
from app.services.adapter_factory import AdapterFactory

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/{platform_name}")
async def receive_webhook(
    platform_name: str,
    request: Request,
    x_signature: Optional[str] = Header(None, alias="X-Signature"),
    db: Session = Depends(get_db)
):
    """
    Generic webhook endpoint for all platforms
    
    Platform name is extracted from URL path
    Client ID should be in payload or header
    """
    try:
        payload = await request.json()
        
        # Extract client_id from payload or header
        client_id = payload.get("client_id") or request.headers.get("X-Client-ID")
        if not client_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="client_id is required"
            )
        
        client_id = int(client_id)
        
        # Get platform
        platform = db.query(Platform).filter(
            Platform.name == platform_name.lower()
        ).first()
        
        if not platform:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Platform {platform_name} not found"
            )
        
        # Get integration
        integration = db.query(Integration).filter(
            Integration.client_id == client_id,
            Integration.platform_id == platform.id,
            Integration.status == "active"
        ).first()
        
        if not integration:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No active integration found"
            )
        
        # Extract source_id from payload if available
        source_id = payload.get("source_id") or payload.get("campaign_id") or payload.get("form_id")
        
        # Ingest lead
        lead = await LeadService.ingest_lead(
            db=db,
            client_id=client_id,
            platform_id=platform.id,
            payload=payload,
            source_id=source_id,
            webhook_signature=x_signature
        )
        
        return {"status": "success", "lead_id": lead.id}
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Webhook processing failed: {str(e)}"
        )



