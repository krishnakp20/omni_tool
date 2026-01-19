from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    domain = Column(String(255), unique=True, nullable=True, index=True)
    status = Column(String(50), default="active")  # active, suspended, inactive
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    users = relationship("User", back_populates="client")
    integrations = relationship("Integration", back_populates="client")
    field_mappings = relationship("FieldMapping", back_populates="client")
    leads = relationship("Lead", back_populates="client")



