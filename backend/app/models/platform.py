from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from app.database import Base


class Platform(Base):
    __tablename__ = "platforms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)  # facebook, instagram, google, linkedin, whatsapp, website
    display_name = Column(String(255), nullable=False)
    auth_type = Column(String(50), nullable=False)  # oauth, api_key, webhook
    config_schema = Column(JSON, nullable=True)  # JSON schema for credentials
    status = Column(String(50), default="active")  # active, inactive
    icon_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())



