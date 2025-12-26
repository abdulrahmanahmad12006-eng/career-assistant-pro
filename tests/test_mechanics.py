import pytest
from src.match_engine import calculate_match
from src.parse_job import extract_skills_from_text

# Test Data
MOCK_JD_SKILLS = {
    "Python": "Programming Languages",
    "Docker": "Cloud & DevOps",
    "SQL": "Programming Languages"
}

MOCK_CV_SKILLS_PERFECT = {
    "Python": "Programming Languages",
    "Docker": "Cloud & DevOps",
    "SQL": "Programming Languages"
}

MOCK_CV_SKILLS_PARTIAL = {
    "Python": "Programming Languages"
}

MOCK_CV_SKILLS_NONE = {}

def test_calculate_match_perfect():
    score, missing, present = calculate_match(MOCK_JD_SKILLS, MOCK_CV_SKILLS_PERFECT)
    assert score == 100.0
    assert len(missing) == 0
    assert len(present) == 3

def test_calculate_match_partial():
    score, missing, present = calculate_match(MOCK_JD_SKILLS, MOCK_CV_SKILLS_PARTIAL)
    # 1 out of 3 matches = 33.3%
    assert score == 33.3
    assert "Docker" in missing
    assert "SQL" in missing
    assert "Python" in present

def test_calculate_match_zero():
    score, missing, present = calculate_match(MOCK_JD_SKILLS, MOCK_CV_SKILLS_NONE)
    assert score == 0.0
    assert len(missing) == 3

def test_skill_extraction():
    text = "We are looking for a Python developer with experience in Docker."
    skills = extract_skills_from_text(text)
    
    assert "Python" in skills
    assert "Docker" in skills
    assert skills["Python"] == "Programming Languages"
