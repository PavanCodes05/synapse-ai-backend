import os
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from .. import models, database, auth

router = APIRouter(
    prefix="/chatbot",
    tags=["AI Chatbot"]
)

class ChatRequest(BaseModel):
    job_description: str

class ChatResponse(BaseModel):
    sql_query: str
    explanation: str
    students: list

def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    # if api key is mock or not set, we'll return None to handle it gracefully down the line
    if not api_key or api_key == "your_groq_api_key_here":
        return None
    return ChatGroq(temperature=0, api_key=api_key, model_name="llama3-8b-8192")

@router.post("/shortlist", response_model=ChatResponse)
def generate_shortlist(
    req: ChatRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    llm = get_llm()
    
    # Dept filter enforcement
    dept_filter = ""
    if current_user.role == "Faculty":
        dept_filter = f"AND department = '{current_user.department}'"
        
    schema_info = f"""
    Table: students
    Columns:
    - id (integer)
    - name (string)
    - register_number (string)
    - department (string) -> Valid values: 'AI & DS', 'Computer Science', 'Information Technology', 'Electronics and Communication', 'Mechanical Engineering'
    - sslc (float) -> 10th percentage
    - hslc (float) -> 12th percentage
    - cgpa (float) -> College CGPA out of 10
    - backlog_count (integer)
    - history_of_arrears (boolean)
    - is_placed (boolean)
    
    You must return EXACTLY AND ONLY a valid PostgreSQL SELECT query. No markdown formatting, no explanations. Just the SQL string.
    The query should SELECT * FROM students based on the user's natural language request.
    Always append this to your WHERE clause: {dept_filter}
    """
    
    prompt = PromptTemplate.from_template(
        "Context: You are an AI generating SQL for a placement database.\n"
        "Database Schema:\n{schema}\n\n"
        "User Request (Job Description / Criteria): {query}\n\n"
        "SQL Query:"
    )

    if not llm:
        # Fallback Mock logic if no API key is set yet
        mock_sql = f"SELECT * FROM students WHERE cgpa >= 8.0 {dept_filter} LIMIT 10;"
        mock_explanation = "Mock Mode: API key not detected. Returning a default query for CGPA >= 8.0."
        
        try:
            result = db.execute(text(mock_sql)).fetchall()
            students = [dict(row._mapping) for row in result]
            return {"sql_query": mock_sql, "explanation": mock_explanation, "students": students}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
            
    # Real LLM Logic
    chain = prompt | llm
    try:
        response = chain.invoke({"schema": schema_info, "query": req.job_description})
        generated_sql = response.content.strip().replace("```sql", "").replace("```", "")
        
        # Execute the generated SQL (Read-only check should ideally be here)
        if "update" in generated_sql.lower() or "delete" in generated_sql.lower() or "drop" in generated_sql.lower():
            raise HTTPException(status_code=400, detail="Only SELECT queries are allowed.")
            
        result = db.execute(text(generated_sql)).fetchall()
        students = [dict(row._mapping) for row in result]
        
        return {
            "sql_query": generated_sql,
            "explanation": f"Generated SQL query based on criteria. Found {len(students)} matching candidates.",
            "students": students
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM/DB Error: {str(e)}")
