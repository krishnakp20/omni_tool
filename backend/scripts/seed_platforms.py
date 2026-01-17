"""
Script to seed initial platforms into the database
Run this after initial migration

Usage:
    cd backend
    python scripts/seed_platforms.py
"""
import sys
import os
from pathlib import Path

# Add parent directory to path so we can import app
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

# Change to backend directory to ensure .env is found
os.chdir(backend_dir)

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.platform import Platform


def seed_platforms():
    """Seed initial platforms"""
    db: Session = SessionLocal()
    
    platforms = [
        {
            "name": "facebook",
            "display_name": "Facebook Ads",
            "auth_type": "oauth",
            "status": "active",
            "config_schema": {
                "type": "object",
                "properties": {
                    "access_token": {"type": "string"},
                    "app_secret": {"type": "string"}
                },
                "required": ["access_token"]
            }
        },
        {
            "name": "instagram",
            "display_name": "Instagram Ads",
            "auth_type": "oauth",
            "status": "active",
            "config_schema": {
                "type": "object",
                "properties": {
                    "access_token": {"type": "string"},
                    "app_secret": {"type": "string"}
                },
                "required": ["access_token"]
            }
        },
        {
            "name": "google",
            "display_name": "Google Ads",
            "auth_type": "oauth",
            "status": "active",
            "config_schema": {
                "type": "object",
                "properties": {
                    "access_token": {"type": "string"},
                    "refresh_token": {"type": "string"},
                    "customer_id": {"type": "string"}
                },
                "required": ["access_token"]
            }
        },
        {
            "name": "linkedin",
            "display_name": "LinkedIn Ads",
            "auth_type": "oauth",
            "status": "active",
            "config_schema": {
                "type": "object",
                "properties": {
                    "access_token": {"type": "string"}
                },
                "required": ["access_token"]
            }
        },
        {
            "name": "whatsapp",
            "display_name": "WhatsApp Business",
            "auth_type": "api_key",
            "status": "active",
            "config_schema": {
                "type": "object",
                "properties": {
                    "access_token": {"type": "string"},
                    "phone_number_id": {"type": "string"}
                },
                "required": ["access_token", "phone_number_id"]
            }
        },
        {
            "name": "website",
            "display_name": "Website Forms",
            "auth_type": "webhook",
            "status": "active",
            "config_schema": {
                "type": "object",
                "properties": {
                    "api_key": {"type": "string"},
                    "website_id": {"type": "string"}
                },
                "required": ["api_key"]
            }
        },
    ]
    
    for platform_data in platforms:
        existing = db.query(Platform).filter(Platform.name == platform_data["name"]).first()
        if not existing:
            platform = Platform(**platform_data)
            db.add(platform)
            print(f"Created platform: {platform_data['display_name']}")
        else:
            print(f"Platform already exists: {platform_data['display_name']}")
    
    db.commit()
    print("Platform seeding completed!")


if __name__ == "__main__":
    seed_platforms()

