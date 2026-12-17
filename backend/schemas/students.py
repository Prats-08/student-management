from pydantic import BaseModel, Field, EmailStr

class StudentCreate(BaseModel):
    name: str
    password : str
    standard: int
    email: EmailStr

class StudentView(BaseModel):
    id: int
    name: str
    standard: int
    email: EmailStr
    subjects: list[str] = Field(default_factory=list)

class StudentUpdate(BaseModel):
    name : str| None = None
    standard : int | None = None 
    email : EmailStr | None = None 
