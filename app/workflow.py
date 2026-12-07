from .models import EligibilityRequest
from .engine import evaluate

def run_agent(request: EligibilityRequest):
    """Five-stage deterministic agent workflow."""
    # 1. Input validation is performed by Pydantic before this function is called.
    # 2. Requirement extraction uses the structured JobDescription model.
    extracted = {
        "mandatory_skills": request.job.mandatory_skills,
        "minimum_experience_years": request.job.minimum_experience_years,
        "location": request.job.location,
        "minimum_education_level": request.job.minimum_education_level,
        "required_work_authorization": request.job.required_work_authorization,
    }
    # 3. Eligibility evaluation.
    result = evaluate(request.candidate, request.job)
    # 4. Independent verification: contradictory requirements cannot pass verification.
    result.verification_passed = result.verification_passed and not bool(result.unresolved_information and
        any("conflict" in item.casefold() or "contradict" in item.casefold()
            for item in result.unresolved_information))
    # 5. Structured response.
    return result
