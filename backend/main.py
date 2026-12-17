from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import insert, select, delete
from sqlalchemy.orm import Session, selectinload

from routers import auth
from database import get_db
from models import Student, Subject, Student_Subjects, User
from schemas import  StudentSubject, StudentUpdate, SubjectBase, StudentResponse
from security import  get_current_user, get_admin_user
from logger_config import logger
from enums import UserRole

app = FastAPI(title="Student Management System")
app.include_router(auth.router)

def ensure_owner_or_admin(student: Student, user: User):
    if user.role != UserRole.ADMIN and student.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not allowed")

@app.get("/students" ,response_model= list[StudentResponse])
def get_students(db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    try:
        stmt = (
            select(Student)
            .options(
                selectinload(Student.subjects)
                .selectinload(Student_Subjects.subject)
            )
        )

        students = db.scalars(stmt).all()
        

        result = [
            {
                "student_id": student.id,
                "student_name": student.name,
                "student_email": student.user.email,
                "student_standard": student.standard,
                "subjects": [
                    {
                        "mapping_id" : mapping.id,
                        "subject_id": mapping.subject_id,
                        "subject_name": mapping.subject.name
                    }
                    for mapping in student.subjects
                ]
            }
            for student in students
        ]

        return result

    except Exception as e:
        logger.exception("Error occurred while fetching students")
        raise HTTPException(
            status_code=500,
            detail="Error occurred while fetching students"
        )

@app.get("/subjects")
async def get_subjects(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        stmt = select(Subject)
        subjects = db.scalars(stmt).all()
    except Exception as e:
        logger.exception(f"Error occurred while fetching subjects: {e}")
        raise HTTPException(status_code=500, detail="Error occurred while fetching subjects")
    return subjects

@app.get("/students/{student_id}", response_model=StudentResponse)
async def get_student(student_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    stmt = (
        select(Student)
        .options(
            selectinload(Student.subjects)
            .selectinload(Student_Subjects.subject)
        )
        .where(Student.id == student_id)
    )
    try:
        student = db.scalar(stmt)
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        ensure_owner_or_admin(student, current_user)
        result = {
            "student_id": student.id,
            "student_name": student.name,
            "student_email": student.user.email,
            "student_standard": student.standard,
            "subjects": [
                {
                    "mapping_id": mapping.id,
                    "subject_id": mapping.subject_id,
                    "subject_name": mapping.subject.name
                }
                for mapping in student.subjects
            ]
        }
        print(result)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error occurred while fetching student: {e}")
        raise HTTPException(status_code=500, detail="Error occurred while fetching student")

@app.post("/subjects")
async def assign_subject_to_student(data: StudentSubject, db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    try:
        student = db.get(Student, data.student_id)
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        ensure_owner_or_admin(student, current_user)

        subject_stmt = select(Subject).where(Subject.id == data.subject_id)
        subject = db.scalar(subject_stmt)

        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )
        
        subject_mapping_stmt = select(Student_Subjects).where(
            Student_Subjects.student_id == data.student_id,
            Student_Subjects.subject_id == data.subject_id
        )
        existing_mapping = db.scalar(subject_mapping_stmt)
        if existing_mapping:
            raise HTTPException(
                status_code=409,
                detail="Subject already assigned to student"
            )
        
        mapping = Student_Subjects(student_id=data.student_id, subject_id=data.subject_id)
        db.add(mapping)
        db.commit()
        return {"message": "Subject assigned to student", "mapping_id": mapping.id}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.exception(f"Error occurred while assigning subject to student: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error occurred while assigning subject to student",
        )

@app.patch("/students/update/{student_id}")
async def update_student_detail(
    student_id: int,
    data: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        stmt = select(Student).where(Student.id == student_id)
        student = db.scalar(stmt)
        if not student:
            raise HTTPException(
                status_code=404,
                detail="Student not found."
            )

        ensure_owner_or_admin(student, current_user)

        update_data = data.model_dump(exclude_unset=True, exclude_none=True)

        for key, value in update_data.items():
            setattr(student, key, value)

        db.commit()

        return {
            "message": "Student details updated successfully.",
            "data": student
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        logger.exception(f"Error occurred while updating the student: {e}")

        raise HTTPException(
            status_code=500,
            detail="Error occurred while updating the student details."
        )

@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    try:
        student = db.get(Student, student_id)

        if not student:
            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        db.execute(
            delete(Student_Subjects).where(
                Student_Subjects.student_id == student_id
            )
        )

        # Delete student
        db.delete(student)
        # delete the related user 
        db.delete(student.user)

        db.commit()

        return {
            "message": "Student and related subject mappings deleted successfully",
            "student_id": student_id
        }

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        logger.exception("Error deleting student")
        raise HTTPException(
            status_code=500,
            detail="Failed to delete student"
        )

@app.delete("/subjects/{mapping_id}")
async def remove_subject_from_student(mapping_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        mapping = db.get(Student_Subjects, mapping_id)
        if not mapping:
            raise HTTPException(status_code=404, detail="Mapping not found")
        
        ensure_owner_or_admin(mapping.student, current_user)       

        db.delete(mapping)
        db.commit()
        return {"message": "Subject removed from student", "mapping_id": mapping_id}
    except HTTPException :
        raise 
    except Exception as e:
        logger.exception(f"Error occurred while removing subject from student: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error occurred while removing subject from student",
        )

@app.post("/add-subjects")
async def add_subjects(subject : SubjectBase, db:Session = Depends(get_db), current_user : User = Depends(get_admin_user)):
    try:
        stmt = select(Subject).where(Subject.name==subject.subject_name)
        already_added = db.scalar(stmt)
        if already_added:
            raise HTTPException(
                status_code=409,
                detail="Subject already present"
            )
        subject = Subject(name=subject.subject_name)
        db.add(subject)
        db.commit()
        return subject
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error occured while adding subject: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error occurred while adding subject"
        )

