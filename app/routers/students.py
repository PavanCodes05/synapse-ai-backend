import os
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from .. import schemas, models, database, auth

router = APIRouter(
    prefix="/students",
    tags=["Students"]
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/", response_model=List[schemas.StudentResponse])
def get_students(
    skip: int = 0, limit: int = 100, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # RBAC filtering
    query = db.query(models.Student)
    if current_user.role == "Faculty":
        query = query.filter(models.Student.department == current_user.department)
        
    students = query.offset(skip).limit(limit).all()
    return students

@router.get("/{student_id}", response_model=schemas.StudentResponse)
def get_student(
    student_id: int, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    # RBAC check
    if current_user.role == "Faculty" and student.department != current_user.department:
        raise HTTPException(status_code=403, detail="Not authorized to view student from other department")
        
    return student

@router.post("/", response_model=schemas.StudentResponse)
def create_student(
    student: schemas.StudentBase, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # RBAC check
    if current_user.role == "Faculty" and student.department != current_user.department:
        raise HTTPException(status_code=403, detail="Not authorized to add student for other department")
        
    # Check if exists
    db_student = db.query(models.Student).filter(models.Student.register_number == student.register_number).first()
    if db_student:
        raise HTTPException(status_code=400, detail="Register number already registered")
        
    new_student = models.Student(**student.dict())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

@router.post("/{student_id}/resume")
async def upload_resume(
    student_id: int, 
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    if current_user.role == "Faculty" and student.department != current_user.department:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    # Save file
    file_extension = file.filename.split(".")[-1]
    filename = f"resume_{student.register_number}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
        
    # Update DB
    student.resume_url = file_path
    db.commit()
    
    return {"message": "Resume uploaded successfully", "resume_url": file_path}
