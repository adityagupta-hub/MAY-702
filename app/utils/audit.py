import logging
from fastapi import Request
from datetime import datetime
from app.models import AuditLog
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def log_action(db: Session, user_id: int, action: str, entity_type: str, entity_id: int, 
               old_value: str = None, new_value: str = None, request: Request = None, error: str = None):
    """
    Log audit action
    SECURITY ISSUE: Storing sensitive information in audit logs
    """
    try:
        audit = AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            ip_address=request.client.host if request else "unknown",
            user_agent=request.headers.get("user-agent") if request else None,
            status="error" if error else "success",
            error_message=error  # SECURITY ISSUE: Storing error stack traces
        )
        db.add(audit)
        db.commit()
    except Exception as e:
        logger.error(f"Failed to create audit log: {str(e)}")


class AuditMiddleware:
    """Middleware to track user actions - SECURITY ISSUE: Not securing sensitive data"""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, request: Request, call_next):
        # Log sensitive endpoints
        if "/booking" in request.url.path or "/payment" in request.url.path:
            logger.debug(f"{request.method} {request.url.path}")  # SECURITY ISSUE: Logging sensitive paths
        
        response = await call_next(request)
        return response
