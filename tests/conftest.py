import pytest
from app.models import CandidateProfile, Education, JobDescription

@pytest.fixture
def good_candidate():
    return CandidateProfile(
        candidate_id="C-001",
        skills=["Python", "FastAPI", "SQL"],
        experience_years=4,
        education=Education(level="Bachelor", field="Computer Science"),
        preferred_locations=["Remote", "Kolkata"],
        notice_period_days=30,
        work_authorization="India"
    )

@pytest.fixture
def good_job():
    return JobDescription(
        job_id="J-001",
        mandatory_skills=["Python", "FastAPI"],
        minimum_experience_years=3,
        location="Remote",
        minimum_education_level="Bachelor",
        required_work_authorization="India"
    )
