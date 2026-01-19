# Integration Guide

## Adding a New Platform

The system is designed to be extensible. To add a new platform:

### 1. Create Adapter Class

Create a new file in `backend/app/adapters/` (e.g., `newplatform.py`):

```python
from typing import Dict, List, Optional, Any
from .base import BaseIntegrationAdapter, AccountInfo, CampaignInfo, FieldInfo

class NewPlatformAdapter(BaseIntegrationAdapter):
    """New Platform integration adapter"""
    
    async def authenticate(self) -> bool:
        # Implement authentication check
        pass
    
    async def fetch_accounts(self) -> List[AccountInfo]:
        # Fetch accounts from platform
        pass
    
    async def fetch_campaigns(self, account_id: str) -> List[CampaignInfo]:
        # Fetch campaigns
        pass
    
    async def fetch_fields(self, source_id: Optional[str] = None) -> List[FieldInfo]:
        # Return available fields
        return [
            FieldInfo(name="field1", type="string", required=True),
            FieldInfo(name="field2", type="email", required=True),
        ]
    
    async def normalize_lead(self, payload: Dict[str, Any], mapping: Dict[str, str]) -> Dict[str, Any]:
        # Normalize payload using mapping
        normalized = {}
        for external_field, global_field in mapping.items():
            if external_field in payload:
                normalized[global_field] = payload[external_field]
        normalized["platform"] = "newplatform"
        return normalized
    
    async def validate_webhook(self, payload: Dict[str, Any], signature: Optional[str] = None) -> bool:
        # Validate webhook signature
        return True
```

### 2. Register Adapter

In `backend/app/adapters/__init__.py`:

```python
from .newplatform import NewPlatformAdapter

__all__ = [
    # ... existing adapters
    "NewPlatformAdapter",
]
```

In `backend/app/services/adapter_factory.py`:

```python
from app.adapters import NewPlatformAdapter

class AdapterFactory:
    _adapters = {
        # ... existing platforms
        "newplatform": NewPlatformAdapter,
    }
```

### 3. Add Platform to Database

Run the seed script or manually insert:

```sql
INSERT INTO platforms (name, display_name, auth_type, status, config_schema)
VALUES (
    'newplatform',
    'New Platform',
    'oauth',  -- or 'api_key', 'webhook'
    'active',
    '{"type": "object", "properties": {"access_token": {"type": "string"}}, "required": ["access_token"]}'
);
```

### 4. Test Integration

1. Create integration via API
2. Test authentication
3. Fetch accounts and fields
4. Create field mapping
5. Test webhook endpoint

## Field Mapping

Field mapping connects external platform fields to global system fields.

### Global Fields (Fixed)

- `lead_name`
- `email`
- `phone`
- `source`
- `campaign_name`
- `adset_name`
- `ad_name`
- `utm_source`
- `utm_medium`
- `utm_campaign`

### Mapping Structure

```json
{
  "external_fields": {
    "platform_field_1": "lead_name",
    "platform_field_2": "email",
    "platform_field_3": "phone"
  }
}
```

## Webhook Configuration

### Setting Up Webhooks

1. Get webhook URL: `https://your-domain.com/api/webhooks/{platform_name}`
2. Configure in platform settings
3. Add signature validation in adapter's `validate_webhook` method

### Webhook Payload Requirements

- Must include `client_id` (in payload or header)
- Should include `source_id` if applicable
- Signature should be in `X-Signature` header

## Security Best Practices

1. **Encrypt Credentials**: All credentials are automatically encrypted
2. **Validate Webhooks**: Always validate webhook signatures
3. **Rate Limiting**: Implement rate limiting for webhook endpoints
4. **Audit Logs**: Log all webhook requests
5. **Error Handling**: Handle errors gracefully and log them

## Testing

### Manual Testing

Use the API endpoints to:
1. Create integration
2. Fetch fields
3. Create mapping
4. Send test webhook payload

### Automated Testing

Create test cases for:
- Adapter authentication
- Field fetching
- Lead normalization
- Webhook validation



