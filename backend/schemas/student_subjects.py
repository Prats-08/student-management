from pydantic import BaseModel

class StudentSubject(BaseModel):
    student_id: int
    subject_id: list[int]
