from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from enum import Enum


class AlertType(str, Enum):
    OVERCONSUMPTION = "overconsumption"
    DEVICE_OFFLINE = "device_offline"
    THRESHOLD_WARNING = "threshold_warning"


class AlertMessage(BaseModel):
    """Schema for real-time alert messages."""
    device_id: str
    user_id: str
    alert_type: AlertType
    message: str
    threshold: Optional[float] = None
    current_value: Optional[float] = None
    timestamp: datetime

    class Config:
        from_attributes = True
