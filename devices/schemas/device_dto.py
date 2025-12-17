from pydantic import BaseModel, field_validator
from uuid import UUID

class DeviceDTO(BaseModel):
    id: UUID
    name: str
    max_consumption: float
    owner_id: UUID

    class Config:
        from_attributes = True

class DeviceDetailsDTO(BaseModel):
    name: str
    max_consumption: float
    owner_id: UUID

    @field_validator("max_consumption")
    def check_max_consumption(cls, val):
        if val <= 0:
            raise ValueError("Max consumption must be greater than 0")
        return val

    @field_validator("name")
    def check_name(cls, val):
        if not val or not val.strip():
            raise ValueError("Device name cannot be empty")
        return val.strip()