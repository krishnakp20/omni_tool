import httpx
from typing import Dict, List, Optional, Any
from .base import BaseIntegrationAdapter, AccountInfo, CampaignInfo, FieldInfo
import hmac
import hashlib


class FacebookAdapter(BaseIntegrationAdapter):
    """Facebook Ads integration adapter"""
    
    API_BASE = "https://graph.facebook.com/v18.0"
    
    async def authenticate(self) -> bool:
        """Test Facebook API authentication"""
        try:
            access_token = self.credentials.get("access_token")
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.API_BASE}/me",
                    params={"access_token": access_token}
                )
                return response.status_code == 200
        except Exception:
            return False
    
    async def fetch_accounts(self) -> List[AccountInfo]:
        """Fetch Facebook ad accounts"""
        access_token = self.credentials.get("access_token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.API_BASE}/me/adaccounts",
                params={
                    "access_token": access_token,
                    "fields": "id,name,account_status"
                }
            )
            if response.status_code == 200:
                data = response.json()
                return [
                    AccountInfo(
                        id=acc.get("id"),
                        name=acc.get("name", acc.get("id")),
                        extra={"status": acc.get("account_status")}
                    )
                    for acc in data.get("data", [])
                ]
        return []
    
    async def fetch_campaigns(self, account_id: str) -> List[CampaignInfo]:
        """Fetch campaigns for a Facebook ad account"""
        access_token = self.credentials.get("access_token")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.API_BASE}/{account_id}/campaigns",
                params={
                    "access_token": access_token,
                    "fields": "id,name,status"
                }
            )
            if response.status_code == 200:
                data = response.json()
                return [
                    CampaignInfo(
                        id=camp.get("id"),
                        name=camp.get("name", camp.get("id")),
                        account_id=account_id,
                        extra={"status": camp.get("status")}
                    )
                    for camp in data.get("data", [])
                ]
        return []
    
    async def fetch_fields(self, source_id: Optional[str] = None) -> List[FieldInfo]:
        """Fetch available fields from Facebook Lead Ads"""
        # Common Facebook Lead Ad fields
        return [
            FieldInfo(name="full_name", type="string", required=True, description="Full name"),
            FieldInfo(name="first_name", type="string", required=False),
            FieldInfo(name="last_name", type="string", required=False),
            FieldInfo(name="email", type="email", required=True),
            FieldInfo(name="phone_number", type="phone", required=False),
            FieldInfo(name="city", type="string", required=False),
            FieldInfo(name="state", type="string", required=False),
            FieldInfo(name="zip_code", type="string", required=False),
            FieldInfo(name="country", type="string", required=False),
            FieldInfo(name="campaign_name", type="string", required=False),
            FieldInfo(name="adset_name", type="string", required=False),
            FieldInfo(name="ad_name", type="string", required=False),
        ]
    
    async def normalize_lead(self, payload: Dict[str, Any], mapping: Dict[str, str]) -> Dict[str, Any]:
        """Normalize Facebook lead payload"""
        normalized = {}
        
        # Apply mapping
        for external_field, global_field in mapping.items():
            if external_field in payload:
                normalized[global_field] = payload[external_field]
        
        # Extract UTM parameters if present
        if "utm_source" in payload:
            normalized["utm_source"] = payload["utm_source"]
        if "utm_medium" in payload:
            normalized["utm_medium"] = payload["utm_medium"]
        if "utm_campaign" in payload:
            normalized["utm_campaign"] = payload["utm_campaign"]
        
        # Set platform
        normalized["platform"] = "facebook"
        
        return normalized
    
    async def validate_webhook(self, payload: Dict[str, Any], signature: Optional[str] = None) -> bool:
        """Validate Facebook webhook signature"""
        if not signature:
            return False
        
        app_secret = self.credentials.get("app_secret")
        if not app_secret:
            return False
        
        import json
        payload_str = json.dumps(payload, sort_keys=True)
        expected_signature = hmac.new(
            app_secret.encode(),
            payload_str.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_signature)



