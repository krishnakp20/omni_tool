# Sample Webhook Payloads

This document contains sample payloads for different platforms to help with testing and integration.

## Facebook Lead Ads

```json
{
  "client_id": 1,
  "entry": [
    {
      "id": "123456789",
      "time": 1609459200,
      "changes": [
        {
          "value": {
            "form_id": "987654321",
            "leadgen_id": "111222333",
            "created_time": 1609459200,
            "page_id": "123456789",
            "ad_id": "456789012",
            "ad_name": "Summer Sale Ad",
            "adset_id": "789012345",
            "adset_name": "Summer Campaign - Adset 1",
            "campaign_id": "012345678",
            "campaign_name": "Summer Campaign",
            "field_data": [
              {
                "name": "full_name",
                "values": ["John Doe"]
              },
              {
                "name": "email",
                "values": ["john.doe@example.com"]
              },
              {
                "name": "phone_number",
                "values": ["+1234567890"]
              },
              {
                "name": "city",
                "values": ["New York"]
              }
            ]
          },
          "field": "leadgen"
        }
      ]
    }
  ],
  "object": "page"
}
```

## Google Ads Lead Form

```json
{
  "client_id": 1,
  "campaign_id": "1234567890",
  "ad_group": "Summer Sale",
  "keyword": "summer sale",
  "name": "Jane Smith",
  "email": "jane.smith@example.com",
  "phone": "+1987654321",
  "company": "Acme Corp",
  "job_title": "Marketing Manager",
  "utm_source": "google",
  "utm_medium": "cpc",
  "utm_campaign": "summer_sale"
}
```

## LinkedIn Lead Gen Form

```json
{
  "client_id": 1,
  "formId": "123456",
  "submittedAt": "2024-01-15T10:30:00Z",
  "firstName": "Bob",
  "lastName": "Johnson",
  "emailAddress": "bob.johnson@example.com",
  "phoneNumber": "+1555123456",
  "companyName": "Tech Solutions Inc",
  "jobTitle": "CTO",
  "campaignId": "789012",
  "campaignName": "B2B Tech Campaign"
}
```

## WhatsApp Business API

```json
{
  "client_id": 1,
  "entry": [
    {
      "id": "123456789",
      "changes": [
        {
          "value": {
            "messaging_product": "whatsapp",
            "metadata": {
              "display_phone_number": "15551234567",
              "phone_number_id": "987654321"
            },
            "contacts": [
              {
                "profile": {
                  "name": "Alice Williams"
                },
                "wa_id": "15559876543"
              }
            ],
            "messages": [
              {
                "from": "15559876543",
                "id": "wamid.123456",
                "timestamp": "1609459200",
                "text": {
                  "body": "I'm interested in your product"
                },
                "type": "text"
              }
            ]
          },
          "field": "messages"
        }
      ]
    }
  ],
  "object": "whatsapp_business_account"
}
```

## Website Form Submission

```json
{
  "client_id": 1,
  "website_id": "site_123",
  "form_id": "contact_form",
  "name": "Charlie Brown",
  "email": "charlie.brown@example.com",
  "phone": "+1444555666",
  "message": "I would like to learn more about your services",
  "utm_source": "google",
  "utm_medium": "organic",
  "utm_campaign": "website_visit",
  "referrer": "https://www.google.com",
  "timestamp": "2024-01-15T14:20:00Z"
}
```

## Webhook Headers

### Facebook
```
X-Hub-Signature-256: sha256=<signature>
```

### Google
```
X-Goog-Channel-ID: <channel_id>
X-Goog-Channel-Token: <token>
X-Goog-Resource-ID: <resource_id>
```

### LinkedIn
```
X-LinkedIn-Signature: <signature>
```

### WhatsApp
```
X-Hub-Signature-256: sha256=<signature>
```

### Website Forms
```
X-API-Key: <api_key>
X-Client-ID: <client_id>
```



