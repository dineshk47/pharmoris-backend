import hashlib
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.models.models import AuditLog

class AuditService:
    @staticmethod
    def hash_user_id(user_id: str) -> str:
        """Hash user ID using SHA-256 for GDPR compliance."""
        return hashlib.sha256(user_id.encode()).hexdigest()
    
    @staticmethod
    def hash_ip_address(ip_address: str) -> str:
        """Hash IP address using SHA-256 for privacy."""
        return hashlib.sha256(ip_address.encode()).hexdigest()
    
    @staticmethod
    def log_action(
        db: Session,
        user_id: str,
        action: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        ip_address: Optional[str] = None
    ):
        """Log an action to the audit trail."""
        audit_entry = AuditLog(
            user_id_hash=AuditService.hash_user_id(user_id),
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address_hash=AuditService.hash_ip_address(ip_address) if ip_address else None,
            timestamp=datetime.utcnow()
        )
        db.add(audit_entry)
        db.commit()
        return audit_entry