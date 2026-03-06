from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import models, database, auth

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics Dashboard"]
)

@router.get("/summary")
def get_dashboard_summary(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    query = db.query(models.Student)
    if current_user.role == "Faculty":
        query = query.filter(models.Student.department == current_user.department)
        
    total_students = query.count()
    placed_students = query.filter(models.Student.is_placed == True).count()
    unplaced_students = total_students - placed_students
    
    placement_percentage = (placed_students / total_students * 100) if total_students > 0 else 0
    
    return {
        "total_students": total_students,
        "placed_students": placed_students,
        "unplaced_students": unplaced_students,
        "placement_percentage": round(placement_percentage, 2)
    }

@router.get("/department-stats")
def get_department_stats(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.require_admin) # Only admin needs college-wide dept stats
):
    stats = db.query(
        models.Student.department,
        func.count(models.Student.id).label('total'),
        func.sum(func.cast(models.Student.is_placed, func.integer())).label('placed') # Safe cross-db way to sum booleans
    ).group_by(models.Student.department).all()
    
    result = []
    for dept, total, placed in stats:
        placed_val = placed or 0
        unplaced = total - placed_val
        result.append({
            "department": dept,
            "total": total,
            "placed": placed_val,
            "unplaced": unplaced,
            "placement_percentage": round((placed_val / total * 100) if total > 0 else 0, 2)
        })
        
    return result

@router.get("/top-companies")
def get_top_companies(
    limit: int = 5,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    query = db.query(
        models.Offer.company_name,
        func.count(models.Offer.id).label('offer_count')
    )
    
    if current_user.role == "Faculty":
        query = query.join(models.Student).filter(models.Student.department == current_user.department)
        
    top_companies = query.group_by(models.Offer.company_name).order_by(func.count(models.Offer.id).desc()).limit(limit).all()
    
    return [{"company": comp, "offers": count} for comp, count in top_companies]
