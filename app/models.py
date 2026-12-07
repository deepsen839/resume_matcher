from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator

class Decision(str, Enum):
    ELIGIBLE = "ELIGIBLE"
    NOT_ELIGIBLE = "NOT_ELIGIBLE"
    NEEDS_REVIEW = "NEEDS_REVIEW"

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class Education(StrictModel):
    level: str = Field(..., min_length=1, max_length=80)
    field: Optional[str] = Field(default=None, max_length=100)

class CandidateProfile(StrictModel):
    candidate_id: str = Field(..., min_length=1, max_length=80)
    skills: List[str] = Field(default_factory=list, max_length=100)
    experience_years: Optional[float] = Field(default=None, ge=0, le=60)
    education: Optional[Education] = None
    preferred_locations: List[str] = Field(default_factory=list, max_length=50)
    notice_period_days: Optional[int] = Field(default=None, ge=0, le=365)
    work_authorization: Optional[str] = Field(default=None, max_length=100)

    @field_validator("skills", "preferred_locations")
    @classmethod
    def clean_list(cls, values):
        cleaned = []
        for value in values:
            if not isinstance(value, str) or not value.strip():
                raise ValueError("List entries must be non-empty strings")
            cleaned.append(value.strip())
        return cleaned

class JobDescription(StrictModel):
    job_id: str = Field(..., min_length=1, max_length=80)
    mandatory_skills: List[str] = Field(default_factory=list, max_length=100)
    minimum_experience_years: Optional[float] = Field(default=None, ge=0, le=60)
    location: Optional[str] = Field(default=None, max_length=100)
    minimum_education_level: Optional[str] = Field(default=None, max_length=80)
    required_work_authorization: Optional[str] = Field(default=None, max_length=100)
    employment_restrictions: List[str] = Field(default_factory=list, max_length=50)

    @field_validator("mandatory_skills", "employment_restrictions")
    @classmethod
    def clean_list(cls, values):
        cleaned = []
        for value in values:
            if not isinstance(value, str) or not value.strip():
                raise ValueError("List entries must be non-empty strings")
            cleaned.append(value.strip())
        return cleaned

class EligibilityRequest(StrictModel):
    candidate: CandidateProfile
    job: JobDescription

class EligibilityResponse(StrictModel):
    candidate_id: str
    job_id: str
    decision: Decision
    confidence_score: float = Field(..., ge=0, le=1)
    skill_match_score: float = Field(..., ge=0, le=1)
    supporting_reasons: List[str]
    missing_qualifications: List[str]
    unresolved_information: List[str]
    warnings: List[str]
    verification_passed: bool
    confidence_method: str
