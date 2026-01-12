from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from enum import Enum


class SenderType(str, Enum):
    USER = "user"
    ADMIN = "admin"
    SYSTEM = "system"
    BOT = "bot"


class MessageCreate(BaseModel):
    content: str
    sender_type: SenderType


class Message(BaseModel):
    id: str
    user_id: str
    content: str
    sender_type: SenderType
    timestamp: datetime
    sender_name: Optional[str] = None
    read_by_user: bool = False
    read_by_admin: bool = False

    class Config:
        from_attributes = True


class ChatSession(BaseModel):
    user_id: str
    user_name: Optional[str] = None
    messages: list[Message] = []
    is_active: bool = True
