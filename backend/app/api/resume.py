from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    UploadFile,
    Query,
)

from app.core.config import settings

from app.services.resume_parser import (
    extract_text_from_pdf,
    extract_email,
    extract_phone,
    extract_education,
    extract_experience,
    extract_skills_section,
)

from app.services.llm_service import (
    extract_skills_with_llm,
    extract_name_with_llm,
    generate_interview_questions,
    extract_projects_with_llm,
)

from app.services.resume_matcher import (
    calculate_skill_match,
    calculate_ats_score,
    generate_skill_gap,
)

from app.services.email_services import send_email

from app.services.email_templates import (
    selected_email,
    rejection_email,
)

from app.services.candidate_service import (
    candidate_already_exists,
    save_candidate,
)

from app.services.company_service import (
    get_recruitment_drive,
)


router = APIRouter(
    prefix="/api/resume",
    tags=["Resume"],
)


@router.get("/health")
def resume_health():
    return {
        "message": "Resume API is working 🚀"
    }


# =========================================================
# Basic upload endpoint
# Kept for developer/testing use.
# =========================================================

@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
):
    allowed_extensions = {
        ".pdf",
        ".docx",
    }

    file_extension = Path(
        file.filename
    ).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are allowed.",
        )

    contents = await file.read()

    if len(contents) > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size exceeds the maximum allowed size.",
        )

    unique_filename = (
        f"{uuid4()}{file_extension}"
    )

    upload_path = Path(
        settings.UPLOAD_DIR
    )

    upload_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_path = (
        upload_path /
        unique_filename
    )

    with open(
        file_path,
        "wb",
    ) as buffer:
        buffer.write(contents)

    return {
        "message": "Resume uploaded successfully",
        "original_filename": file.filename,
        "saved_filename": unique_filename,
        "file_size": len(contents),
    }


# =========================================================
# REAL CANDIDATE APPLICATION ENDPOINT
#
# Candidate sends ONLY:
#   - drive_id
#   - resume file
#
# Backend gets:
#   - job_description
#   - criteria
#   - company_id
# directly from Supabase.
# =========================================================

@router.post(
    "/apply/{drive_id}"
)
async def apply_with_resume(
    drive_id: str,
    file: UploadFile = File(...),
):
    # -----------------------------------------------------
    # Validate drive
    # -----------------------------------------------------

    try:
        drive = get_recruitment_drive(
            drive_id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    job_description = drive[
        "job_description"
    ]

    criteria = int(
        drive["criteria"]
    )

    # -----------------------------------------------------
    # Validate file
    # -----------------------------------------------------

    allowed_extensions = {
        ".pdf",
        ".docx",
    }

    file_extension = Path(
        file.filename
    ).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are allowed.",
        )

    contents = await file.read()

    if len(contents) > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size exceeds the maximum allowed size.",
        )

    # -----------------------------------------------------
    # Save uploaded file
    # -----------------------------------------------------

    unique_filename = (
        f"{uuid4()}{file_extension}"
    )

    upload_path = Path(
        settings.UPLOAD_DIR
    )

    upload_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_path = (
        upload_path /
        unique_filename
    )

    with open(
        file_path,
        "wb",
    ) as buffer:
        buffer.write(contents)

    # -----------------------------------------------------
    # Extract resume text
    # -----------------------------------------------------

    try:
        text = extract_text_from_pdf(
            str(file_path)
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Resume file not found.",
        )

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not read resume: {exc}",
        ) from exc

    # -----------------------------------------------------
    # Candidate information
    # -----------------------------------------------------

    name = extract_name_with_llm(
        text
    )

    email = extract_email(
        text
    )

    if not email:
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not extract candidate email "
                "from resume."
            ),
        )

    if candidate_already_exists(
        drive_id,
        email,
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "This email has already been submitted "
                "for this recruitment drive."
            ),
        )

    phone = extract_phone(
        text
    )

    # -----------------------------------------------------
    # Resume skills
    # -----------------------------------------------------

    skills_section = extract_skills_section(text)

    print("SKILLS SECTION EXTRACTED:")
    print(skills_section)

    # Use the complete resume so PDF column ordering
    # cannot accidentally remove Tools or other technical skills.
    skills = extract_skills_with_llm(text)

    print("FINAL RESUME SKILLS:")
    print(skills)
    
    print(
        "SKILLS SECTION EXTRACTED:",
        skills_section,
    )

    print(
        "FINAL RESUME SKILLS:",
        skills,
    )

    education = extract_education(
        text
    )

    experience = extract_experience(
        text
    )

    projects = extract_projects_with_llm(
        text
    )

    # -----------------------------------------------------
    # Required skills from THIS drive
    # -----------------------------------------------------

    required_skills = extract_skills_with_llm(
        job_description
    )

    print(
        "REQUIRED SKILLS:",
        required_skills,
    )

    # -----------------------------------------------------
    # Skill matching
    # -----------------------------------------------------

    skill_match = calculate_skill_match(
        skills,
        required_skills,
    )

    print(
        "SKILL MATCH RESULT:",
        skill_match,
    )

    # -----------------------------------------------------
    # ATS score
    # -----------------------------------------------------

    ats_score = calculate_ats_score(
        skill_match,
        education,
        experience,
        projects,
    )

    print(
        "ATS SCORE:",
        ats_score,
    )

    print(
        "CRITERIA:",
        criteria,
    )

    # -----------------------------------------------------
    # Decision
    # -----------------------------------------------------

    interview_questions = {}

    if ats_score >= criteria:
        decision = "Selected"

        subject, body = selected_email(
            name
        )

        try:
            send_email(
                recipient=email,
                subject=subject,
                body=body,
            )

            print(
                f"Selected email sent to {email}"
            )

        except Exception as exc:
            print(
                f"Failed to send selected email: {exc}"
            )

        interview_questions = (
            generate_interview_questions(
                job_description,
                required_skills,
            )
        )

    elif ats_score >= criteria - 20:
        decision = "Consider for Internship"

        interview_questions = (
            generate_interview_questions(
                job_description,
                required_skills,
            )
        )

    else:
        decision = "Rejected"

        subject, body = rejection_email(
            name
        )

        try:
            send_email(
                recipient=email,
                subject=subject,
                body=body,
            )

            print(
                f"Rejection email sent to {email}"
            )

        except Exception as exc:
            print(
                f"Failed to send rejection email: {exc}"
            )

    # -----------------------------------------------------
    # Skill gap
    # -----------------------------------------------------

    skill_gap = generate_skill_gap(
        skill_match[
            "missing_skills"
        ]
    )

    # -----------------------------------------------------
    # Application status
    # -----------------------------------------------------

    if decision == "Selected":
        application_status = "Selected"

    elif decision == "Rejected":
        application_status = "Rejected"

    else:
        application_status = "Pending"

    # -----------------------------------------------------
    # Save candidate
    # -----------------------------------------------------

    candidate_result = save_candidate(
        drive_id=drive_id,
        name=name,
        email=email,
        phone=phone,
        resume_filename=file_path.name,
        resume_skills=skills,
        required_skills=required_skills,
        matched_skills=skill_match[
            "matched_skills"
        ],
        missing_skills=skill_match[
            "missing_skills"
        ],
        skill_match_score=skill_match[
            "score"
        ],
        skill_gap=skill_gap,
        ats_score=ats_score,
        criteria=criteria,
        decision=decision,
        interview_questions=interview_questions,
        application_status=application_status,
    )

    print(
        "SAVED CANDIDATE:",
        repr(candidate_result),
    )

    # -----------------------------------------------------
    # IMPORTANT:
    # Candidate does NOT receive internal ATS data.
    # -----------------------------------------------------

    return {
        "status": "submitted",
        "message": (
            "Resume submitted successfully. "
            "Please check your email for the result."
        ),
    }


# =========================================================
# OLD DEVELOPER / SWAGGER ANALYSIS ENDPOINT
#
# You can keep this for testing.
# Real candidate UI does NOT use it anymore.
# =========================================================

@router.post(
    "/extract/{filename}"
)
async def extract_resume_text(
    filename: str,
    job_description: str,
    criteria: int = Query(
        70,
        ge=0,
        le=100,
    ),
    drive_id: str = Query(...),
):
    file_path = (
        Path(settings.UPLOAD_DIR) /
        filename
    )

    try:
        text = extract_text_from_pdf(
            str(file_path)
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Resume file not found.",
        )

    name = extract_name_with_llm(
        text
    )

    email = extract_email(
        text
    )

    if not email:
        raise HTTPException(
            status_code=400,
            detail="Could not extract candidate email from resume.",
        )

    if candidate_already_exists(
        drive_id,
        email,
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "This email has already been submitted "
                "for this recruitment drive."
            ),
        )

    phone = extract_phone(
        text
    )

    skills_section = extract_skills_section(
        text
    )

    skills = extract_skills_with_llm(
        skills_section or text
    )

    education = extract_education(
        text
    )

    experience = extract_experience(
        text
    )

    projects = extract_projects_with_llm(
        text
    )

    required_skills = extract_skills_with_llm(
        job_description
    )

    skill_match = calculate_skill_match(
        skills,
        required_skills,
    )

    ats_score = calculate_ats_score(
        skill_match,
        education,
        experience,
        projects,
    )

    interview_questions = {}

    if ats_score >= criteria:
        decision = "Selected"

        subject, body = selected_email(
            name
        )

        try:
            send_email(
                recipient=email,
                subject=subject,
                body=body,
            )
        except Exception as exc:
            print(
                f"Failed to send selected email: {exc}"
            )

        interview_questions = (
            generate_interview_questions(
                job_description,
                required_skills,
            )
        )

    elif ats_score >= criteria - 20:
        decision = "Consider for Internship"

        interview_questions = (
            generate_interview_questions(
                job_description,
                required_skills,
            )
        )

    else:
        decision = "Rejected"

        subject, body = rejection_email(
            name
        )

        try:
            send_email(
                recipient=email,
                subject=subject,
                body=body,
            )
        except Exception as exc:
            print(
                f"Failed to send rejection email: {exc}"
            )

    skill_gap = generate_skill_gap(
        skill_match[
            "missing_skills"
        ]
    )

    if decision == "Selected":
        application_status = "Selected"
    elif decision == "Rejected":
        application_status = "Rejected"
    else:
        application_status = "Pending"

    candidate_result = save_candidate(
        drive_id=drive_id,
        name=name,
        email=email,
        phone=phone,
        resume_filename=file_path.name,
        resume_skills=skills,
        required_skills=required_skills,
        matched_skills=skill_match[
            "matched_skills"
        ],
        missing_skills=skill_match[
            "missing_skills"
        ],
        skill_match_score=skill_match[
            "score"
        ],
        skill_gap=skill_gap,
        ats_score=ats_score,
        criteria=criteria,
        decision=decision,
        interview_questions=interview_questions,
        application_status=application_status,
    )

    return {
        "filename": filename,
        "candidate": {
            "name": name,
            "email": email,
            "phone": phone,
            "skills": skills,
            "education": education,
            "experience": experience,
            "projects": projects,
            "skill_match": skill_match,
            "ats_score": ats_score,
            "criteria": criteria,
            "decision": decision,
            "skill_gap": skill_gap,
            "interview_questions": interview_questions,
        },
    }


@router.post("/job-description")
async def analyze_job_description(
    job_description: str,
):
    required_skills = extract_skills_with_llm(
        job_description
    )

    return {
        "job_description": job_description,
        "required_skills": required_skills,
    }