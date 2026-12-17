from pydantic import BaseModel, Field, EmailStr, ConfigDict

class StudentCreate(BaseModel):
    name: str
    password : str
    standard: int
    email: EmailStr

class SubjectBase(BaseModel):
    subject_id: int | None = Field(validation_alias="id", default = None)
    subject_name: str = Field(validation_alias="name")

    model_config = ConfigDict(from_attributes=True)

class StudentView(BaseModel):
    id: int
    name: str
    standard: int
    email: EmailStr
    subjects: list[str] = Field(default_factory=list)

class StudentUpdate(BaseModel):
    name : str| None = None
    standard : int | None = None 

class StudentSubject(BaseModel):
    student_id: int
    subject_id: int

class SubjectResponse(BaseModel):
    mapping_id : int | None 
    subject_id: int
    subject_name: str

class StudentResponse(BaseModel):
    student_id: int
    student_name: str
    student_email: EmailStr
    student_standard: int
    subjects: list[SubjectResponse]
 
