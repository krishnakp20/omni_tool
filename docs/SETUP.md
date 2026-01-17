# Setup Guide

## Prerequisites

- Python 3.9+
- Node.js 18+
- MySQL 8.0+
- Redis (optional, for queue)

## Backend Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update values:

```bash
cp .env.example .env
```

Edit `.env`:
```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/lead_management
SECRET_KEY=your-secret-key-here
ENCRYPTION_KEY=your-32-byte-encryption-key-here
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

**Note**: `CORS_ORIGINS` can be either:
- Comma-separated string: `CORS_ORIGINS=http://localhost:3000,http://localhost:5173`
- JSON array: `CORS_ORIGINS=["http://localhost:3000","http://localhost:5173"]`
- Or **omit it entirely** to use defaults (recommended if using default ports)

**Important**: If you see a JSON parsing error for `CORS_ORIGINS`, either:
1. Remove the `CORS_ORIGINS` line from `.env` to use defaults, OR
2. Set it to a valid comma-separated string (no quotes needed)

**Important**: Generate secure keys:
```python
# For SECRET_KEY
import secrets
print(secrets.token_urlsafe(32))

# For ENCRYPTION_KEY (must be 32 bytes for Fernet)
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

### 3. Create Database

```sql
CREATE DATABASE lead_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Run Migrations

```bash
alembic upgrade head
```

### 5. Seed Platforms

```bash
python scripts/seed_platforms.py
```

### 6. Start Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Frontend Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment

Create `.env` file:

```env
VITE_API_URL=http://localhost:8000/api
```

### 3. Start Development Server

```bash
npm run dev
```

Frontend will be available at `http://localhost:3000`

## Initial Setup

### 1. Create First Client

You need to create a client in the database:

```sql
INSERT INTO clients (name, domain, status) 
VALUES ('My Company', 'mycompany.com', 'active');
```

Note the `id` of the created client.

### 2. Sign Up

Use the signup endpoint or UI with the client_id:

```bash
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "securepassword",
    "full_name": "Admin User",
    "client_id": 1
  }'
```

### 3. Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "securepassword"
  }'
```

## Production Deployment

### Backend

1. Use a production ASGI server (e.g., Gunicorn with Uvicorn workers)
2. Set up proper environment variables
3. Use a production database
4. Enable HTTPS
5. Set up proper CORS origins
6. Configure rate limiting
7. Set up monitoring and logging

### Frontend

1. Build for production:
```bash
npm run build
```

2. Serve with a web server (Nginx, Apache, etc.)
3. Configure API URL for production
4. Enable HTTPS

## Docker (Optional)

### Backend Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile

```dockerfile
FROM node:18-alpine as build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
```

## Troubleshooting

### Database Connection Issues

- Verify MySQL is running
- Check credentials in `.env`
- Ensure database exists
- Check firewall/network settings

### Migration Issues

- Ensure database is created
- Check Alembic configuration
- Verify SQLAlchemy connection string

### Frontend API Errors

- Check API URL in `.env`
- Verify backend is running
- Check CORS settings
- Verify authentication token

