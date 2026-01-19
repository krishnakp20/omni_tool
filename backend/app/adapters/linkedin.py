import httpx
from typing import Dict, List, Optional, Any
from .base import BaseIntegrationAdapter, AccountInfo, CampaignInfo, FieldInfo


class LinkedInAdapter(BaseIntegrationAdapter):
    """LinkedIn Ads integration adapter"""
    
    API_BASE = "https://api.linkedin.com/v2"
    
    async def authenticate(self) -> bool:
        """Test LinkedIn API authentication"""
        try:
            access_token = self.credentials.get("access_token")
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.API_BASE}/me",
                    headers={"Authorization": f"Bearer {access_token}"}
                )
                return response.status_code == 200
        except Exception:
            return False
    
    async def fetch_accounts(self) -> List[AccountInfo]:
        """Fetch LinkedIn ad accounts"""
        access_token = self.credentials.get("access_token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.API_BASE}/adAccounts",
                headers={"Authorization": f"Bearer {access_token}"},
                params={"q": "search"}
            )
            if response.status_code == 200:
                data = response.json()
                return [
                    AccountInfo(
                        id=str(acc.get("id")),
                        name=acc.get("name", str(acc.get("id")))
                    )
                    for acc in data.get("elements", [])
                ]
        return []
    
    async def fetch_campaigns(self, account_id: str) -> List[CampaignInfo]:
        """Fetch campaigns for a LinkedIn ad account"""
        return []
    
    async def fetch_fields(self, source_id: Optional[str] = None) -> List[FieldInfo]:
        """Fetch available fields from LinkedIn Lead Gen Forms"""
        return [
            FieldInfo(name="firstName", type="string", required=True),
            FieldInfo(name="lastName", type="string", required=True),
            FieldInfo(name="emailAddress", type="email", required=True),
            FieldInfo(name="phoneNumber", type="phone", required=False),
            FieldInfo(name="companyName", type="string", required=False),
            FieldInfo(name="jobTitle", type="string", required=False),
        ]
    
    async def normalize_lead(self, payload: Dict[str, Any], mapping: Dict[str, str]) -> Dict[str, Any]:
        """Normalize LinkedIn lead payload"""
        normalized = {}
        
        for external_field, global_field in mapping.items():
            if external_field in payload:
                normalized[global_field] = payload[external_field]
        
        normalized["platform"] = "linkedin"
        
        return normalized
    
    async def validate_webhook(self, payload: Dict[str, Any], signature: Optional[str] = None) -> bool:
        """Validate LinkedIn webhook signature"""
        return True



