from sqlalchemy import Column, Integer, String
from data.database import Base
from sqlalchemy.dialects.postgresql import UUID
from uuid import uuid4

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="CLIENT")