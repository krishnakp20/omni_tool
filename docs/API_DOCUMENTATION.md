# API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication

All endpoints (except `/auth/*`) require JWT authentication via Bearer token in the Authorization header:

```
Authorization: Bearer <access_token>
```

## Endpoints

### Authentication

#### POST `/auth/signup`
Create a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "full_name": "John Doe",
  "client_id": 1
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

#### POST `/auth/login`
Login with email and password.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

#### GET `/auth/me`
Get current user information.

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "admin",
  "client_id": 1
}
```

### Platforms

#### GET `/platforms`
Get all available platforms.

**Response:**
```json
[
  {
    "id": 1,
    "name": "facebook",
    "display_name": "Facebook Ads",
    "auth_type": "oauth",
    "status": "active"
  }
]
```

### Integrations

#### GET `/integrations`
Get all integrations for the current client.

**Response:**
```json
[
  {
    "id": 1,
    "client_id": 1,
    "platform_id": 1,
    "account_id": "123456789",
    "account_name": "My Facebook Account",
    "status": "active",
    "created_at": "2024-01-15T10:00:00Z"
  }
]
```

#### POST `/integrations`
Create a new integration.

**Request Body:**
```json
{
  "platform_id": 1,
  "credentials": {
    "access_token": "EAABsbCS1iHg...",
    "app_secret": "your_app_secret"
  },
  "account_id": "123456789",
  "account_name": "My Facebook Account"
}
```

#### GET `/integrations/{integration_id}/accounts`
Get accounts for an integration.

#### GET `/integrations/{integration_id}/fields`
Get available fields for an integration.

**Query Parameters:**
- `source_id` (optional): Source ID to get fields for

### Field Mappings

#### GET `/field-mappings`
Get all field mappings for the current client.

**Query Parameters:**
- `platform_id` (optional): Filter by platform
- `integration_id` (optional): Filter by integration

#### POST `/field-mappings`
Create a new field mapping.

**Request Body:**
```json
{
  "platform_id": 1,
  "integration_id": 1,
  "source_id": "campaign_123",
  "source_type": "campaign",
  "mapping_json": {
    "external_fields": {
      "full_name": "lead_name",
      "email": "email",
      "phone_number": "phone"
    }
  }
}
```

### Leads

#### GET `/leads`
Get leads with filtering.

**Query Parameters:**
- `platform_id` (optional): Filter by platform
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)
- `limit` (optional): Limit results (default: 100, max: 1000)
- `offset` (optional): Offset for pagination (default: 0)

#### GET `/leads/stats`
Get lead statistics.

**Query Parameters:**
- `days` (optional): Number of days to include (default: 30, max: 365)

**Response:**
```json
{
  "total": 1500,
  "today": 25,
  "last_7_days": 180,
  "last_30_days": 750,
  "by_platform": {
    "facebook": 500,
    "google": 300,
    "website": 200
  }
}
```

#### POST `/leads`
Create a new lead (for testing).

**Request Body:**
```json
{
  "platform_id": 1,
  "payload": {
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890"
  },
  "source_id": "campaign_123",
  "webhook_signature": "optional_signature"
}
```

### Webhooks

#### POST `/webhooks/{platform_name}`
Generic webhook endpoint for all platforms.

**Headers:**
- `X-Signature` (optional): Webhook signature for validation
- `X-Client-ID` (optional): Client ID if not in payload

**Request Body:**
Platform-specific payload (see SAMPLE_PAYLOADS.md)

**Response:**
```json
{
  "status": "success",
  "lead_id": 123
}
```

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message"
}
```

**Status Codes:**
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `500`: Internal Server Error



