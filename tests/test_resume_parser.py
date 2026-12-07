import pytest
from app.resume_parser import parse_resume, MAX_RESUME_BYTES

def test_parse_text_resume_extracts_skills_experience_and_education():
    result = parse_resume("sample.txt", b"Python FastAPI SQL. 3 years of experience. Bachelor of Computer Science.")
    assert "Python" in result["skills"]
    assert "FastAPI" in result["skills"]
    assert result["experience_years"] == 3
    assert result["education"]["level"] == "Bachelor"

def test_parser_does_not_guess_authorization_or_notice_period():
    result = parse_resume("sample.txt", b"Python developer with 2 years of experience")
    assert result["work_authorization"] is None
    assert result["notice_period_days"] is None

def test_empty_resume_rejected():
    with pytest.raises(ValueError):
        parse_resume("sample.txt", b"")

def test_unsupported_extension_rejected():
    with pytest.raises(ValueError):
        parse_resume("sample.exe", b"content")

def test_oversized_resume_rejected():
    with pytest.raises(ValueError):
        parse_resume("sample.txt", b"x" * (MAX_RESUME_BYTES + 1))

def test_unstructured_resume_does_not_invent_experience():
    result = parse_resume("sample.txt", b"Some unrelated words without structured career facts.")
    assert result["experience_years"] is None
    assert result["education"] is None
