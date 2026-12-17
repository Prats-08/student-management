from sqlalchemy.orm import Mapped, mapped_column, relationship


from database import Base
from models import Student_Subjects

class Subject(Base):
    __tablename__ = "Subject"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    students : Mapped[list["Student_Subjects"]] = relationship("Student_Subjects", back_populates="subject")