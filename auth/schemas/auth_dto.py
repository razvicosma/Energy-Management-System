from pydantic import BaseModel

class RegisterDTO(BaseModel):
    username: str
    password: str
    role: str = "CLIENT"

class LoginDTO(BaseModel):
    username: str
    password: str

class TokenDTO(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UpdateRoleDTO(BaseModel):
    role: str