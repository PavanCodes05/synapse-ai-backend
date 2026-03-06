from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Float, Text
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String) # "Admin" or "Faculty"
    department = Column(String) # "ALL" for Admin, or specific dept for Faculty

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    register_number = Column(String, unique=True, index=True)
    department = Column(String, index=True)
    
    sslc = Column(Float)
    hslc = Column(Float)
    cgpa = Column(Float)
    
    backlog_count = Column(Integer, default=0)
    history_of_arrears = Column(Boolean, default=False)
    
    resume_url = Column(String, nullable=True)
    portfolio_url = Column(String, nullable=True)
    github_url = Column(String, nullable=True)
    
    is_placed = Column(Boolean, default=False)
    
    offers = relationship("Offer", back_populates="student")

class Offer(Base):
    __tablename__ = "offers"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    company_name = Column(String, index=True)
    role_offered = Column(String)
    
    student = relationship("Student", back_populates="offers")

class JobDescription(Base):
    __tablename__ = "job_descriptions"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description_text = Column(Text)
    uploaded_by_user_id = Column(Integer, ForeignKey("users.id"))
