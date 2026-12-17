from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey

from database import Base
from models import Student_Subjects

class Student(Base):
    __tablename__ = "Student"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column()
    standard: Mapped[int] = mapped_column()
    user_id: Mapped[int] = mapped_column(
        ForeignKey("User.id"),
        unique=True
    )
    subjects = relationship(
        "Student_Subjects",
        back_populates="student",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    user = relationship("User", back_populates="student")