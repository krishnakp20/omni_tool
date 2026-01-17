from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import auth, integrations, platforms, field_mappings, leads, webhooks

app = FastAPI(
    title="Lead Management System API",
    description="Multi-tenant lead management system with adapter-based integrations",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*", "Authorization", "Content-Type"],
    expose_headers=["*"],
)

# Include routers with /api prefix
app.include_router(auth.router, prefix="/api")
app.include_router(platforms.router, prefix="/api")
app.include_router(integrations.router, prefix="/api")
app.include_router(field_mappings.router, prefix="/api")
app.include_router(leads.router, prefix="/api")
app.include_router(webhooks.router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "Lead Management System API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}



