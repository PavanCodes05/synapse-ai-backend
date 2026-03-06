from pydantic import BaseModel
from typing import Optional, List

class UserCreate(BaseModel):
    username: str
    password: str
    role: str
    department: str

class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    department: str
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None
    department: Optional[str] = None

class OfferBase(BaseModel):
    company_name: str
    role_offered: str

class OfferResponse(OfferBase):
    id: int
    student_id: int
    
    class Config:
        from_attributes = True

class StudentBase(BaseModel):
    name: str
    register_number: str
    department: str
    sslc: float
    hslc: float
    cgpa: float
    backlog_count: int
    history_of_arrears: bool
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None

class StudentResponse(StudentBase):
    id: int
    resume_url: Optional[str] = None
    is_placed: bool
    offers: List[OfferResponse] = []
    
    class Config:
        from_attributes = True

class JobDescriptionCreate(BaseModel):
    title: str
    description_text: str

class JobDescriptionResponse(JobDescriptionCreate):
    id: int
    uploaded_by_user_id: int
    
    class Config:
        from_attributes = True
