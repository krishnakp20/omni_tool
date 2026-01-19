from typing import Dict, List, Optional, Any
from .base import BaseIntegrationAdapter, AccountInfo, CampaignInfo, FieldInfo


class WebsiteFormAdapter(BaseIntegrationAdapter):
    """Website form integration adapter"""
    
    async def authenticate(self) -> bool:
        """Website forms don't require authentication"""
        return True
    
    async def fetch_accounts(self) -> List[AccountInfo]:
        """Website forms are identified by website_id"""
        website_id = self.credentials.get("website_id")
        if website_id:
            return [AccountInfo(id=website_id, name=f"Website {website_id}")]
        return []
    
    async def fetch_campaigns(self, account_id: str) -> List[CampaignInfo]:
        """Website forms can have multiple forms"""
        return []
    
    async def fetch_fields(self, source_id: Optional[str] = None) -> List[FieldInfo]:
        """Fetch available fields from website form"""
        # Generic website form fields
        return [
            FieldInfo(name="name", type="string", required=True),
            FieldInfo(name="full_name", type="string", required=False),
            FieldInfo(name="first_name", type="string", required=False),
            FieldInfo(name="last_name", type="string", required=False),
            FieldInfo(name="email", type="email", required=True),
            FieldInfo(name="phone", type="phone", required=False),
            FieldInfo(name="mobile", type="phone", required=False),
            FieldInfo(name="company", type="string", required=False),
            FieldInfo(name="message", type="string", required=False),
            FieldInfo(name="subject", type="string", required=False),
        ]
    
    async def normalize_lead(self, payload: Dict[str, Any], mapping: Dict[str, str]) -> Dict[str, Any]:
        """Normalize website form lead payload"""
        normalized = {}
        
        for external_field, global_field in mapping.items():
            if external_field in payload:
                normalized[global_field] = payload[external_field]
        
        # Extract UTM parameters from referrer or payload
        if "utm_source" in payload:
            normalized["utm_source"] = payload["utm_source"]
        if "utm_medium" in payload:
            normalized["utm_medium"] = payload["utm_medium"]
        if "utm_campaign" in payload:
            normalized["utm_campaign"] = payload["utm_campaign"]
        
        normalized["platform"] = "website"
        
        return normalized
    
    async def validate_webhook(self, payload: Dict[str, Any], signature: Optional[str] = None) -> bool:
        """Validate website form webhook signature"""
        # Website forms can use API key validation
        api_key = self.credentials.get("api_key")
        if api_key and signature:
            return signature == api_key
        return True  # Allow if no signature required



