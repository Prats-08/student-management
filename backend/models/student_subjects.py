from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

class Student_Subjects(Base):
    __tablename__ = "Student_Subjects"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("Student.id", ondelete="CASCADE"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("Subject.id"))

    student = relationship("Student", back_populates="subjects")
    subject = relationship("Subject", back_populates="students")