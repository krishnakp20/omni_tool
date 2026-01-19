from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from pydantic import BaseModel


class AccountInfo(BaseModel):
    id: str
    name: str
    extra: Optional[Dict[str, Any]] = None


class CampaignInfo(BaseModel):
    id: str
    name: str
    account_id: str
    extra: Optional[Dict[str, Any]] = None


class FieldInfo(BaseModel):
    name: str
    type: str  # string, number, email, phone, date, etc.
    required: bool = False
    description: Optional[str] = None


class BaseIntegrationAdapter(ABC):
    """Base class for all integration adapters"""
    
    def __init__(self, credentials: Dict[str, Any]):
        self.credentials = credentials
    
    @abstractmethod
    async def authenticate(self) -> bool:
        """Test authentication with the platform"""
        pass
    
    @abstractmethod
    async def fetch_accounts(self) -> List[AccountInfo]:
        """Fetch available accounts from the platform"""
        pass
    
    @abstractmethod
    async def fetch_campaigns(self, account_id: str) -> List[CampaignInfo]:
        """Fetch campaigns for a specific account"""
        pass
    
    @abstractmethod
    async def fetch_fields(self, source_id: Optional[str] = None) -> List[FieldInfo]:
        """Fetch available fields from the platform"""
        pass
    
    @abstractmethod
    async def normalize_lead(self, payload: Dict[str, Any], mapping: Dict[str, str]) -> Dict[str, Any]:
        """
        Normalize a lead payload using field mapping
        
        Args:
            payload: Raw payload from the platform
            mapping: Dictionary mapping external fields to global fields
                     e.g., {"full_name": "lead_name", "mobile": "phone"}
        
        Returns:
            Normalized lead dictionary with global field names
        """
        pass
    
    @abstractmethod
    async def validate_webhook(self, payload: Dict[str, Any], signature: Optional[str] = None) -> bool:
        """Validate webhook signature"""
        pass
    
    def get_platform_name(self) -> str:
        """Get platform name"""
        return self.__class__.__name__.replace("Adapter", "").lower()



