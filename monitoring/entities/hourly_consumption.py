from sqlalchemy import Column, String, Float, DateTime, UniqueConstraint
from data.database import Base
from uuid import uuid4

class HourlyConsumption(Base):
    __tablename__ = "hourly_consumption"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    device_id = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    hourly_value = Column(Float, nullable=False)

    __table_args__ = (UniqueConstraint('device_id', 'timestamp', name='_device_timestamp_uc'),)
