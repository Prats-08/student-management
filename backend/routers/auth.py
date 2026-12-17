
from requests import Session
from security import verify_password, create_access_token, hash_password
from logger_config import logger
from fastapi import APIRouter, Depends, HTTPException
from database import get_db
from schemas import StudentCreate, LoginRequest, LoginResponse, MessageResponse
from enums import UserRole
from models import Student, User
from sqlalchemy import select, insert

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    try:
        user = db.scalar(
            select(User).where(User.email == payload.email.lower())
        )
        if not user or not verify_password(payload.password, user.password):
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password"
            )

        student_id = None

        if user.role == UserRole.USER:
            student = db.scalar(
                select(Student).where(Student.user_id == user.id)
            )

            if not student:
                raise HTTPException(
                    status_code=404,
                    detail="Student profile not found"
                )

            student_id = student.id

        return LoginResponse(
            access_token=create_access_token(user_id=user.id),
            user_id=user.id,
            student_id=student_id,
            user_role=user.role
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error occurred during login: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error occurred during login"
        )

@router.post("/register", response_model=MessageResponse)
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
            password=hash_password(student.password),
            role=UserRole.USER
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

        return MessageResponse(
            message="Student registered successfully"
        )

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        logger.exception(f"Error occurred during registration: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error occurred during registration"
        )