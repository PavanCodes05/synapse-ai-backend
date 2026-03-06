from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import schemas, models, database, auth

router = APIRouter(
    prefix="/jobs",
    tags=["Job Descriptions"]
)

@router.get("/", response_model=List[schemas.JobDescriptionResponse])
def get_jobs(
    skip: int = 0, limit: int = 100, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Both Admins and Faculty can see job descriptions
    jobs = db.query(models.JobDescription).offset(skip).limit(limit).all()
    return jobs

@router.post("/", response_model=schemas.JobDescriptionResponse)
def create_job(
    job: schemas.JobDescriptionCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Anyone authenticated can upload JD (Admins and Faculty)
    new_job = models.JobDescription(**job.dict(), uploaded_by_user_id=current_user.id)
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@router.delete("/{job_id}")
def delete_job(
    job_id: int, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    job = db.query(models.JobDescription).filter(models.JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
        
    # Only Admin or the uploader can delete
    if current_user.role != "Admin" and job.uploaded_by_user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this job description")
        
    db.delete(job)
    db.commit()
    return {"message": "Job description deleted"}
