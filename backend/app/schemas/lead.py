from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class LeadCreate(BaseModel):
    platform_id: int
    payload: Dict[str, Any]
    source_id: Optional[str] = None
    webhook_signature: Optional[str] = None


class LeadResponse(BaseModel):
    id: int
    client_id: int
    platform_id: int
    lead_name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    source: Optional[str]
    platform: Optional[str]
    campaign_name: Optional[str]
    adset_name: Optional[str]
    ad_name: Optional[str]
    utm_source: Optional[str]
    utm_medium: Optional[str]
    utm_campaign: Optional[str]
    raw_payload: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True


class LeadStats(BaseModel):
    total: int
    today: int
    last_7_days: int
    last_30_days: int
    by_platform: Dict[str, int]



