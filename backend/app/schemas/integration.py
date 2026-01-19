from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class IntegrationCreate(BaseModel):
    platform_id: int
    credentials: Dict[str, Any]
    account_id: Optional[str] = None
    account_name: Optional[str] = None


class IntegrationUpdate(BaseModel):
    credentials: Optional[Dict[str, Any]] = None
    status: Optional[str] = None


class IntegrationResponse(BaseModel):
    id: int
    client_id: int
    platform_id: int
    account_id: Optional[str]
    account_name: Optional[str]
    status: str
    last_sync_at: Optional[datetime]
    error_message: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True



