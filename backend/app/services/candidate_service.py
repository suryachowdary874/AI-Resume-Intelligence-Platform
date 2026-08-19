from app.core.supabase_client import supabase

def candidate_already_exists(drive_id: str, email: str) -> bool:
    response = (
        supabase
        .table("candidates")
        .select("id")
        .eq("drive_id", drive_id)
        .ilike("email", email.strip())
        .limit(1)
        .execute()
    )

    return bool(response.data)

def save_candidate(
    *,
    drive_id: str,
    name: str,
    email: str,
    phone: str,
    resume_filename: str,
    resume_skills: list,
    required_skills: list,
    matched_skills: list,
    missing_skills: list,
    skill_match_score: float,
    skill_gap: dict,
    ats_score: float,
    criteria: int,
    decision: str,
    interview_questions: dict,
    application_status: str = "Pending",
):
    candidate_data = {
        "drive_id": drive_id,
        "name": name,
        "email": email,
        "phone": phone,
        "resume_filename": resume_filename,
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skill_match_score": skill_match_score,
        "skill_gap": skill_gap,
        "ats_score": ats_score,
        "criteria": criteria,
        "decision": decision,
        "application_status": application_status,
        "interview_questions": interview_questions,
    }

    response = supabase \
        .table("candidates") \
        .insert(candidate_data) \
        .execute()

    return response.data