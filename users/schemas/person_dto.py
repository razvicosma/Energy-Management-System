from pydantic import BaseModel, EmailStr, field_validator
from uuid import UUID
from typing import Optional

class PersonDTO(BaseModel):
    id: UUID
    name: str
    email: EmailStr

    class Config:
        from_attributes = True

class PersonDetailsDTO(BaseModel):
    name: str
    email: EmailStr
    age: Optional[int]
    password: str
    role: str

    class Config:
        from_attributes = True

    @field_validator("age")
    def check_age(cls, val):
        if val is not None and (val < 18):
            raise ValueError("Age must be greater or equal to 18")
        return val

class PersonEditDTO(BaseModel):
    name: str
    email: EmailStr
    age: Optional[int]

    class Config:
        from_attributes = True

    @field_validator("age")
    def check_age(cls, val):
        if val is not None and (val < 18):
            raise ValueError("Age must be greater or equal to 18")
        return val
