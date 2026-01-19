from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from app.models.lead import Lead
from app.models.integration import Integration
from app.models.field_mapping import FieldMapping
from app.models.platform import Platform
from app.services.adapter_factory import AdapterFactory


class LeadService:
    """Service for lead ingestion and management"""
    
    @staticmethod
    async def ingest_lead(
        db: Session,
        client_id: int,
        platform_id: int,
        payload: Dict[str, Any],
        source_id: Optional[str] = None,
        webhook_signature: Optional[str] = None
    ) -> Lead:
        """
        Ingest a lead from any platform
        
        Args:
            db: Database session
            client_id: Client ID
            platform_id: Platform ID
            payload: Raw lead payload
            source_id: Optional source ID (campaign_id, form_id, etc.)
            webhook_signature: Optional webhook signature for validation
        
        Returns:
            Created Lead object
        """
        # Get platform and integration
        platform = db.query(Platform).filter(Platform.id == platform_id).first()
        if not platform:
            raise ValueError(f"Platform {platform_id} not found")
        
        integration = db.query(Integration).filter(
            and_(
                Integration.client_id == client_id,
                Integration.platform_id == platform_id,
                Integration.status == "active"
            )
        ).first()
        
        if not integration:
            raise ValueError(f"No active integration found for platform {platform_id}")
        
        # Create adapter and validate webhook
        adapter = AdapterFactory.create_adapter(platform.name, integration.credentials)
        
        if webhook_signature:
            is_valid = await adapter.validate_webhook(payload, webhook_signature)
            if not is_valid:
                raise ValueError("Invalid webhook signature")
        
        # Get field mapping
        mapping_query = db.query(FieldMapping).filter(
            and_(
                FieldMapping.client_id == client_id,
                FieldMapping.platform_id == platform_id,
                FieldMapping.is_active == True
            )
        )
        
        if source_id:
            mapping_query = mapping_query.filter(FieldMapping.source_id == source_id)
        
        field_mapping = mapping_query.first()
        
        if not field_mapping:
            raise ValueError("No active field mapping found")
        
        # Normalize lead
        mapping_dict = field_mapping.mapping_json.get("external_fields", {})
        normalized = await adapter.normalize_lead(payload, mapping_dict)
        
        # Create lead record
        lead = Lead(
            client_id=client_id,
            platform_id=platform_id,
            lead_name=normalized.get("lead_name"),
            email=normalized.get("email"),
            phone=normalized.get("phone"),
            source=normalized.get("source"),
            platform=normalized.get("platform", platform.name),
            campaign_name=normalized.get("campaign_name"),
            adset_name=normalized.get("adset_name"),
            ad_name=normalized.get("ad_name"),
            utm_source=normalized.get("utm_source"),
            utm_medium=normalized.get("utm_medium"),
            utm_campaign=normalized.get("utm_campaign"),
            raw_payload=payload
        )
        
        db.add(lead)
        db.commit()
        db.refresh(lead)
        
        return lead
    
    @staticmethod
    def get_leads(
        db: Session,
        client_id: int,
        platform_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> tuple[list[Lead], int]:
        """Get leads with filtering"""
        query = db.query(Lead).filter(Lead.client_id == client_id)
        
        if platform_id:
            query = query.filter(Lead.platform_id == platform_id)
        
        if start_date:
            query = query.filter(Lead.created_at >= start_date)
        
        if end_date:
            query = query.filter(Lead.created_at <= end_date)
        
        total = query.count()
        leads = query.order_by(Lead.created_at.desc()).limit(limit).offset(offset).all()
        
        return leads, total
    
    @staticmethod
    def get_lead_stats(
        db: Session,
        client_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get lead statistics"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Total leads
        total_leads = db.query(func.count(Lead.id)).filter(
            and_(
                Lead.client_id == client_id,
                Lead.created_at >= start_date
            )
        ).scalar()
        
        # Leads by platform
        leads_by_platform = db.query(
            Platform.name,
            func.count(Lead.id).label("count")
        ).join(
            Lead, Platform.id == Lead.platform_id
        ).filter(
            and_(
                Lead.client_id == client_id,
                Lead.created_at >= start_date
            )
        ).group_by(Platform.name).all()
        
        # Today's leads
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_leads = db.query(func.count(Lead.id)).filter(
            and_(
                Lead.client_id == client_id,
                Lead.created_at >= today_start
            )
        ).scalar()
        
        # Last 7 days
        week_start = datetime.utcnow() - timedelta(days=7)
        week_leads = db.query(func.count(Lead.id)).filter(
            and_(
                Lead.client_id == client_id,
                Lead.created_at >= week_start
            )
        ).scalar()
        
        return {
            "total": total_leads or 0,
            "today": today_leads or 0,
            "last_7_days": week_leads or 0,
            "last_30_days": total_leads or 0,
            "by_platform": {name: count for name, count in leads_by_platform}
        }



