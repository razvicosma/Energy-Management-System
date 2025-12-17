from sqlalchemy import Column, String, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from data.database import Base
import uuid

class MonitoredDevice(Base):
    __tablename__ = "monitored_devices"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    max_consumption = Column(Float, nullable=False)
    owner_id = Column(UUID(as_uuid=True), nullable=False)
