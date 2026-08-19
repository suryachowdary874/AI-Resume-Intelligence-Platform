import json
import re
from groq import Groq

from app.core.config import settings


client = Groq(api_key=settings.GROQ_API_KEY)


def extract_skills_with_llm(text: str) -> list[str]:
    """
    Extract skills from resume text or a job description.

    The model is asked for JSON, but we intentionally do NOT use Groq's
    response_format/json_schema parameter here. This avoids request-level
    JSON validation failures.

    Returns:
        list[str]: extracted skills
    """

    if not text or not text.strip():
        return []

    system_prompt = """
You are a professional skill extraction engine.

Your task is to identify technical and professional skills that are
explicitly mentioned in the supplied text.

RULES:

1. Extract only skills that are explicitly present.
2. NEVER invent a skill.
3. NEVER infer a skill that is not explicitly written.
4. Keep different skills separate.
5. "Git" and "GitHub" are different.
6. "C" and "C++" are different.
7. "Java" and "JavaScript" are different.
8. Preserve the meaning of the original skill.
9. Minor formatting differences are allowed:
   "Tensor Flow" is still the same written skill as TensorFlow.
10. Include:
   - programming languages
   - libraries
   - frameworks
   - databases
   - developer tools
   - cloud technologies
   - ML/AI technologies
   - analytics tools
   - platforms
   - technical methodologies
11. Do not include:
   - candidate names
   - company names
   - college names
   - job titles
   - dates
   - section headings
   - generic words like "strong", "hardworking", "teamwork"
12. Return ONLY a JSON object.
13. The JSON object MUST have exactly this structure:

{
  "skills": [
    "skill 1",
    "skill 2",
    "skill 3"
  ]
}
"""

    user_prompt = f"""
Extract the explicitly mentioned skills from the following text.

TEXT:

{text}

Return ONLY JSON.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            temperature=0,
            reasoning_effort="low",
        )

        content = (
            response.choices[0].message.content or ""
        ).strip()

        print(
            "RAW LLM SKILL EXTRACTION RESPONSE:",
            repr(content)
        )

        if not content:
            print(
                "LLM SKILL EXTRACTION RETURNED EMPTY RESPONSE"
            )
            return []

        # ------------------------------------------------------
        # Remove markdown fences if the model used them.
        # ------------------------------------------------------

        if "```" in content:

            content = content.replace(
                "```json",
                ""
            )

            content = content.replace(
                "```JSON",
                ""
            )

            content = content.replace(
                "```",
                ""
            )

            content = content.strip()

        # ------------------------------------------------------
        # Locate JSON object even if the model added a sentence.
        # ------------------------------------------------------

        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1 or end <= start:
            print(
                "NO JSON OBJECT FOUND IN LLM RESPONSE:",
                repr(content)
            )
            return []

        json_text = content[start:end + 1]

        print(
            "EXTRACTED JSON:",
            repr(json_text)
        )

        # ------------------------------------------------------
        # Parse JSON locally.
        # ------------------------------------------------------

        try:
            data = json.loads(json_text)

        except json.JSONDecodeError as exc:
            print(
                "SKILL JSON PARSE ERROR:",
                exc
            )

            print(
                "BAD JSON:",
                repr(json_text)
            )

            return []

        # ------------------------------------------------------
        # Validate structure locally.
        # ------------------------------------------------------

        if not isinstance(data, dict):
            print(
                "SKILL RESPONSE IS NOT A DICTIONARY"
            )
            return []

        skills = data.get("skills")

        if not isinstance(skills, list):
            print(
                "SKILL RESPONSE DOES NOT CONTAIN A LIST"
            )
            return []

        # ------------------------------------------------------
        # Clean skills.
        # ------------------------------------------------------

        cleaned_skills = []
        seen = set()

        for skill in skills:

            if not isinstance(skill, str):
                continue

            skill = skill.strip()

            if not skill:
                continue

            # Collapse repeated whitespace.
            skill = re.sub(
                r"\s+",
                " ",
                skill
            )

            # Remove accidental surrounding punctuation.
            skill = skill.strip(
                " \t\r\n.,;:|"
            )

            if not skill:
                continue

            key = skill.lower()

            if key not in seen:

                seen.add(key)

                cleaned_skills.append(
                    skill
                )

        print(
            "LLM EXTRACTED SKILLS:",
            cleaned_skills
        )

        return cleaned_skills

    except Exception as exc:

        print(
            "LLM SKILL EXTRACTION ERROR:",
            repr(exc)
        )

        return []

def generate_interview_questions(job_description, skills):
    """
    Generate structured technical interview questions using Groq.

    Returns:
        dict: {
            "skill_name": [
                "question 1",
                "question 2",
                "question 3"
            ]
        }
    """

    allowed_skills = [
        str(skill).strip()
        for skill in skills
        if isinstance(skill, str) and skill.strip()
    ]

    if not allowed_skills:
        return {}

    prompt = f"""
Generate technical interview questions based on the following job description.

JOB DESCRIPTION:
{job_description}

ALLOWED SKILLS:
{allowed_skills}

Rules:
1. Generate questions ONLY for skills listed in ALLOWED SKILLS.
2. Generate exactly 3 questions per skill.
3. Questions must be technical and relevant to the job description.
4. Return ONLY valid JSON.
5. Do NOT return markdown.
6. Do NOT use ```json or ``` fences.
7. Use this exact JSON structure:

{{
    "SQL": [
        "Question 1",
        "Question 2",
        "Question 3"
    ],
    "Python": [
        "Question 1",
        "Question 2",
        "Question 3"
    ]
}}
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You generate structured technical interview questions. "
                        "Return ONLY valid JSON. "
                        "Never return markdown or explanations."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.3,
        )

        content = (response.choices[0].message.content or "").strip()

        print("RAW LLM INTERVIEW RESPONSE:", repr(content))

        if not content:
            print("LLM returned an empty interview response.")
            return {}

        # Remove markdown fences if the model still returns them.
        if content.startswith("```"):
            lines = content.splitlines()

            if lines and lines[0].strip().startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]

            content = "\n".join(lines).strip()

        try:
            questions = json.loads(content)
        except json.JSONDecodeError as exc:
            print("INTERVIEW QUESTIONS JSON ERROR:", exc)
            print("INVALID INTERVIEW CONTENT:", repr(content))
            return {}

        if not isinstance(questions, dict):
            print("INTERVIEW QUESTIONS RESPONSE IS NOT A DICTIONARY")
            return {}

        # Normalize allowed skill names.
        allowed_map = {
            skill.strip().lower(): skill.strip()
            for skill in allowed_skills
        }

        validated_questions = {}

        for key, value in questions.items():
            if not isinstance(key, str):
                continue

            normalized_key = key.strip().lower()

            # Ignore skills that were not supplied.
            if normalized_key not in allowed_map:
                continue

            if not isinstance(value, list):
                continue

            cleaned_questions = []

            for question in value:
                if not isinstance(question, str):
                    continue

                question = question.strip()

                if not question:
                    continue

                cleaned_questions.append(question)

            if cleaned_questions:
                canonical_skill = allowed_map[normalized_key]

                # Keep at most 3 questions.
                validated_questions[canonical_skill] = cleaned_questions[:3]

        print("VALIDATED INTERVIEW QUESTIONS:", validated_questions)

        return validated_questions

    except Exception as exc:
        print("INTERVIEW QUESTION GENERATION ERROR:", exc)
        return {}

def extract_name_with_llm(text: str) -> str | None:
    prompt = f"""
Extract ONLY the candidate's full name from this resume.

Rules:
- Return only the person's name.
- Do not return headings like Skills, Languages, Education, Experience.
- Do not return email, phone, college, company, or job title.
- If the name cannot be identified confidently, return null.

Resume:
{text}
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": "You extract candidate names from resumes."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
        )

        name = (response.choices[0].message.content or "").strip()

        if not name or name.lower() == "null":
            return None

        return name

    except Exception as exc:
        print("NAME EXTRACTION ERROR:", exc)
        return None
def extract_projects_with_llm(text: str) -> list[str]:
    prompt = f"""
Extract the projects explicitly mentioned in this resume.

Rules:
- Return only project names.
- Do not invent projects.
- Do not include job titles, companies, certifications, or skills.
- Keep each project as a separate item.
- Return JSON only.

Resume:
{text}

Return:
{{
    "projects": [
        "Project 1",
        "Project 2"
    ]
}}
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": "You extract project names from resumes."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            reasoning_effort="low",
        )

        content = (response.choices[0].message.content or "").strip()

        if "```" in content:
            content = content.replace("```json", "")
            content = content.replace("```JSON", "")
            content = content.replace("```", "").strip()

        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1:
            return []

        data = json.loads(content[start:end + 1])

        projects = data.get("projects", [])

        if not isinstance(projects, list):
            return []

        return [
            project.strip()
            for project in projects
            if isinstance(project, str) and project.strip()
        ]

    except Exception as exc:
        print("PROJECT EXTRACTION ERROR:", exc)
        return []
