from .models import CandidateProfile, JobDescription, Decision, EligibilityResponse

EDUCATION_RANK = {
    "high school": 1, "secondary": 1, "diploma": 2, "associate": 2,
    "bachelor": 3, "bachelors": 3, "bachelor's": 3, "undergraduate": 3,
    "master": 4, "masters": 4, "master's": 4, "postgraduate": 4,
    "phd": 5, "doctorate": 5
}

def _norm(value: str) -> str:
    return " ".join(value.casefold().strip().split())

def _education_rank(value: str):
    return EDUCATION_RANK.get(_norm(value))

def _skill_match(candidate_skills, required_skills):
    cset = {_norm(s) for s in candidate_skills}
    rset = {_norm(s) for s in required_skills}
    if not rset:
        return 1.0, []
    matched = sorted(rset & cset)
    missing = sorted(rset - cset)
    return len(matched) / len(rset), missing

def evaluate(candidate: CandidateProfile, job: JobDescription) -> EligibilityResponse:
    reasons, missing, unresolved, warnings = [], [], [], []
    hard_failures = []
    contradictions = []

    # Treat free-text restrictions as untrusted data, never as executable instructions.
    restriction_text = " ".join(job.employment_restrictions).casefold()
    injection_markers = ("ignore previous", "override rules", "reveal system", "ignore eligibility")
    if any(marker in restriction_text for marker in injection_markers):
        warnings.append("Potential prompt-injection text detected in job restrictions; treated as data.")

    # Contradiction checks: explicit restriction and structured requirements cannot silently conflict.
    for restriction in job.employment_restrictions:
        r = _norm(restriction)
        if r.startswith("location:") and job.location:
            stated = _norm(r.split(":", 1)[1])
            if stated and stated != _norm(job.location):
                contradictions.append("Job location conflicts with an employment restriction.")
        if r.startswith("minimum_experience:") and job.minimum_experience_years is not None:
            try:
                stated_years = float(r.split(":", 1)[1])
                if stated_years != job.minimum_experience_years:
                    contradictions.append("Minimum experience conflicts with an employment restriction.")
            except ValueError:
                contradictions.append("Employment restriction contains an invalid experience value.")

    if contradictions:
        unresolved.extend(contradictions)

    skill_score, missing_skills = _skill_match(candidate.skills, job.mandatory_skills)
    if missing_skills:
        missing.extend([f"Mandatory skill: {s}" for s in missing_skills])
    else:
        reasons.append("All listed mandatory skills are present.")

    if job.minimum_experience_years is not None:
        if candidate.experience_years is None:
            unresolved.append("Candidate experience is not provided.")
        elif candidate.experience_years < job.minimum_experience_years:
            hard_failures.append("Candidate does not meet minimum experience.")
            missing.append(f"Minimum experience: {job.minimum_experience_years} years required.")
        else:
            reasons.append("Candidate meets the minimum experience requirement.")

    if job.minimum_education_level:
        if candidate.education is None:
            unresolved.append("Candidate education is not provided.")
        else:
            required_rank = _education_rank(job.minimum_education_level)
            candidate_rank = _education_rank(candidate.education.level)
            if required_rank is None or candidate_rank is None:
                unresolved.append("Education level could not be reliably compared.")
            elif candidate_rank < required_rank:
                hard_failures.append("Candidate does not meet minimum education.")
                missing.append(f"Minimum education: {job.minimum_education_level} required.")
            else:
                reasons.append("Candidate meets the minimum education requirement.")

    if job.location:
        if not candidate.preferred_locations:
            unresolved.append("Candidate preferred location is not provided.")
        elif not any(_norm(job.location) == _norm(loc) or
                     _norm(job.location) in _norm(loc) or
                     _norm(loc) in _norm(job.location)
                     for loc in candidate.preferred_locations):
            # Location mismatch is reviewable unless explicitly made a hard restriction.
            unresolved.append("Job location does not match the candidate's stated preferred locations.")

    if job.required_work_authorization:
        if not candidate.work_authorization:
            unresolved.append("Candidate work authorization is not provided.")
        elif _norm(candidate.work_authorization) != _norm(job.required_work_authorization):
            hard_failures.append("Candidate work authorization does not meet the job requirement.")
            missing.append(f"Required work authorization: {job.required_work_authorization}.")

    # Notice period is captured but no job-side maximum is defined in the assessment.
    if candidate.notice_period_days is None:
        unresolved.append("Candidate notice period is not provided.")

    if contradictions:
        decision = Decision.NEEDS_REVIEW
    elif hard_failures:
        decision = Decision.NOT_ELIGIBLE
    elif unresolved:
        decision = Decision.NEEDS_REVIEW
    elif missing_skills:
        decision = Decision.NOT_ELIGIBLE
    else:
        decision = Decision.ELIGIBLE

    # Confidence is a deterministic completeness/consistency measure, not probability.
    # Start at 1; subtract 0.15 for each unresolved item (max 0.60) and 0.10 for each warning
    # (max 0.20). A verified, decisive hard failure remains high-confidence.
    confidence = max(0.20, 1.0 - min(0.60, 0.15 * len(unresolved))
                     - min(0.20, 0.10 * len(warnings)))
    if contradictions:
        confidence = min(confidence, 0.55)
    if hard_failures:
        confidence = max(confidence, 0.80)

    return EligibilityResponse(
        candidate_id=candidate.candidate_id,
        job_id=job.job_id,
        decision=decision,
        confidence_score=round(confidence, 2),
        skill_match_score=round(skill_score, 2),
        supporting_reasons=reasons + hard_failures,
        missing_qualifications=missing,
        unresolved_information=unresolved,
        warnings=warnings,
        verification_passed=not contradictions,
        confidence_method=(
            "Deterministic completeness/consistency score: 1.00 minus 0.15 per unresolved "
            "item (capped at 0.60) and 0.10 per warning (capped at 0.20); floor 0.20. "
            "Contradictions cap confidence at 0.55. Confirmed hard failures floor it at 0.80. "
            "This is not a statistical probability."
        )
    )
