
import pdfplumber
import docx
import io

def parse_resume_stream(file_stream, filename: str) -> str:
    """
    Extracts text from PDF or DOCX file stream.
    Args:
        file_stream: BytesIO or file-like object
        filename: Original filename to determine extension
    """
    content = ""
    try:
        if filename.lower().endswith(".pdf"):
            with pdfplumber.open(file_stream) as pdf:
                for page in pdf.pages:
                    extract = page.extract_text()
                    if extract:
                        content += extract + "\n"
        elif filename.lower().endswith(".docx"):
            doc = docx.Document(file_stream)
            for para in doc.paragraphs:
                content += para.text + "\n"
    except Exception as e:
        print(f"Error parsing resume: {e}")
        return f"Error: {e}"
            
    return content.strip()
