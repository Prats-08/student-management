
from database import SessionLocal
from models import Subject


subjects = [
    Subject(name="Maths"),
    Subject(name="Science"),
    Subject(name="Physics"),
    Subject(name="Chemistry"),
    Subject(name="Biology"),
    Subject(name="History"),
    Subject(name="Geography"),
    Subject(name="English"),
    Subject(name="Computer Science"),
    Subject(name="Physical Education"),
    Subject(name="Political Science"),
]
with SessionLocal() as db:
    db.add_all(subjects)
    db.commit()