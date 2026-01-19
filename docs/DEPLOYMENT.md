# Deployment Guide

This guide covers deploying the Lead Management System to production.

## Architecture Overview

- **Frontend**: Deploy to Vercel (recommended) or Netlify
- **Backend**: Deploy to Railway, Render, or Fly.io (recommended)
- **Database**: Use managed MySQL service (PlanetScale, Supabase, Railway, or AWS RDS)

## Option 1: Frontend on Vercel + Backend on Railway (Recommended)

### Frontend Deployment (Vercel)

1. **Install Vercel CLI** (optional, or use web interface):
   ```bash
   npm i -g vercel
   ```

2. **Deploy from frontend directory**:
   ```bash
   cd frontend
   vercel
   ```

   Or connect your GitHub repo to Vercel:
   - Go to [vercel.com](https://vercel.com)
   - Import your repository
   - Set root directory to `frontend`
   - Add environment variable:
     ```
     VITE_API_URL=https://your-backend-url.com/api
     ```
   - Deploy

3. **Environment Variables**:
   - `VITE_API_URL`: Your backend API URL (e.g., `https://your-app.railway.app/api`)

### Backend Deployment (Railway)

1. **Create Railway account**: [railway.app](https://railway.app)

2. **Create new project**:
   - Click "New Project"
   - Select "Deploy from GitHub repo" (or upload code)

3. **Add MySQL Database**:
   - Click "New" → "Database" → "MySQL"
   - Railway will provide connection details

4. **Configure Environment Variables**:
   In Railway project settings, add:
   ```
   DATABASE_URL=mysql+pymysql://user:password@host:port/database
   SECRET_KEY=your-secret-key-here
   ENCRYPTION_KEY=your-32-byte-encryption-key-here
   CORS_ORIGINS=https://your-frontend.vercel.app
   ```

   **Generate keys**:
   ```python
   # For SECRET_KEY
   import secrets
   print(secrets.token_urlsafe(32))
   
   # For ENCRYPTION_KEY
   from cryptography.fernet import Fernet
   print(Fernet.generate_key().decode())
   ```

5. **Set Build Command**:
   Railway should auto-detect Python, but ensure:
   - Build Command: (leave empty or `pip install -r requirements.txt`)
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

6. **Run Migrations**:
   After first deployment, run migrations:
   ```bash
   # In Railway, use the CLI or add a one-time service
   railway run alembic upgrade head
   railway run python scripts/seed_platforms.py
   ```

7. **Get Backend URL**:
   - Railway provides a URL like `https://your-app.railway.app`
   - Update frontend `VITE_API_URL` to point to this

### Database Setup

1. **Run migrations**:
   ```bash
   railway run alembic upgrade head
   ```

2. **Seed platforms**:
   ```bash
   railway run python scripts/seed_platforms.py
   ```

3. **Create initial client**:
   ```bash
   railway run python scripts/create_client.py
   ```
   Or manually via Railway's database interface:
   ```sql
   INSERT INTO clients (name, domain, status) 
   VALUES ('My Company', 'mycompany.com', 'active');
   ```

## Option 2: Full Stack on Vercel (Advanced)

Vercel supports Python serverless functions, but FastAPI with database connections works better as a long-running service. If you still want to try:

### Backend as Serverless Functions

1. **Create `api/` directory in project root**:
   ```
   api/
   └── index.py  # Serverless entry point
   ```

2. **Create `vercel.json` in root**:
   ```json
   {
     "builds": [
       {
         "src": "api/index.py",
         "use": "@vercel/python"
       }
     ],
     "routes": [
       {
         "src": "/api/(.*)",
         "dest": "api/index.py"
       }
     ]
   }
   ```

3. **Create `api/index.py`**:
   ```python
   from app.main import app
   from mangum import Mangum
   
   handler = Mangum(app)
   ```

4. **Add to requirements.txt**:
   ```
   mangum==0.17.0
   ```

**⚠️ Limitations**:
- Cold starts can be slow
- Database connection pooling issues
- Webhook timeouts (10s limit on free tier)
- Not ideal for long-running processes

**Recommendation**: Use Railway or Render for backend instead.

## Option 3: Backend on Render

1. **Create account**: [render.com](https://render.com)

2. **Create Web Service**:
   - Connect GitHub repo
   - Set root directory to `backend`
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

3. **Add PostgreSQL Database** (Render uses PostgreSQL):
   - Create PostgreSQL database
   - Update `DATABASE_URL` to PostgreSQL format:
     ```
     DATABASE_URL=postgresql://user:password@host:port/database
     ```

4. **Update requirements.txt** (if using PostgreSQL):
   ```
   psycopg2-binary==2.9.9  # Add this
   ```

5. **Environment Variables**:
   Same as Railway setup above

## Environment Variables Summary

### Frontend (.env or Vercel)
```
VITE_API_URL=https://your-backend-url.com/api
```

### Backend
```
DATABASE_URL=mysql+pymysql://user:password@host:port/database
SECRET_KEY=your-secret-key-here
ENCRYPTION_KEY=your-32-byte-encryption-key-here
CORS_ORIGINS=https://your-frontend.vercel.app
```

## Post-Deployment Checklist

- [ ] Backend is running and accessible
- [ ] Database migrations completed
- [ ] Platforms seeded (`seed_platforms.py`)
- [ ] Initial client created
- [ ] Frontend environment variable points to backend
- [ ] CORS configured correctly
- [ ] Test authentication (signup/login)
- [ ] Test webhook endpoint (if using)
- [ ] Update Meta/Facebook webhook URL to production backend

## Webhook Configuration for Production

After deploying backend, update your Meta app webhook URL:

1. Go to [Meta for Developers](https://developers.facebook.com)
2. Select your app
3. Go to **Webhooks** → **Page** → **Leadgen**
4. Update **Callback URL** to:
   ```
   https://your-backend-url.com/api/webhooks/facebook
   ```
5. Set **Verify Token** (if required by your backend)
6. Subscribe to **leadgen** events

## Troubleshooting

### Frontend can't connect to backend
- Check `VITE_API_URL` is correct
- Verify backend is running
- Check CORS settings in backend

### Database connection errors
- Verify `DATABASE_URL` format
- Check database is accessible from backend
- Ensure migrations ran successfully

### Webhooks not working
- Verify webhook URL is publicly accessible
- Check webhook signature validation
- Review backend logs for errors

## Cost Estimates

### Vercel (Frontend)
- **Free tier**: 100GB bandwidth/month, unlimited deployments
- **Pro**: $20/month for more bandwidth

### Railway (Backend + Database)
- **Free tier**: $5 credit/month
- **Hobby**: ~$5-10/month for small apps

### Render
- **Free tier**: Spins down after inactivity
- **Starter**: $7/month for always-on

## Recommended Production Stack

- **Frontend**: Vercel (free tier sufficient)
- **Backend**: Railway or Render ($5-10/month)
- **Database**: Railway MySQL or PlanetScale (free tier available)

