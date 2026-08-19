from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.services.email_services import send_email
from app.services.email_templates import (
    rejection_email,
    shortlisted_email,
)
from app.services.company_service import (
    get_company_dashboard,
    shortlist_candidate as company_shortlist_candidate,
    reject_company_candidate,
    get_public_recruitment_drive,
    verify_company_drive_access,
    export_selected_shortlisted_csv,
)


router = APIRouter(
    prefix="/application",
    tags=["Application"],
)

class RecruiterRegisterRequest(BaseModel):
    company_name: str
    job_title: str
    job_description: str
    criteria: int

# =========================================================
# Company access request
# =========================================================

class CompanyAccessRequest(BaseModel):
    company_id: str
    drive_id: str
    job_description: str
    criteria: int

class RecruiterLoginRequest(BaseModel):
    company_id: str
    drive_id: str

@router.post("/company/login")
async def login_recruiter(
    request: RecruiterLoginRequest,
):
    try:
        from app.services.company_service import login_recruiter

        result = login_recruiter(
            company_id=request.company_id,
            drive_id=request.drive_id,
        )

        return {
            "status": "success",
            "message": "Recruiter login successful.",
            "company": result,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Recruiter login failed: {exc}",
        ) from exc

@router.post("/company/register")
async def register_recruiter(
    request: RecruiterRegisterRequest,
):
    try:
        from app.services.company_service import register_recruiter

        result = register_recruiter(
            company_name=request.company_name,
            job_title=request.job_title,
            job_description=request.job_description,
            criteria=request.criteria,
        )

        return {
            "status": "success",
            "message": "Recruitment drive created successfully.",
            "company": result,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create recruitment drive: {exc}",
        ) from exc

@router.post("/company/access")
async def company_access(
    request: CompanyAccessRequest,
):
    try:
        result = verify_company_drive_access(
            company_id=request.company_id,
            drive_id=request.drive_id,
            job_description=request.job_description,
            criteria=request.criteria,
        )

        return {
            "status": "success",
            "message": "Company access verified successfully.",
            "company": result,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
        ) from exc


# =========================================================
# Candidate-facing public recruitment details
# IMPORTANT:
# criteria is NOT returned.
# =========================================================

@router.get("/drive/{drive_id}")
async def get_drive_details(
    drive_id: str,
):
    try:
        return get_public_recruitment_drive(
            drive_id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


# =========================================================
# Existing email routes
# =========================================================

@router.post("/{candidate_email}/shortlist")
async def shortlist_candidate(
    candidate_email: str,
    candidate_name: str,
):
    subject, body = shortlisted_email(
        candidate_name
    )

    try:
        send_email(
            recipient=candidate_email,
            subject=subject,
            body=body,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send shortlist email: {exc}",
        ) from exc

    return {
        "status": "Shortlisted",
        "message": "Shortlisted email sent successfully.",
    }


@router.post("/{candidate_email}/reject")
async def reject_candidate(
    candidate_email: str,
    candidate_name: str,
):
    subject, body = rejection_email(
        candidate_name
    )

    try:
        send_email(
            recipient=candidate_email,
            subject=subject,
            body=body,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send rejection email: {exc}",
        ) from exc

    return {
        "status": "Rejected",
        "message": "Rejection email sent successfully.",
    }


# =========================================================
# Company dashboard
# =========================================================

@router.get(
    "/company/{company_id}/drive/{drive_id}/dashboard"
)
async def company_dashboard(
    company_id: str,
    drive_id: str,
):
    try:
        return get_company_dashboard(
            company_id=company_id,
            drive_id=drive_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


# =========================================================
# Company shortlist
# =========================================================

@router.post(
    "/company/{company_id}/drive/{drive_id}/candidate/{candidate_id}/shortlist"
)
async def shortlist_company_candidate(
    company_id: str,
    drive_id: str,
    candidate_id: str,
):
    try:
        result = company_shortlist_candidate(
            company_id=company_id,
            drive_id=drive_id,
            candidate_id=candidate_id,
        )

        return {
            "status": "Shortlisted",
            "message": "Candidate shortlisted successfully.",
            "candidate": result,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


# =========================================================
# Company reject
# =========================================================

@router.post(
    "/company/{company_id}/drive/{drive_id}/candidate/{candidate_id}/reject"
)
async def reject_company_candidate_route(
    company_id: str,
    drive_id: str,
    candidate_id: str,
):
    try:
        result = reject_company_candidate(
            company_id=company_id,
            drive_id=drive_id,
            candidate_id=candidate_id,
        )

        return {
            "status": "Rejected",
            "message": "Candidate rejected successfully.",
            "candidate": result,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


# =========================================================
# CSV export
# =========================================================

@router.get(
    "/company/{company_id}/drive/{drive_id}/export/csv"
)
async def export_candidates_csv(
    company_id: str,
    drive_id: str,
):
    try:
        csv_file = export_selected_shortlisted_csv(
            company_id=company_id,
            drive_id=drive_id,
        )

        return StreamingResponse(
            iter([csv_file.getvalue()]),
            media_type="text/csv",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="candidates_{drive_id}.csv"'
                ),
            },
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to export candidates: {exc}",
        ) from exc

