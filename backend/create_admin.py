from database import SessionLocal
from models import User
from enums import UserRole
from security import hash_password

user = User(
    email="Pratiksha@gmail.com".lower(),
    password=hash_password("Test@123"),
    role=UserRole.ADMIN
)

with SessionLocal() as db:
    db.add(user)
    db.commit()