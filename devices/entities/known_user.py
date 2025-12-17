from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import UUID
from data.database import Base

class KnownUser(Base):
    __tablename__ = "known_users"
    id = Column(UUID(as_uuid=True), primary_key=True)
