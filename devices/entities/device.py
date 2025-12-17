from sqlalchemy import Column, String, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from uuid import uuid4
from data.database import Base
from sqlalchemy.orm import relationship

class Device(Base):
    __tablename__ = "devices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String, nullable=False)
    max_consumption = Column(Float, nullable=False)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("known_users.id"), nullable=False)
    
    owner = relationship("KnownUser")