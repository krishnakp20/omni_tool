from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class PlatformResponse(BaseModel):
    id: int
    name: str
    display_name: str
    auth_type: str
    config_schema: Optional[Dict[str, Any]]
    status: str
    icon_url: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True



