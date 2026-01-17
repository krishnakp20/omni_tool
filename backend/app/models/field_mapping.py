from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class FieldMapping(Base):
    __tablename__ = "field_mappings"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=False)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=True)
    source_id = Column(String(255), nullable=True)  # campaign_id, form_id, phone_number, website_id
    source_type = Column(String(100), nullable=True)  # campaign, form, phone, website
    mapping_json = Column(JSON, nullable=False)  # { "external_fields": { "field1": "global_field1" } }
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    client = relationship("Client", back_populates="field_mappings")
    platform = relationship("Platform")
    integration = relationship("Integration", back_populates="field_mappings")

