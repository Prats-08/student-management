from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from sqlalchemy import Enum as SQLAlchemyEnum
from enums import UserRole
from database import Base
from models import Student

class User(Base):
    __tablename__ = "User"

    id : Mapped[int] = mapped_column(primary_key=True)
    user_id : Mapped[int] = mapped_column(ForeignKey(Student.id))
    password: Mapped[str] = mapped_column() 
    role: Mapped[UserRole] = mapped_column(
        SQLAlchemyEnum(UserRole),
        default=UserRole.USER,
        nullable=False
    )    
    email: Mapped[str] = mapped_column(unique=True)