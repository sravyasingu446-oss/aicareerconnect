"""
Mistral AI Service (app/services/mistral_service.py)
----------------------------------------------------
Encapsulates all interactions with the Mistral API.
Routes never call the API directly — they go through this service,
making it easy to swap models, add caching, or mock during tests.
"""

from flask import current_app
from mistralai import Mistral

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None


CAREER_SYSTEM_PROMPT = """You are an expert AI Career Advisor. Your role is to:
1. Understand the user's skills, interests, and career goals.
2. Suggest relevant career paths, job roles, and industries.
3. Recommend skills to learn and resources to use.
4. Provide actionable, personalised advice.
Be encouraging, concise, and specific. Use bullet points where helpful."""


def get_client() -> Mistral:
    """Return a configured Mistral client using the app's API key."""
    api_key = current_app.config.get('MISTRAL_API_KEY', '')
    if not api_key:
        raise ValueError('MISTRAL_API_KEY is not set. Add it to your .env file.')
    return Mistral(api_key=api_key)


def chat(messages: list[dict], system_prompt: str | None = None) -> str:
    """
    Send a conversation to Mistral and return the assistant's reply.

    Parameters
    ----------
    messages : list[dict]
        List of {"role": "user"|"assistant", "content": "..."} dicts.
    system_prompt : str, optional
        Override the default career-advisor system prompt.

    Returns
    -------
    str
        The assistant's text reply.
    """
    try:
        client = get_client()
    except ValueError as exc:
        # Mistral API key not configured — return a harmless message so routes/templates
        # can render without raising an unhandled exception. Do NOT expose secrets.
        return '[Mistral API key not configured — set MISTRAL_API_KEY in your .env file]'
    model = current_app.config.get('MISTRAL_MODEL', 'mistral-large-latest')

    full_messages = [
        {'role': 'system', 'content': system_prompt or CAREER_SYSTEM_PROMPT},
        *messages,
    ]

    response = client.chat.complete(
        model=model,
        messages=full_messages,
    )

    return response.choices[0].message.content


def _profile_summary(profile_data: dict) -> str:
    return (
        f"Education:\n{profile_data.get('education', 'None')}\n\n"
        f"Skills:\n{profile_data.get('skills', 'None')}\n\n"
        f"Interests:\n{profile_data.get('interests', 'None')}\n\n"
        f"Certifications:\n{profile_data.get('certifications', 'None')}\n\n"
        f"Experience:\n{profile_data.get('experience', 'None')}\n\n"
        f"Career Goal: {profile_data.get('career_goal', 'Not specified')}"
    )


def career_recommendations(profile_data: dict) -> str:
    prompt = (
        "You are styling a career recommendation report for a student. "
        "Read the profile below and provide up to 5 suitable career paths, example roles, "
        "and the skills they should focus on. Keep the response concise and actionable.\n\n"
        f"{_profile_summary(profile_data)}"
    )
    return chat([{'role': 'user', 'content': prompt}], system_prompt=CAREER_SYSTEM_PROMPT)


def gap_analysis(profile_data: dict) -> str:
    prompt = (
        "Compare the student's current skills and background to the career goal. "
        "List the gaps, missing skills, and the top 3 actions the student should take.\n\n"
        f"{_profile_summary(profile_data)}"
    )
    return chat([{'role': 'user', 'content': prompt}], system_prompt=CAREER_SYSTEM_PROMPT)


def learning_roadmap(profile_data: dict) -> str:
    prompt = (
        "Build a step-by-step learning roadmap for this student based on their profile. "
        "Include skills, courses, projects, internships, and job search milestones.\n\n"
        f"{_profile_summary(profile_data)}"
    )
    return chat([{'role': 'user', 'content': prompt}], system_prompt=CAREER_SYSTEM_PROMPT)


def recommend_courses(profile_data: dict) -> str:
    prompt = (
        "Recommend 6 courses for this student's career goal. "
        "Organize them by level: beginner, intermediate, advanced. Include at least one project idea.\n\n"
        f"{_profile_summary(profile_data)}"
    )
    return chat([{'role': 'user', 'content': prompt}], system_prompt=CAREER_SYSTEM_PROMPT)


def job_search_suggestions(profile_data: dict, location: str = '') -> str:
    location_line = f'Location preferences: {location}' if location else 'Location preferences: Remote or local as available.'
    prompt = (
        "Suggest 5 job or internship opportunities for this student. "
        "Include role, company type, experience level, and the key skills matched. "
        f"{location_line}\n\n{_profile_summary(profile_data)}"
    )
    return chat([{'role': 'user', 'content': prompt}], system_prompt=CAREER_SYSTEM_PROMPT)


def analyze_resume_text(resume_text: str) -> str:
    prompt = (
        "Analyze the resume text below and provide strengths, weaknesses, improvements, "
        "and how well it matches the student's career goals.\n\n"
        f"{resume_text[:8000]}"
    )
    return chat([{'role': 'user', 'content': prompt}], system_prompt=CAREER_SYSTEM_PROMPT)


def generate_interview_questions(profile_data: dict) -> str:
    prompt = (
        "Create 8 interview questions for this student, including technical and HR questions. "
        "Mention which topic each question tests.\n\n"
        f"{_profile_summary(profile_data)}"
    )
    return chat([{'role': 'user', 'content': prompt}], system_prompt=CAREER_SYSTEM_PROMPT)


def review_interview_answer(question: str, answer: str) -> str:
    prompt = (
        "Review the following interview answer. Provide feedback on clarity, technical accuracy, "
        "recommendations for improvement, and one strength.\n\n"
        f"Question: {question}\n\nAnswer: {answer}"
    )
    return chat([{'role': 'user', 'content': prompt}], system_prompt=CAREER_SYSTEM_PROMPT)


def extract_text_from_pdf(filepath: str) -> str:
    if PyPDF2 is None:
        raise RuntimeError('PyPDF2 is required for resume extraction. Install it with pip install PyPDF2.')

    reader = PyPDF2.PdfReader(filepath)
    pages = [page.extract_text() or '' for page in reader.pages]
    return '\n\n'.join(pages)


def extract_skills(text: str) -> list[str]:
    """Ask Mistral to extract skill names from free-form text."""
    prompt = (
        "Extract a JSON array of skill names from the following text. "
        "Return ONLY the JSON array, nothing else.\n\n"
        f"Text: {text}"
    )
    raw = chat([{'role': 'user', 'content': prompt}])
    # Attempt to parse the JSON array
    import json
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return []
