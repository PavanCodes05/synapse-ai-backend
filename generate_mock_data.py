import os
import random
from faker import Faker
from sqlalchemy.orm import Session
from app.database import engine, SessionLocal
from app import models

fake = Faker()

DEPARTMENTS = ["AI & DS", "Computer Science", "Information Technology", "Electronics and Communication", "Mechanical Engineering"]
COMPANIES = ["TCS", "Infosys", "Wipro", "Cognizant", "Accenture", "Amazon", "Google", "Microsoft", "Zoho", "Freshworks"]
ROLES = ["Software Engineer", "Data Scientist", "Data Analyst", "System Engineer", "Frontend Developer", "Backend Developer"]

def create_mock_data(num_students=1000, num_users=5):
    # Ensure tables exist
    models.Base.metadata.create_all(bind=engine)
    
    db: Session = SessionLocal()
    
    print(f"Creating {num_users} mock users (Admins & Faculty)...")
    admin = models.User(
        username="admin",
        password_hash="hashed_admin_pass", # In a real app we would hash this properly
        role="Admin",
        department="ALL"
    )
    db.add(admin)
    
    for dept in DEPARTMENTS:
        faculty = models.User(
            username=f"faculty_{dept.replace(' ', '_').lower().replace('&','')}",
            password_hash="hashed_faculty_pass",
            role="Faculty",
            department=dept
        )
        db.add(faculty)
    
    db.commit()
    
    print(f"Creating {num_students} mock students...")
    students = []
    for i in range(num_students):
        # Academic details
        sslc = round(random.uniform(60.0, 99.0), 2)
        hslc = round(random.uniform(60.0, 99.0), 2)
        cgpa = round(random.uniform(6.0, 9.8), 2)
        
        # Arrears logic (lower CGPA generally means higher chance of arrears)
        history_of_arrears = random.random() > 0.7 if cgpa > 7.5 else random.random() > 0.4
        backlog_count = random.randint(1, 4) if random.random() > 0.8 else 0
        
        is_placed = random.random() > 0.4  # 60% placement rate
        
        student = models.Student(
            name=fake.name(),
            register_number=f"REG{20220000 + i}",
            department=random.choice(DEPARTMENTS),
            sslc=sslc,
            hslc=hslc,
            cgpa=cgpa,
            backlog_count=backlog_count,
            history_of_arrears=history_of_arrears,
            resume_url=f"uploads/resume_{fake.uuid4()}.pdf",
            portfolio_url=fake.url() if random.random() > 0.5 else None,
            github_url=f"https://github.com/{fake.user_name()}",
            is_placed=is_placed
        )
        students.append(student)

    db.add_all(students)
    db.commit()

    print("Creating mock offers for placed students...")
    placed_students = db.query(models.Student).filter(models.Student.is_placed == True).all()
    
    offers = []
    for student in placed_students:
        # A student can have 1 to 3 offers
        num_offers = random.choices([1, 2, 3], weights=[0.7, 0.2, 0.1])[0]
        selected_companies = random.sample(COMPANIES, num_offers)
        
        for company in selected_companies:
            offer = models.Offer(
                student_id=student.id,
                company_name=company,
                role_offered=random.choice(ROLES)
            )
            offers.append(offer)
            
    db.add_all(offers)
    db.commit()
    
    print("Mock data generation complete!")
    db.close()

if __name__ == "__main__":
    try:
        # Warning: ensure the DB exists first via setup_db.py
        create_mock_data()
    except Exception as e:
        print(f"Error generating data: {e}")
