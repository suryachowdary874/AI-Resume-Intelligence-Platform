def rejection_email(candidate_name: str) -> tuple[str, str]:
    subject = "Application Status – AI Resume Intelligence Platform"

    body = f"""Dear {candidate_name},

Thank you for your interest in the position and for taking the time to submit your resume.

After careful evaluation of your application against the current role requirements, we regret to inform you that your application has not been selected to proceed to the next stage of the recruitment process.

We appreciate your interest and the time you invested in the application process. We wish you every success in your future career opportunities.

Sincerely,
Recruitment Team
AI Resume Intelligence Platform
"""

    return subject, body


def selected_email(candidate_name: str) -> tuple[str, str]:
    subject = "Application Update – Selected for Next Stage"

    body = f"""Dear {candidate_name},

We are pleased to inform you that your application has successfully met the required evaluation criteria and has been selected to proceed to the next stage of the recruitment process.

Further details regarding the interview process and next steps will be communicated to you shortly.

We appreciate your interest in the opportunity and look forward to continuing the selection process with you.

Sincerely,
Recruitment Team
AI Resume Intelligence Platform
"""

    return subject, body


def shortlisted_email(candidate_name: str) -> tuple[str, str]:
    subject = "Application Update – Shortlisted for Further Consideration"

    body = f"""Dear {candidate_name},

We are pleased to inform you that your application has been shortlisted for further consideration.

We will update you regarding the next stages of the selection process in due course. Please continue to monitor your email for further communication from our recruitment team.

Thank you for your continued interest.

Sincerely,
Recruitment Team
AI Resume Intelligence Platform
"""

    return subject, body