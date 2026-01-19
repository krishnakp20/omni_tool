from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.integration import Integration
from app.models.platform import Platform
from app.core.middleware import get_current_user
from app.api.dependencies import get_current_client_id
from app.schemas.integration import IntegrationCreate, IntegrationResponse, IntegrationUpdate
from app.core.encryption import encrypt_credentials
from app.services.adapter_factory import AdapterFactory

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.get("", response_model=List[IntegrationResponse])
async def get_integrations(
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get all integrations for current client"""
    integrations = db.query(Integration).filter(
        Integration.client_id == client_id
    ).all()
    return integrations


@router.post("", response_model=IntegrationResponse, status_code=status.HTTP_201_CREATED)
async def create_integration(
    integration_data: IntegrationCreate,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a new integration"""
    # Verify platform exists
    platform = db.query(Platform).filter(Platform.id == integration_data.platform_id).first()
    if not platform:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platform not found"
        )
    
    # Encrypt credentials
    encrypted_credentials = encrypt_credentials(integration_data.credentials)
    
    # Test authentication
    try:
        adapter = AdapterFactory.create_adapter(platform.name, encrypted_credentials)
        is_authenticated = await adapter.authenticate()
        if not is_authenticated:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Authentication failed: {str(e)}"
        )
    
    # Create integration
    integration = Integration(
        client_id=client_id,
        platform_id=integration_data.platform_id,
        credentials=encrypted_credentials,
        account_id=integration_data.account_id,
        account_name=integration_data.account_name,
        status="active"
    )
    
    db.add(integration)
    db.commit()
    db.refresh(integration)
    
    return integration


@router.get("/{integration_id}", response_model=IntegrationResponse)
async def get_integration(
    integration_id: int,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get a specific integration"""
    integration = db.query(Integration).filter(
        Integration.id == integration_id,
        Integration.client_id == client_id
    ).first()
    
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    return integration


@router.put("/{integration_id}", response_model=IntegrationResponse)
async def update_integration(
    integration_id: int,
    integration_data: IntegrationUpdate,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update an integration"""
    integration = db.query(Integration).filter(
        Integration.id == integration_id,
        Integration.client_id == client_id
    ).first()
    
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    if integration_data.credentials:
        integration.credentials = encrypt_credentials(integration_data.credentials)
    
    if integration_data.status:
        integration.status = integration_data.status
    
    db.commit()
    db.refresh(integration)
    
    return integration


@router.delete("/{integration_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_integration(
    integration_id: int,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete an integration"""
    integration = db.query(Integration).filter(
        Integration.id == integration_id,
        Integration.client_id == client_id
    ).first()
    
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    db.delete(integration)
    db.commit()
    
    return None


@router.get("/{integration_id}/accounts")
async def get_integration_accounts(
    integration_id: int,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get accounts for an integration"""
    integration = db.query(Integration).filter(
        Integration.id == integration_id,
        Integration.client_id == client_id
    ).first()
    
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    platform = db.query(Platform).filter(Platform.id == integration.platform_id).first()
    if not platform:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platform not found"
        )
    
    adapter = AdapterFactory.create_adapter(platform.name, integration.credentials)
    accounts = await adapter.fetch_accounts()
    
    return accounts


@router.get("/{integration_id}/fields")
async def get_integration_fields(
    integration_id: int,
    source_id: str = None,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get available fields for an integration"""
    integration = db.query(Integration).filter(
        Integration.id == integration_id,
        Integration.client_id == client_id
    ).first()
    
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    platform = db.query(Platform).filter(Platform.id == integration.platform_id).first()
    if not platform:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platform not found"
        )
    
    adapter = AdapterFactory.create_adapter(platform.name, integration.credentials)
    fields = await adapter.fetch_fields(source_id)
    
    return fields



