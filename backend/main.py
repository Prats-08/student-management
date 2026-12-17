from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import insert, select, update
from sqlalchemy.orm import Session, selectinload

from routers import auth
from database import get_db
from models import Student, Subject, Student_Subjects
from schemas import  StudentSubject, StudentUpdate
from security import  get_current_user
from logger_config import logger

app = FastAPI(title="Student Management System")
app.include_router(auth.router)

# @app.get("/students")
# async def get_students(db: Session = Depends(get_db)):
#     try:
#         stmt = select(Student).options(selectinload(Student.subjects))
#         students = db.scalars(stmt).all()
#         print(students)
#         pass
#     except Exception as e:
#         logger.exception(f"Error occurred while fetching students: {e}")
#         raise HTTPException(status_code=500, detail="Error occurred while fetching students")
#     return {"data": students}


@app.get("/subjects")
async def get_subjects(db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    try:
        stmt = select(Subject)
        subjects = db.scalars(stmt).all()
    except Exception as e:
        logger.exception(f"Error occurred while fetching subjects: {e}")
        raise HTTPException(status_code=500, detail="Error occurred while fetching subjects")
    return {"data": subjects}

@app.get("/students/{student_id}")
async def get_student(student_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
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
        result = {
            "student_id": student.id,
            "student_name": student.name,
            "student_email": student.email,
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
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error occurred while fetching student: {e}")
        raise HTTPException(status_code=500, detail="Error occurred while fetching student")

@app.post("/subjects")
async def assign_subject_to_student(data: StudentSubject, db: Session = Depends(get_db),current_user: str = Depends(get_current_user)):
    if not data.subject_id:
        logger.exception(f"Error occurred while assigning subject to student: {e}")
        raise HTTPException(status_code=400, detail="subject_id must not be empty")

    rows = [
        {"student_id": data.student_id, "subject_id": subj_id}
        for subj_id in data.subject_id
    ]

    try:
        db.execute(insert(Student_Subjects), rows)
        db.commit()
    except Exception as e:
        db.rollback()
        logger.exception(f"Error occurred while assigning subject to student: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error occurred while assigning subject to student",
        )

    return {"message": "Subject assigned to student", "data": data}


@app.patch("/students/update/{student_id}")
async def update_student_detail(
    student_id: int,
    data: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    try:
        stmt = select(Student).where(Student.id == student_id)
        student = db.scalar(stmt)

        if not student:
            raise HTTPException(
                status_code=404,
                detail="Student not found."
            )

        update_data = data.model_dump(exclude_unset=True)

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

@app.delete("/subjects/{mapping_id}")
async def remove_subject_from_student(mapping_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    try:
        stmt = select(Student_Subjects).where(Student_Subjects.id == mapping_id)
        mapping = db.scalar(stmt)
        if not mapping:
            raise HTTPException(status_code=404, detail="Mapping not found")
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