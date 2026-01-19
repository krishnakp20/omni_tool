from typing import Dict, Any
from app.adapters import (
    BaseIntegrationAdapter,
    FacebookAdapter,
    GoogleAdapter,
    LinkedInAdapter,
    WhatsAppAdapter,
    WebsiteFormAdapter,
)
from app.core.encryption import decrypt_credentials


class AdapterFactory:
    """Factory for creating platform adapters dynamically"""
    
    _adapters = {
        "facebook": FacebookAdapter,
        "instagram": FacebookAdapter,  # Instagram uses Facebook API
        "google": GoogleAdapter,
        "linkedin": LinkedInAdapter,
        "whatsapp": WhatsAppAdapter,
        "website": WebsiteFormAdapter,
    }
    
    @classmethod
    def create_adapter(cls, platform_name: str, encrypted_credentials: str) -> BaseIntegrationAdapter:
        """
        Create an adapter instance for a platform
        
        Args:
            platform_name: Name of the platform (e.g., "facebook", "google")
            encrypted_credentials: Encrypted credentials string
        
        Returns:
            Adapter instance
        """
        platform_name = platform_name.lower()
        
        if platform_name not in cls._adapters:
            raise ValueError(f"Unsupported platform: {platform_name}")
        
        adapter_class = cls._adapters[platform_name]
        credentials = decrypt_credentials(encrypted_credentials)
        
        return adapter_class(credentials)
    
    @classmethod
    def register_adapter(cls, platform_name: str, adapter_class: type):
        """Register a new adapter (for future platforms)"""
        cls._adapters[platform_name.lower()] = adapter_class



