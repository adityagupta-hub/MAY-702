from pydantic import BaseModel
from typing import List, Optional


class NotificationPreferences(BaseModel):
    email_notifications: bool = True
    sms_notifications: bool = True
    push_notifications: bool = True
    promotional_emails: bool = False


class NotificationResponse(BaseModel):
    id: int
    notification_type: str
    channel: str
    subject: str
    message: str
    is_sent: bool
    is_read: bool
    created_at: str

    class Config:
        from_attributes = True
