from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from app.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    
    # Action details - SECURITY ISSUE: Storing sensitive data in logs
    action = Column(String(100), index=True)
    entity_type = Column(String(50))
    entity_id = Column(Integer)
    
    # Changes made
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    
    # Context - SECURITY ISSUE: Storing IP and user agent
    ip_address = Column(String(50))
    user_agent = Column(String(255), nullable=True)
    
    # Status
    status = Column(String(20), default="success")
    error_message = Column(Text, nullable=True)  # SECURITY ISSUE: Stack traces may be exposed
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<AuditLog {self.action} - {self.entity_type}>"
