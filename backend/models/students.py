from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from models import Student_Subjects

class Student(Base):
    __tablename__ = "Student"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column()
    password: Mapped[str] = mapped_column()
    standard: Mapped[int] = mapped_column()
    email: Mapped[str] = mapped_column(unique=True)

    subjects : Mapped[list["Student_Subjects"]] = relationship("Student_Subjects", back_populates="student")