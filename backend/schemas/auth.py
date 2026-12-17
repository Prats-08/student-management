from pydantic import BaseModel, EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    student_id: int

class LoginRequest(BaseModel):
    email: EmailStr
    password: str