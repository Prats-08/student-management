from pydantic import BaseModel, EmailStr
from enums import UserRole

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginResponse(Token):
    user_id: int
    user_role: UserRole
    student_id: int | None = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class MessageResponse(BaseModel):
    message: str