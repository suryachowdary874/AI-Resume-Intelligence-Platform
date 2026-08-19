from __future__ import annotations

import csv
import io

from app.core.supabase_client import supabase
from app.services.email_services import send_email
from app.services.email_templates import (
    rejection_email,
    shortlisted_email,
)
from uuid import uuid4

def get_recruitment_drive(drive_id: str) -> dict:
    """
    Internal/admin use.

    Returns complete recruitment-drive information, including criteria.
    Do NOT expose this response directly to candidates.
    """
    response = (
        supabase
        .table("recruitment_drives")
        .select(
            "id, company_id, job_title, job_description, criteria"
        )
        .eq("id", drive_id)
        .single()
        .execute()
    )

    if not response.data:
        raise ValueError("Recruitment drive not found.")

    return response.data


def get_public_recruitment_drive(drive_id: str) -> dict:
    """
    Candidate-safe recruitment-drive information.

    IMPORTANT:
    criteria is intentionally NOT returned.
    """
    response = (
        supabase
        .table("recruitment_drives")
        .select(
            "id, job_title, job_description"
        )
        .eq("id", drive_id)
        .single()
        .execute()
    )

    if not response.data:
        raise ValueError("Recruitment drive not found.")

    return response.data


def verify_company_drive_access(
    company_id: str,
    drive_id: str,
    job_description: str,
    criteria: int,
) -> dict:
    """
    Validate the company + recruitment drive information entered
    by the company.

    This is an access gate, not full authentication.
    """

    response = (
        supabase
        .table("recruitment_drives")
        .select(
            "id, company_id, job_title, job_description, criteria"
        )
        .eq("id", drive_id)
        .eq("company_id", company_id)
        .single()
        .execute()
    )

    drive = response.data

    if not drive:
        raise ValueError(
            "Recruitment drive not found for this company."
        )

    submitted_description = (
        " ".join(job_description.split())
        .strip()
        .lower()
    )

    stored_description = (
        " ".join(drive["job_description"].split())
        .strip()
        .lower()
    )

    if submitted_description != stored_description:
        raise ValueError(
            "Job description does not match this recruitment drive."
        )

    if int(criteria) != int(drive["criteria"]):
        raise ValueError(
            "Criteria does not match this recruitment drive."
        )

    return {
        "company_id": drive["company_id"],
        "drive_id": drive["id"],
        "job_title": drive["job_title"],
        "criteria": drive["criteria"],
        "application_path": f"/apply/{drive['id']}",
    }


def get_company_dashboard(
    company_id: str,
    drive_id: str,
) -> dict:

    drive_response = (
        supabase
        .table("recruitment_drives")
        .select(
            "id, company_id, job_title, job_description, criteria"
        )
        .eq("id", drive_id)
        .eq("company_id", company_id)
        .single()
        .execute()
    )

    drive = drive_response.data

    if not drive:
        raise ValueError(
            "Recruitment drive not found for this company."
        )

    candidates_response = (
        supabase
        .table("candidates")
        .select(
            "id, name, phone, email, ats_score, decision, application_status"
        )
        .eq("drive_id", drive_id)
        .order("ats_score", desc=True)
        .execute()
    )

    candidates = candidates_response.data or []

    applied_count = len(candidates)

    selected_count = sum(
        1
        for candidate in candidates
        if candidate.get("application_status") == "Selected"
    )

    rejected_count = sum(
        1
        for candidate in candidates
        if candidate.get("application_status") == "Rejected"
    )

    shortlisted_count = sum(
        1
        for candidate in candidates
        if candidate.get("application_status") == "Shortlisted"
    )

    internship_count = sum(
        1
        for candidate in candidates
        if (
            candidate.get("decision") == "Consider for Internship"
            and candidate.get("application_status") == "Pending"
        )
    )

    selected_candidates = [
        {
            "id": candidate.get("id"),
            "name": candidate.get("name"),
            "phone": candidate.get("phone"),
            "email": candidate.get("email"),
            "ats_score": candidate.get("ats_score"),
            "decision": candidate.get("decision"),
            "application_status": candidate.get(
                "application_status"
            ),
        }
        for candidate in candidates
        if candidate.get("application_status") == "Selected"
    ]

    shortlisted_candidates = [
        {
            "id": candidate.get("id"),
            "name": candidate.get("name"),
            "phone": candidate.get("phone"),
            "email": candidate.get("email"),
            "ats_score": candidate.get("ats_score"),
            "decision": candidate.get("decision"),
            "application_status": candidate.get(
                "application_status"
            ),
        }
        for candidate in candidates
        if candidate.get("application_status") == "Shortlisted"
    ]

    internship_candidates = [
        {
            "id": candidate.get("id"),
            "name": candidate.get("name"),
            "phone": candidate.get("phone"),
            "email": candidate.get("email"),
            "ats_score": candidate.get("ats_score"),
            "decision": candidate.get("decision"),
            "application_status": candidate.get(
                "application_status"
            ),
        }
        for candidate in candidates
        if (
            candidate.get("decision") == "Consider for Internship"
            and candidate.get("application_status") == "Pending"
        )
    ]

    return {
        "drive": {
            "id": drive["id"],
            "company_id": drive["company_id"],
            "job_title": drive["job_title"],
            "job_description": drive["job_description"],
            "criteria": drive["criteria"],
            "application_path": f"/apply/{drive['id']}",
        },
        "summary": {
            "students_applied": applied_count,
            "students_selected": selected_count,
            "students_shortlisted": shortlisted_count,
            "students_rejected": rejected_count,
            "students_considered_for_internship": internship_count,
        },
        "selected_candidates": selected_candidates,
        "shortlisted_candidates": shortlisted_candidates,
        "internship_candidates": internship_candidates,
    }


def shortlist_candidate(
    company_id: str,
    drive_id: str,
    candidate_id: str,
) -> dict:

    drive_response = (
        supabase
        .table("recruitment_drives")
        .select("id")
        .eq("id", drive_id)
        .eq("company_id", company_id)
        .single()
        .execute()
    )

    if not drive_response.data:
        raise ValueError(
            "Recruitment drive not found for this company."
        )

    candidate_response = (
        supabase
        .table("candidates")
        .select(
            "id, name, email, application_status"
        )
        .eq("id", candidate_id)
        .eq("drive_id", drive_id)
        .single()
        .execute()
    )

    candidate = candidate_response.data

    if not candidate:
        raise ValueError(
            "Candidate not found for this recruitment drive."
        )

    (
        supabase
        .table("candidates")
        .update({
            "application_status": "Shortlisted"
        })
        .eq("id", candidate_id)
        .eq("drive_id", drive_id)
        .execute()
    )

    subject, body = shortlisted_email(
        candidate["name"]
    )

    send_email(
        recipient=candidate["email"],
        subject=subject,
        body=body,
    )

    return {
        "candidate_id": candidate_id,
        "name": candidate["name"],
        "email": candidate["email"],
        "application_status": "Shortlisted",
    }


def reject_company_candidate(
    company_id: str,
    drive_id: str,
    candidate_id: str,
) -> dict:

    drive_response = (
        supabase
        .table("recruitment_drives")
        .select("id")
        .eq("id", drive_id)
        .eq("company_id", company_id)
        .single()
        .execute()
    )

    if not drive_response.data:
        raise ValueError(
            "Recruitment drive not found for this company."
        )

    candidate_response = (
        supabase
        .table("candidates")
        .select(
            "id, name, email, application_status"
        )
        .eq("id", candidate_id)
        .eq("drive_id", drive_id)
        .single()
        .execute()
    )

    candidate = candidate_response.data

    if not candidate:
        raise ValueError(
            "Candidate not found for this recruitment drive."
        )

    (
        supabase
        .table("candidates")
        .update({
            "application_status": "Rejected"
        })
        .eq("id", candidate_id)
        .eq("drive_id", drive_id)
        .execute()
    )

    subject, body = rejection_email(
        candidate["name"]
    )

    send_email(
        recipient=candidate["email"],
        subject=subject,
        body=body,
    )

    return {
        "candidate_id": candidate_id,
        "name": candidate["name"],
        "email": candidate["email"],
        "application_status": "Rejected",
    }


def export_selected_shortlisted_csv(
    company_id: str,
    drive_id: str,
) -> io.StringIO:

    drive_response = (
        supabase
        .table("recruitment_drives")
        .select("id")
        .eq("id", drive_id)
        .eq("company_id", company_id)
        .single()
        .execute()
    )

    if not drive_response.data:
        raise ValueError(
            "Recruitment drive not found for this company."
        )

    candidates_response = (
        supabase
        .table("candidates")
        .select(
            "name, email, phone, ats_score, application_status"
        )
        .eq("drive_id", drive_id)
        .in_(
            "application_status",
            ["Selected", "Shortlisted"],
        )
        .order(
            "ats_score",
            desc=True,
        )
        .execute()
    )

    candidates = candidates_response.data or []

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Name",
        "Email",
        "Phone",
        "ATS Score",
        "Application Status",
    ])

    for candidate in candidates:
        writer.writerow([
            candidate.get("name", ""),
            candidate.get("email", ""),
            candidate.get("phone", ""),
            candidate.get("ats_score", ""),
            candidate.get(
                "application_status",
                "",
            ),
        ])

    output.seek(0)

    return output

from uuid import uuid4


def register_recruiter(
    company_name: str,
    job_title: str,
    job_description: str,
    criteria: int,
) -> dict:

    company_id = str(uuid4())
    drive_id = str(uuid4())

    company_response = (
        supabase
        .table("companies")
        .insert({
            "id": company_id,
            "company_name": company_name.strip(),
        })
        .execute()
    )

    if not company_response.data:
        raise ValueError(
            "Failed to create company."
        )

    drive_response = (
        supabase
        .table("recruitment_drives")
        .insert({
            "id": drive_id,
            "company_id": company_id,
            "job_title": job_title.strip(),
            "job_description": job_description.strip(),
            "criteria": criteria,
        })
        .execute()
    )

    if not drive_response.data:
        raise ValueError(
            "Failed to create recruitment drive."
        )

    return {
        "company_id": company_id,
        "drive_id": drive_id,
        "job_title": job_title.strip(),
        "criteria": criteria,
        "application_link": (
            f"http://localhost:5173/apply/{drive_id}"
        ),
    }

def login_recruiter(
    company_id: str,
    drive_id: str,
) -> dict:
    response = (
        supabase
        .table("recruitment_drives")
        .select(
            "id, company_id, job_title, job_description, criteria"
        )
        .eq("id", drive_id)
        .eq("company_id", company_id)
        .single()
        .execute()
    )

    if not response.data:
        raise ValueError(
            "Invalid company ID or drive ID."
        )

    drive = response.data

    return {
        "company_id": drive["company_id"],
        "drive_id": drive["id"],
        "job_title": drive["job_title"],
        "criteria": drive["criteria"],
        "dashboard_path": (
            f"/company/dashboard/"
            f"{drive['company_id']}/"
            f"{drive['id']}"
        ),
        "application_link": (
            f"http://localhost:5173/apply/"
            f"{drive['id']}"
        ),
    }