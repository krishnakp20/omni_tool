from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.field_mapping import FieldMapping
from app.core.middleware import get_current_user
from app.api.dependencies import get_current_client_id
from app.schemas.field_mapping import FieldMappingCreate, FieldMappingResponse, FieldMappingUpdate

router = APIRouter(prefix="/field-mappings", tags=["field-mappings"])


@router.get("", response_model=List[FieldMappingResponse])
async def get_field_mappings(
    platform_id: Optional[int] = None,
    integration_id: Optional[int] = None,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get field mappings for current client"""
    query = db.query(FieldMapping).filter(FieldMapping.client_id == client_id)
    
    if platform_id:
        query = query.filter(FieldMapping.platform_id == platform_id)
    
    if integration_id:
        query = query.filter(FieldMapping.integration_id == integration_id)
    
    mappings = query.all()
    return mappings


@router.post("", response_model=FieldMappingResponse, status_code=status.HTTP_201_CREATED)
async def create_field_mapping(
    mapping_data: FieldMappingCreate,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a new field mapping"""
    # Deactivate old mapping if exists
    old_mapping = db.query(FieldMapping).filter(
        FieldMapping.client_id == client_id,
        FieldMapping.platform_id == mapping_data.platform_id,
        FieldMapping.source_id == mapping_data.source_id,
        FieldMapping.is_active == True
    ).first()
    
    if old_mapping:
        old_mapping.is_active = False
        db.commit()
    
    # Get version number
    max_version = db.query(FieldMapping).filter(
        FieldMapping.client_id == client_id,
        FieldMapping.platform_id == mapping_data.platform_id,
        FieldMapping.source_id == mapping_data.source_id
    ).order_by(FieldMapping.version.desc()).first()
    
    version = (max_version.version + 1) if max_version else 1
    
    # Create new mapping
    field_mapping = FieldMapping(
        client_id=client_id,
        platform_id=mapping_data.platform_id,
        integration_id=mapping_data.integration_id,
        source_id=mapping_data.source_id,
        source_type=mapping_data.source_type,
        mapping_json=mapping_data.mapping_json,
        version=version,
        is_active=True
    )
    
    db.add(field_mapping)
    db.commit()
    db.refresh(field_mapping)
    
    return field_mapping


@router.get("/{mapping_id}", response_model=FieldMappingResponse)
async def get_field_mapping(
    mapping_id: int,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get a specific field mapping"""
    mapping = db.query(FieldMapping).filter(
        FieldMapping.id == mapping_id,
        FieldMapping.client_id == client_id
    ).first()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field mapping not found"
        )
    
    return mapping


@router.put("/{mapping_id}", response_model=FieldMappingResponse)
async def update_field_mapping(
    mapping_id: int,
    mapping_data: FieldMappingUpdate,
    client_id: int = Depends(get_current_client_id),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update a field mapping"""
    mapping = db.query(FieldMapping).filter(
        FieldMapping.id == mapping_id,
        FieldMapping.client_id == client_id
    ).first()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field mapping not found"
        )
    
    if mapping_data.mapping_json:
        mapping.mapping_json = mapping_data.mapping_json
    
    if mapping_data.is_active is not None:
        mapping.is_active = mapping_data.is_active
    
    db.commit()
    db.refresh(mapping)
    
    return mapping



