# Multi-Tenant Lead Management System

A scalable, adapter-based lead management system that supports multiple lead sources with dynamic field mapping.

## Architecture

- **Frontend**: React (TypeScript) with Tailwind CSS + shadcn/ui
- **Backend**: FastAPI (Python) with SQLAlchemy
- **Database**: MySQL
- **Auth**: JWT
- **Queue**: Redis (optional)

## Key Features

- Multi-tenant architecture with client isolation
- Adapter-based integration system (no hard-coded platform logic)
- Generic field mapping engine
- Universal webhook handler
- Compact, user-friendly UI
- Role-based access control

## Project Structure

```
omni_tools/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── api/
│   │   ├── core/
│   │   ├── adapters/
│   │   └── services/
│   ├── alembic/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── tailwind.config.js
└── docs/
```

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- MySQL 8.0+

### Backend Setup

1. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Create database:
```sql
CREATE DATABASE lead_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your database credentials and generate SECRET_KEY and ENCRYPTION_KEY
```

4. Run migrations:
```bash
alembic upgrade head
```

5. Seed platforms:
```bash
python scripts/seed_platforms.py
```

6. Start server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Create `.env`:
```env
VITE_API_URL=http://localhost:8000/api
```

3. Start development server:
```bash
npm run dev
```

4. Open browser: `http://localhost:3000`

### Initial Setup

1. Create a client in the database:
```sql
INSERT INTO clients (name, domain, status) VALUES ('My Company', 'mycompany.com', 'active');
```

2. Sign up via the UI or API with the client_id

## Documentation

- [Setup Guide](docs/SETUP.md) - Detailed setup instructions
- [API Documentation](docs/API_DOCUMENTATION.md) - Complete API reference
- [Integration Guide](docs/INTEGRATION_GUIDE.md) - How to add new platforms
- [Sample Payloads](docs/SAMPLE_PAYLOADS.md) - Example webhook payloads

## Supported Platforms

- ✅ Facebook Ads
- ✅ Instagram Ads
- ✅ Google Ads
- ✅ LinkedIn Ads
- ✅ WhatsApp Business
- ✅ Website Forms

## Architecture Highlights

### Adapter Pattern

All integrations use a pluggable adapter system. No platform-specific logic in controllers:

```python
# Adding a new platform is simple:
class NewPlatformAdapter(BaseIntegrationAdapter):
    async def authenticate(self): ...
    async def normalize_lead(self, payload, mapping): ...
```

### Field Mapping

Generic field mapping engine works with any platform:

```json
{
  "external_fields": {
    "platform_field": "global_field"
  }
}
```

### Multi-Tenant

Every record is scoped by `client_id` for complete data isolation.

## License

MIT

