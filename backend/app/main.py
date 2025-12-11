
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List

from app.services.resume_parser import parse_resume
from app.services.job_searcher import search_jobs
from app.services.ai_client import ai_client

app = FastAPI(title="AI Job Searcher")

# CORS Setup
origins = [
    "http://localhost:5173",  # React Dev Server
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class JobSearchRequest(BaseModel):
    query: str
    limit: int = 5

class AnalysisRequest(BaseModel):
    resume_text: str
    job_description: str

# Endpoints

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Job Searcher API is running"}

@app.post("/api/upload_resume")
async def upload_resume_endpoint(file: UploadFile = File(...)):
    """Uploads and parses a resume file."""
    content = await parse_resume(file)
    if not content:
        raise HTTPException(status_code=400, detail="Could not extract text from resume.")
    return {"filename": file.filename, "content": content}

@app.post("/api/search_jobs")
def search_jobs_endpoint(request: JobSearchRequest):
    """Searches for jobs."""
    results = search_jobs(request.query, request.limit)
    return {"results": results}

@app.post("/api/analyze_match")
def analyze_match_endpoint(request: AnalysisRequest):
    """Analyzes fit between resume and job."""
    result = ai_client.match_job(request.resume_text, request.job_description)
    return result

@app.post("/api/generate/cover_letter")
def generate_cover_letter_endpoint(request: AnalysisRequest):
    """Generates a cover letter."""
    result = ai_client.generate_cover_letter(request.resume_text, request.job_description)
    return {"cover_letter": result}

@app.post("/api/generate/resume")
def generate_resume_endpoint(request: AnalysisRequest):
    """Generates a tailored resume."""
    result = ai_client.tailor_resume(request.resume_text, request.job_description)
    return {"tailored_resume": result}

@app.post("/api/generate/interview")
def generate_interview_endpoint(request: AnalysisRequest):
    """Generates interview questions."""
    result = ai_client.generate_interview_questions(request.resume_text, request.job_description)
    return {"questions": result}
