from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def payload():
    return {
        "candidate": {
            "candidate_id": "C-API",
            "skills": ["Python", "FastAPI"],
            "experience_years": 3,
            "education": {"level": "Bachelor", "field": "CS"},
            "preferred_locations": ["Remote"],
            "notice_period_days": 15,
            "work_authorization": "India"
        },
        "job": {
            "job_id": "J-API",
            "mandatory_skills": ["Python", "FastAPI"],
            "minimum_experience_years": 3,
            "location": "Remote",
            "minimum_education_level": "Bachelor",
            "required_work_authorization": "India"
        }
    }

def test_health():
    assert client.get("/health").status_code == 200

def test_evaluate_api():
    response = client.post("/api/v1/eligibility/evaluate", json=payload())
    assert response.status_code == 200
    assert response.json()["decision"] == "ELIGIBLE"

def test_invalid_api_payload():
    data = payload()
    data["candidate"]["experience_years"] = -5
    assert client.post("/api/v1/eligibility/evaluate", json=data).status_code == 422

def test_api_rejects_unknown_fields():
    data = payload()
    data["candidate"]["system_override"] = True
    assert client.post("/api/v1/eligibility/evaluate", json=data).status_code == 422
