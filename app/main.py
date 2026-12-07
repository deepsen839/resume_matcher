from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from .models import EligibilityRequest, EligibilityResponse
from .workflow import run_agent
from .resume_parser import parse_resume, MAX_RESUME_BYTES

app = FastAPI(
    title="CareerPilot AI - Intelligent Job Eligibility Agent",
    description="Standalone eligibility evaluation API using synthetic data and deterministic rules.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "careerpilot-ai"}

@app.post("/api/v1/eligibility/evaluate", response_model=EligibilityResponse)
def evaluate_eligibility(payload: EligibilityRequest):
    try:
        return run_agent(payload)
    except Exception as exc:
        # Do not expose internal exception details to API clients.
        raise HTTPException(status_code=500, detail="Eligibility evaluation failed safely.") from exc


@app.post("/api/v1/candidates/parse-resume")
async def parse_candidate_resume(file: UploadFile = File(...)):
    allowed_extensions = {".pdf", ".docx", ".txt"}
    filename = file.filename or "resume"
    extension = "." + filename.rsplit(".", 1)[-1].casefold() if "." in filename else ""
    if extension not in allowed_extensions:
        raise HTTPException(status_code=415, detail="Unsupported file type. Upload PDF, DOCX or TXT.")
    content = await file.read(MAX_RESUME_BYTES + 1)
    if len(content) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume exceeds the 5 MB upload limit.")
    try:
        extracted = parse_resume(filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Could not read this resume. Check that the file is valid and not password-protected.") from exc
    return {
        "filename": filename,
        "candidate": extracted,
        "message": "Resume parsed. Review extracted fields before evaluating eligibility."
    }
