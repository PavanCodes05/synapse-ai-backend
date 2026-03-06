from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import schemas, models, database, auth

router = APIRouter(
    prefix="/placements",
    tags=["Placements and Offers"]
)

@router.post("/offers/{student_id}", response_model=schemas.OfferResponse)
def add_offer(
    student_id: int,
    offer: schemas.OfferBase,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    # Faculty can only add offers for their dept
    if current_user.role == "Faculty" and student.department != current_user.department:
        raise HTTPException(status_code=403, detail="Not authorized to add offers for this student")
        
    new_offer = models.Offer(**offer.dict(), student_id=student_id)
    db.add(new_offer)
    
    # Update student placed status if needed
    if not student.is_placed:
        student.is_placed = True
        
    db.commit()
    db.refresh(new_offer)
    return new_offer

@router.put("/status/{student_id}")
def update_placement_status(
    student_id: int,
    is_placed: bool,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    if current_user.role == "Faculty" and student.department != current_user.department:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    student.is_placed = is_placed
    db.commit()
    return {"message": "Placement status updated successfully", "is_placed": is_placed}
