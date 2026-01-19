from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class FieldMappingCreate(BaseModel):
    platform_id: int
    integration_id: Optional[int] = None
    source_id: Optional[str] = None
    source_type: Optional[str] = None
    mapping_json: Dict[str, Any]


class FieldMappingUpdate(BaseModel):
    mapping_json: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class FieldMappingResponse(BaseModel):
    id: int
    client_id: int
    platform_id: int
    integration_id: Optional[int]
    source_id: Optional[str]
    source_type: Optional[str]
    mapping_json: Dict[str, Any]
    version: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True



