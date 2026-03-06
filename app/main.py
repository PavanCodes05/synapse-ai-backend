from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from . import models
from .database import engine

from .routers import auth_router, students, jobs, placements, analytics, chatbot

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Placement Management API",
    description="Centralized Placement Management System API",
    version="1.0.0"
)

# CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(students.router)
app.include_router(jobs.router)
app.include_router(placements.router)
app.include_router(analytics.router)
app.include_router(chatbot.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Placement Management API"}

