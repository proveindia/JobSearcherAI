
import os
import openai
# from anthropic import Anthropic 
# import google.generativeai as genai

# Setup basic client (assuming OpenAI for now as primary, but structure allows others)
# You would load keys from os.environ

class AIClient:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.mock_mode = not bool(self.api_key)

    def match_job(self, resume_text: str, job_desc: str) -> dict:
        prompt = f"""
        Analyze the following resume and job description.
        Resume: {resume_text[:2000]}...
        Job: {job_desc[:2000]}...
        
        Output JSON with:
        - match_score (0-100)
        - summary (why it matches)
        - missing_skills (list)
        """
        if self.mock_mode:
            return {
                "match_score": 85,
                "summary": "Strong match! Experience with Python and Backend aligns well. Missing specific 'Kubernetes' experience mentioned in JD.",
                "missing_skills": ["Kubernetes", "GraphQL"]
            }
        # Call LLM here
        return {"error": "API Key not set"}

    def generate_cover_letter(self, resume_text: str, job_desc: str) -> str:
        if self.mock_mode:
            return "Dear Hiring Manager,\n\nI am excited to apply... (Mock Cover Letter < 150 words)"
        return "Generated Cover Letter"

    def tailor_resume(self, resume_text: str, job_desc: str) -> str:
        if self.mock_mode:
            return "Tailored Resume Content..."
        return "Generated Resume"

    def generate_interview_questions(self, resume_text: str, job_desc: str) -> list:
        if self.mock_mode:
            return [
                {"question": "Explain your experience with FastAPI.", "hint": "Focus on async capabilities."},
                {"question": "How do you handle database migrations?", "hint": "Mention Alembic or similar tools."}
            ]
        return []

ai_client = AIClient()
