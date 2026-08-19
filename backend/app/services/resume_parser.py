import fitz
import re
from pathlib import Path


# =========================================================
# PDF TEXT EXTRACTION
# =========================================================

def extract_text_from_pdf(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Resume file not found")

    document = fitz.open(path)

    try:
        pages = []

        for page in document:
            text = page.get_text("text")

            if text:
                pages.append(text)

        return "\n".join(pages).strip()

    finally:
        document.close()


# =========================================================
# BASIC INFORMATION
# =========================================================

def extract_email(text: str) -> str | None:
    match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text,
    )

    if match:
        return match.group(0)

    return None


def extract_phone(text: str) -> str | None:
    patterns = [
        r"(?:\+91[-\s]?)?[6-9]\d{9}",
        r"(?:\+91[-\s]?)?\d{5}[-\s]\d{5}",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            return match.group(0)

    return None


def extract_name(text: str) -> str | None:
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    if not lines:
        return None

    # First few lines of a resume usually contain the name.
    for line in lines[:8]:
        cleaned = line.strip()

        # Ignore obvious contact / heading lines.
        lowered = cleaned.lower()

        if (
            "@" in cleaned
            or re.search(r"\d{7,}", cleaned)
            or lowered in {
                "resume",
                "curriculum vitae",
                "cv",
            }
        ):
            continue

        # A practical name check.
        if 1 < len(cleaned.split()) <= 5:
            return cleaned

    return lines[0]


# =========================================================
# NORMALIZATION
# =========================================================

def _clean_lines(text: str) -> list[str]:
    lines = []

    for raw_line in text.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        line = re.sub(r"[ \t]+", " ", line)

        lines.append(line)

    return lines


def _normalize_heading(line: str) -> str:
    line = line.strip().lower()

    line = re.sub(
        r"^[\s•·\-|]+",
        "",
        line,
    )

    line = re.sub(
        r"[\s:|•·\-]+$",
        "",
        line,
    )

    line = re.sub(
        r"\s+",
        " ",
        line,
    )

    return line


# =========================================================
# SECTION DEFINITIONS
# =========================================================

SKILL_SECTION_HEADERS = {
    "skills",
    "skill",
    "technical skills",
    "technical skill",
    "technical skills and tools",
    "technical skills & tools",
    "skills and technologies",
    "skills & technologies",
    "technical expertise",
    "core technical skills",
}

EDUCATION_HEADERS = {
    "education",
    "academic background",
    "academic qualifications",
    "educational background",
    "qualifications",
}

EXPERIENCE_HEADERS = {
    "experience",
    "work experience",
    "professional experience",
    "employment history",
    "work history",
    "internship experience",
    "internships",
}

PROJECT_HEADERS = {
    "projects",
    "academic projects",
    "personal projects",
    "key projects",
    "project experience",
}

COMMON_SECTION_HEADERS = (
    SKILL_SECTION_HEADERS
    | EDUCATION_HEADERS
    | EXPERIENCE_HEADERS
    | PROJECT_HEADERS
    | {
        "summary",
        "professional summary",
        "profile",
        "objective",
        "career objective",
        "certifications",
        "achievements",
        "awards",
        "publications",
        "research",
        "interests",
        "hobbies",
        "contact",
        "references",
        "languages",
    }
)


# =========================================================
# GENERIC SECTION EXTRACTION
# =========================================================

def _find_section_start(
    lines: list[str],
    headers: set[str],
):
    for index, line in enumerate(lines):
        normalized = _normalize_heading(line)

        if normalized in headers:
            return index

    return None


def _extract_section(
    text: str,
    headers: set[str],
    stop_headers: set[str] | None = None,
) -> str:

    lines = _clean_lines(text)

    start_index = _find_section_start(
        lines,
        headers,
    )

    if start_index is None:
        return ""

    stop_headers = (
        stop_headers
        if stop_headers is not None
        else COMMON_SECTION_HEADERS
    )

    collected = []

    for line in lines[start_index + 1:]:
        normalized = _normalize_heading(line)

        # Stop at another major section.
        if normalized in stop_headers:
            break

        collected.append(line)

    return "\n".join(collected).strip()


# =========================================================
# SKILLS SECTION
# =========================================================

def extract_skills_section(text: str) -> str:
    """
    Extract the complete visible technical-skills section.

    This deliberately does NOT maintain a skill dictionary.

    It preserves category headings such as:

        Programming
        Tools
        Machine Learning
        Deep Learning

    and lets the LLM decide which items are actual skills.
    """

    lines = _clean_lines(text)

    start_index = _find_section_start(
        lines,
        SKILL_SECTION_HEADERS,
    )

    if start_index is None:
        return ""

    collected = []

    for line in lines[start_index + 1:]:
        normalized = _normalize_heading(line)

        # Major sections end the skills block.
        if normalized in (
            {
                "education",
                "academic background",
                "academic qualifications",
                "educational background",
                "qualifications",
                "experience",
                "work experience",
                "professional experience",
                "employment history",
                "work history",
                "internship experience",
                "internships",
                "projects",
                "academic projects",
                "personal projects",
                "key projects",
                "project experience",
                "certifications",
                "achievements",
                "awards",
                "publications",
                "research",
                "interests",
                "hobbies",
                "references",
            }
        ):
            break

        collected.append(line)

    return "\n".join(collected).strip()


# =========================================================
# RAW SKILL EXTRACTION
# =========================================================

def extract_skills(text: str) -> list[str]:
    """
    Basic non-LLM skill extraction.

    This is a fallback/helper.
    The main pipeline can still use the LLM extractor.
    """

    lines = _clean_lines(text)

    start_index = _find_section_start(
        lines,
        SKILL_SECTION_HEADERS,
    )

    if start_index is None:
        return []

    collected = []

    for line in lines[start_index + 1:]:
        normalized = _normalize_heading(line)

        if normalized in {
            "education",
            "experience",
            "work experience",
            "professional experience",
            "projects",
            "certifications",
            "achievements",
            "awards",
            "publications",
            "interests",
            "references",
        }:
            break

        collected.append(line)

    result = []

    for line in collected:

        # Preserve the entire line first.
        skill_part = line

        # If line has "Tools: Python, Docker",
        # remove only the category label.
        if ":" in line:
            prefix, value = line.split(":", 1)

            # A short prefix is very likely a category.
            if len(prefix.split()) <= 6:
                skill_part = value

        parts = re.split(
            r"[,;|•·]+",
            skill_part,
        )

        for part in parts:
            skill = re.sub(
                r"\s+",
                " ",
                part,
            ).strip(" :-\t\r\n")

            if not skill:
                continue

            if len(skill) > 80:
                continue

            result.append(skill)

    cleaned = []
    seen = set()

    for skill in result:

        key = skill.lower()

        if key in seen:
            continue

        seen.add(key)
        cleaned.append(skill)

    return cleaned


# =========================================================
# EDUCATION
# =========================================================

def extract_education(text: str) -> str | None:
    """
    Extract the education section.

    Keeps multiple lines instead of assuming that the
    first four lines are sufficient.
    """

    section = _extract_section(
        text,
        EDUCATION_HEADERS,
    )

    if not section:
        return None

    return section


# =========================================================
# EXPERIENCE
# =========================================================

def extract_experience(text: str) -> str | None:
    """
    Extract the complete experience section.
    """

    section = _extract_section(
        text,
        EXPERIENCE_HEADERS,
    )

    if not section:
        return None

    return section


# =========================================================
# PROJECTS
# =========================================================

def extract_projects_section(text: str) -> str | None:
    """
    Extract the raw project section.

    The LLM project extractor can use this later.
    """

    section = _extract_section(
        text,
        PROJECT_HEADERS,
    )

    if not section:
        return None

    return section


# =========================================================
# DEBUGGING HELPER
# =========================================================

def debug_resume_sections(text: str) -> dict:
    """
    Useful during development.

    Returns all detected sections so we can see exactly
    what the PDF parser is finding.
    """

    skills = extract_skills_section(text)
    education = extract_education(text)
    experience = extract_experience(text)
    projects = extract_projects_section(text)

    result = {
        "skills_section": skills,
        "education": education,
        "experience": experience,
        "projects": projects,
    }

    print("\n" + "=" * 70)
    print("RESUME SECTION DEBUG")
    print("=" * 70)

    print("\n--- SKILLS ---")
    print(skills or "[NOT FOUND]")

    print("\n--- EDUCATION ---")
    print(education or "[NOT FOUND]")

    print("\n--- EXPERIENCE ---")
    print(experience or "[NOT FOUND]")

    print("\n--- PROJECTS ---")
    print(projects or "[NOT FOUND]")

    print("=" * 70 + "\n")

    return result