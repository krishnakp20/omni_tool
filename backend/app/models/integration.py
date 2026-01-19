from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Integration(Base):
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=False)
    credentials = Column(JSON, nullable=False)  # Encrypted credentials
    account_id = Column(String(255), nullable=True)  # External account ID
    account_name = Column(String(255), nullable=True)
    status = Column(String(50), default="active")  # active, inactive, error
    last_sync_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(String(1000), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    client = relationship("Client", back_populates="integrations")
    platform = relationship("Platform")
    field_mappings = relationship("FieldMapping", back_populates="integration")



