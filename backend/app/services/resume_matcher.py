from app.services.resume_parser import extract_text_from_pdf, extract_skills
from app.services.llm_service import extract_skills_with_llm


def extract_required_skills(job_description):
    return extract_skills_with_llm(job_description)

import re


def normalize_skill(skill: str) -> str:
    """
    Normalize skill formatting without maintaining a giant skill dictionary.

    Examples:
        "TensorFlow" -> "tensorflow"
        "Tensor Flow" -> "tensorflow"
        "GitHub" -> "github"
        "Git Hub" -> "github"
        "Data-Analysis" -> "data analysis"
        "Data Analysis" -> "data analysis"
    """

    if not isinstance(skill, str):
        return ""

    skill = skill.strip().lower()

    # Normalize unicode dashes.
    skill = skill.replace("–", "-").replace("—", "-")

    # Remove harmless punctuation around a skill.
    skill = skill.strip(".,;:|")

    # Normalize underscores and hyphens to spaces.
    skill = re.sub(r"[_-]+", " ", skill)

    # Remove spaces inside common compound technology names.
    # This is generic enough to handle formatting variants without
    # maintaining a list of every skill in existence.
    skill = re.sub(r"\btensor\s+flow\b", "tensorflow", skill)
    skill = re.sub(r"\bgit\s+hub\b", "github", skill)
    skill = re.sub(r"\bgit\s+lab\b", "gitlab", skill)
    skill = re.sub(r"\bpower\s+bi\b", "powerbi", skill)
    skill = re.sub(r"\bscikit\s+learn\b", "scikitlearn", skill)

    # Remove repeated whitespace.
    skill = re.sub(r"\s+", " ", skill).strip()

    return skill


def calculate_skill_match(
    resume_skills: list[str],
    required_skills: list[str],
) -> dict:

    # Normalize BOTH sides using the exact same function.
    normalized_resume = {}
    normalized_required = {}

    for skill in resume_skills:
        normalized = normalize_skill(skill)
        if normalized:
            normalized_resume[normalized] = skill

    for skill in required_skills:
        normalized = normalize_skill(skill)
        if normalized:
            normalized_required[normalized] = skill

    resume_set = set(normalized_resume.keys())
    required_set = set(normalized_required.keys())

    matched_normalized = resume_set.intersection(required_set)
    missing_normalized = required_set - resume_set

    # Show the job's original skill spelling in the result.
    matched_skills = [
        normalized_required[key]
        for key in matched_normalized
    ]

    missing_skills = [
        normalized_required[key]
        for key in missing_normalized
    ]

    if required_set:
        score = (len(matched_normalized) / len(required_set)) * 100
    else:
        score = 0.0

    return {
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "score": round(score, 2),
    }

def calculate_ats_score(skill_match, education, experience, projects):
    score = 0

    # 70% of ATS score comes from skill matching
    score += skill_match["score"] * 0.70

    # 10% Education
    if education:
        score += 10

    # 10% Experience
    if experience:
        score += 10

    # 10% Projects
    if projects:
        score += 10

    return round(score, 2)

def generate_skill_gap(missing_skills):
    if not missing_skills:
        return {
            "missing_skills": "No Missing Skills",
        }

    return {
        "missing_skills": missing_skills,
        "recommendation": (
            "Consider improving these skills: "
            + ", ".join(missing_skills)
        )
    }

if __name__ == "__main__":
    file_path = r"D:\AI-Resume-Intelligence-Platform\backend\uploads\37be83e7-fe9d-4815-97bd-75328337c2cf.pdf"
    text = extract_text_from_pdf(file_path)
    resume_skills = extract_skills(text)
    print("Resume skills:", resume_skills)

    job_description = """
    We are looking for a Machine Learning Engineer.

    Required skills:
    Python
    Machine Learning
    TensorFlow
    SQL
    Pandas
    """

    required_skills = extract_required_skills(job_description)
    print("Required skills:", required_skills)

    result = calculate_skill_match(
        resume_skills,
        required_skills
    )
    print("Result:", result)
