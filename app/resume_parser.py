import io
import re
from pathlib import Path

MAX_RESUME_BYTES = 5 * 1024 * 1024

KNOWN_SKILLS = [
    "Python", "FastAPI", "Django", "Flask", "JavaScript", "TypeScript",
    "React", "Node.js", "SQL", "PostgreSQL", "MySQL", "MongoDB",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Git",
    "Machine Learning", "Deep Learning", "NLP", "LLM", "RAG",
    "LangChain", "LangGraph", "PyTorch", "TensorFlow", "scikit-learn",
    "Pandas", "NumPy", "Spark", "Kafka", "Redis", "Linux"
]

def extract_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.casefold()
    if suffix == ".txt":
        return content.decode("utf-8", errors="replace")
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        from docx import Document
        document = Document(io.BytesIO(content))
        paragraphs = [p.text for p in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                paragraphs.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(paragraphs)
    raise ValueError("Unsupported file type. Upload a PDF, DOCX or TXT resume.")

def parse_resume(filename: str, content: bytes) -> dict:
    if not content:
        raise ValueError("The uploaded resume is empty.")
    if len(content) > MAX_RESUME_BYTES:
        raise ValueError("Resume exceeds the 5 MB upload limit.")
    text = extract_text(filename, content)
    if not text.strip():
        raise ValueError("No readable text was found. If this is a scanned PDF, use a text-based PDF or enter details manually.")
    normalized = re.sub(r"\s+", " ", text).strip()
    lower = normalized.casefold()

    skills = []
    for skill in KNOWN_SKILLS:
        if re.search(r"(?<![a-z0-9+#.])" + re.escape(skill.casefold()) + r"(?![a-z0-9+#.])", lower):
            skills.append(skill)

    experience = None
    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:professional\s+)?experience",
        r"experience\s*[:\-]\s*(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)"
    ]
    for pattern in patterns:
        match = re.search(pattern, lower)
        if match:
            experience = float(match.group(1))
            break

    education = None
    education_patterns = [
        (r"\b(ph\.?d|doctorate)\b", "PhD"),
        (r"\b(master'?s?|m\.?tech|m\.?sc|mba)\b", "Master"),
        (r"\b(bachelor'?s?|b\.?tech|b\.?e\.|b\.?sc|bca|b\.?com)\b", "Bachelor"),
        (r"\b(diploma)\b", "Diploma"),
        (r"\b(high school|secondary school)\b", "High School")
    ]
    for pattern, level in education_patterns:
        if re.search(pattern, lower):
            education = {"level": level, "field": None}
            break

    return {
        "skills": skills,
        "experience_years": experience,
        "education": education,
        "preferred_locations": [],
        "notice_period_days": None,
        "work_authorization": None,
        "extraction_notes": [
            "Resume extraction is heuristic. Review and correct every populated field.",
            "Work authorization, notice period and preferred locations were not inferred; enter them manually.",
            "Only text-based PDF, DOCX and TXT files are supported. Scanned PDFs may not be readable."
        ],
        "extracted_text_characters": len(normalized)
    }
