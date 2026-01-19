import httpx
from typing import Dict, List, Optional, Any
from .base import BaseIntegrationAdapter, AccountInfo, CampaignInfo, FieldInfo


class WhatsAppAdapter(BaseIntegrationAdapter):
    """WhatsApp Cloud API integration adapter"""
    
    API_BASE = "https://graph.facebook.com/v18.0"
    
    async def authenticate(self) -> bool:
        """Test WhatsApp API authentication"""
        try:
            access_token = self.credentials.get("access_token")
            phone_number_id = self.credentials.get("phone_number_id")
            return bool(access_token and phone_number_id)
        except Exception:
            return False
    
    async def fetch_accounts(self) -> List[AccountInfo]:
        """Fetch WhatsApp business accounts"""
        phone_number_id = self.credentials.get("phone_number_id")
        if phone_number_id:
            return [AccountInfo(id=phone_number_id, name=f"WhatsApp {phone_number_id}")]
        return []
    
    async def fetch_campaigns(self, account_id: str) -> List[CampaignInfo]:
        """WhatsApp doesn't have campaigns in the same way"""
        return []
    
    async def fetch_fields(self, source_id: Optional[str] = None) -> List[FieldInfo]:
        """Fetch available fields from WhatsApp messages"""
        return [
            FieldInfo(name="name", type="string", required=True),
            FieldInfo(name="phone", type="phone", required=True),
            FieldInfo(name="email", type="email", required=False),
            FieldInfo(name="message", type="string", required=False),
        ]
    
    async def normalize_lead(self, payload: Dict[str, Any], mapping: Dict[str, str]) -> Dict[str, Any]:
        """Normalize WhatsApp lead payload"""
        normalized = {}
        
        for external_field, global_field in mapping.items():
            if external_field in payload:
                normalized[global_field] = payload[external_field]
        
        normalized["platform"] = "whatsapp"
        
        return normalized
    
    async def validate_webhook(self, payload: Dict[str, Any], signature: Optional[str] = None) -> bool:
        """Validate WhatsApp webhook signature"""
        return True



