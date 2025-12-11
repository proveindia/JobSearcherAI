
import streamlit as st
import sys
import os
import io

# Add backend to path
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_path = os.path.join(current_dir, "..", "backend")
sys.path.append(backend_path)

try:
    from app.services.resume_parser import parse_resume_stream
    from app.services.job_searcher import search_jobs
    from app.services.ai_client import ai_client
except ImportError as e:
    st.error(f"Error importing backend modules: {e}")
    st.info(f"Current Path: {sys.path}")
    st.stop()

st.set_page_config(page_title="AI Job Searcher", layout="wide")

st.title("AI-Powered Job Searcher 🚀")
st.markdown("Upload your resume, find jobs, and generate tailored applications automatically.")

# Sidebar - Resume Upload
with st.sidebar:
    st.header("1. Upload Resume")
    uploaded_file = st.file_uploader("Choose a PDF or DOCX file", type=["pdf", "docx"])
    
    if uploaded_file is not None:
        try:
            # Streamlit UploadedFile is file-like
            resume_text = parse_resume_stream(uploaded_file, uploaded_file.name)
            st.session_state["resume_text"] = resume_text
            st.success("Resume Parsed Successfully!")
            with st.expander("View Parsed Content"):
                st.text(resume_text[:500] + "...")
        except Exception as e:
            st.error(f"Parsing failed: {e}")
    
    st.header("Settings")
    openai_key = st.text_input("OpenAI API Key", type="password")
    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key
        # Re-init client to pick up key
        ai_client.api_key = openai_key
        ai_client.mock_mode = False

# Main Tabs
tab_search, tab_analyze, tab_generate, tab_interview = st.tabs(["🔍 Job Search", "📊 Match Analysis", "✍️ Application Docs", "🎤 Interview Prep"])

selected_job = None

with tab_search:
    st.header("Search for Jobs")
    col1, col2 = st.columns([3, 1])
    with col1:
        query = st.text_input("Job Title / Keywords", "Machine Learning Engineer")
    with col2:
        limit = st.number_input("Limit", 1, 10, 5)
    
    if st.button("Search Jobs", key="search_btn"):
        with st.spinner("Searching..."):
            results = search_jobs(query, limit)
            st.session_state["job_results"] = results
            
    if "job_results" in st.session_state:
        st.subheader("Results")
        for i, job in enumerate(st.session_state["job_results"]):
            with st.container(border=True):
                col_a, col_b = st.columns([4, 1])
                with col_a:
                    st.markdown(f"**[{job['title']}]({job['link']})**")
                with col_b:
                    if st.button("Select", key=f"sel_{i}"):
                        st.session_state["selected_job"] = job
                        st.session_state["selected_job_desc"] = f"Job Title: {job['title']}\nLink: {job['link']}\n(Description would be scraped in full version)"
                        st.success(f"Selected: {job['title']}")

with tab_analyze:
    if "resume_text" in st.session_state and "selected_job" in st.session_state:
        st.header(f"Analysis for: {st.session_state['selected_job']['title']}")
        if st.button("Analyze Match"):
            with st.spinner("Analyzing..."):
                analysis = ai_client.match_job(st.session_state["resume_text"], st.session_state["selected_job_desc"])
                st.session_state["analysis"] = analysis
        
        if "analysis" in st.session_state:
            res = st.session_state["analysis"]
            score = res.get("match_score", 0)
            st.metric("Match Score", f"{score}/100")
            st.write(res.get("summary", ""))
            if res.get("missing_skills"):
                st.warning(f"Missing Skills: {', '.join(res['missing_skills'])}")
    else:
        st.info("Please Upload Resume and Select a Job first.")

with tab_generate:
    if "resume_text" in st.session_state and "selected_job" in st.session_state:
        st.header("Generate Documents")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Generate Cover Letter"):
                 cl = ai_client.generate_cover_letter(st.session_state["resume_text"], st.session_state["selected_job_desc"])
                 st.text_area("Cover Letter", cl, height=300)
        with col2:
            if st.button("Tailor Resume"):
                 tr = ai_client.tailor_resume(st.session_state["resume_text"], st.session_state["selected_job_desc"])
                 st.text_area("Tailored Resume Bullets", tr, height=300)
    else:
         st.info("Select a job first.")

with tab_interview:
     if "resume_text" in st.session_state and "selected_job" in st.session_state:
        st.header("Practice Interview Questions")
        if st.button("Generate Questions"):
            qs = ai_client.generate_interview_questions(st.session_state["resume_text"], st.session_state["selected_job_desc"])
            for q in qs:
                with st.expander(f"Q: {q['question']}"):
                    st.info(f"Hint: {q['hint']}")
     else:
         st.info("Select a job first.")
