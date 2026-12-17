
from requests import Session
from security import verify_password, create_access_token, hash_password
from logger_config import logger
from fastapi import APIRouter, Depends, HTTPException
from database import get_db
from schemas import StudentCreate, LoginRequest, Token
from models import Student, User
from sqlalchemy import select, insert

router = APIRouter(prefix="/auth", tags=["auth"])



@router.post("/login", response_model=Token)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    try:
        user = db.scalar(
            select(User).where(User.email == payload.email.lower())
        )

        if not user or not verify_password(
            payload.password,
            user.password_hash
        ):
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password"
            )

        return Token(
            access_token=create_access_token(user.id),
            student_id=user.id
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error occurred during login: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error occurred during login"
        )


@router.post("/register")
def register_student(
    student: StudentCreate,
    db: Session = Depends(get_db)
):
    try:
        email = student.email.lower()

        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        user = User(
            email=email,
            password_hash=hash_password(student.password),
            role="STUDENT"
        )

        db.add(user)
        db.flush()

        new_student = Student(
            user_id=user.id,
            name=student.name,
            standard=student.standard
        )

        db.add(new_student)
        db.commit()

        return {"message": "Student registered successfully"}

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        logger.exception("Error occurred during registration")
        raise HTTPException(
            status_code=500,
            detail="Error occurred during registration"
        )
    try:
        student.email = student.email.lower()
        if db.scalar(select(Student).where(Student.email == student.email)):
            raise HTTPException(status_code=409, detail="Email already registered")
        student.password = hash_password(student.password)
        stmt = insert(Student).values(**student.model_dump())
        db.execute(stmt)
        db.commit()
        pass
    except Exception as e:
        logger.exception(f"Error occurred while creating student: {e}")
        raise HTTPException(status_code=500, detail="Error occurred while creating student")
    return {"message": "Student created", "student": student}