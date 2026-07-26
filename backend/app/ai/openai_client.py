"""
OpenAI GPT Client

Provides GPT-powered features:
- JD data extraction
- Resume improvement suggestions
- Interview question generation
- Skill gap learning roadmap

Falls back to rule-based alternatives when no API key is configured.
"""

import json
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


async def _call_openai(
    system_prompt: str,
    user_prompt: str,
    response_format: Optional[str] = "json_object",
    max_tokens: int = 2000,
) -> Optional[Dict[str, Any]]:
    """
    Make a call to the OpenAI API.

    Args:
        system_prompt: System message for the model.
        user_prompt: User message/prompt.
        response_format: "json_object" for structured output.
        max_tokens: Maximum tokens in the response.

    Returns:
        Parsed JSON response, or None if API is unavailable.
    """
    if not settings.has_openai:
        return None

    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        kwargs: Dict[str, Any] = {
            "model": settings.OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": max_tokens,
            "temperature": 0.3,
        }

        if response_format == "json_object":
            kwargs["response_format"] = {"type": "json_object"}

        response = await client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content

        if content and response_format == "json_object":
            return json.loads(content)
        return {"text": content}

    except Exception as e:
        logger.error("openai.call_failed", error=str(e))
        return None


async def extract_jd_with_gpt(jd_text: str) -> Optional[Dict[str, Any]]:
    """
    Use GPT to extract structured data from a job description.

    Returns:
        Dict with skills, responsibilities, qualifications, or None.
    """
    system_prompt = """You are an expert HR analyst. Extract structured information from job descriptions.
Return JSON with these fields:
- skills: array of technical and soft skills required
- responsibilities: array of key responsibilities
- qualifications: array of required qualifications
- experience_years: minimum years of experience (integer or null)
- education: required education level (string or null)
- certifications: array of required/preferred certifications"""

    user_prompt = f"Extract structured data from this job description:\n\n{jd_text[:3000]}"

    return await _call_openai(system_prompt, user_prompt)


async def generate_resume_suggestions(
    resume_data: Dict[str, Any],
    job_data: Optional[Dict[str, Any]] = None,
) -> Optional[Dict[str, Any]]:
    """
    Generate AI-powered resume improvement suggestions.

    Args:
        resume_data: Parsed resume data.
        job_data: Optional target job data for tailored suggestions.

    Returns:
        Dict with categorized suggestions.
    """
    system_prompt = """You are an expert career coach and resume reviewer.
Analyze the resume and provide specific, actionable improvement suggestions.
Return JSON with:
- missing_keywords: array of important keywords to add
- better_action_verbs: array of {original, suggested} replacements
- ats_optimization: array of ATS-friendly suggestions
- project_improvements: array of suggestions for better project descriptions
- skills_suggestions: array of skills to add based on experience
- general_tips: array of general resume improvement tips
- overall_score: integer 1-100 rating of the resume quality"""

    resume_summary = json.dumps({
        "name": resume_data.get("name"),
        "skills": resume_data.get("skills", [])[:20],
        "experience": resume_data.get("experience", [])[:5],
        "education": resume_data.get("education", []),
        "projects": resume_data.get("projects", [])[:5],
        "summary": resume_data.get("summary", "")[:500],
    })

    user_prompt = f"Analyze this resume and provide improvement suggestions:\n\n{resume_summary}"

    if job_data:
        job_summary = json.dumps({
            "title": job_data.get("title"),
            "required_skills": job_data.get("required_skills", []),
            "description": job_data.get("description", "")[:500],
        })
        user_prompt += f"\n\nTarget job:\n{job_summary}"

    return await _call_openai(system_prompt, user_prompt, max_tokens=3000)


async def generate_interview_questions(
    resume_data: Dict[str, Any],
    job_data: Dict[str, Any],
    difficulty: str = "mid",
    categories: Optional[List[str]] = None,
    num_questions: int = 10,
) -> Optional[Dict[str, Any]]:
    """
    Generate interview questions tailored to a candidate and job.

    Args:
        resume_data: Parsed resume data.
        job_data: Job description data.
        difficulty: "junior", "mid", or "senior".
        categories: List of question categories to include.
        num_questions: Number of questions to generate.

    Returns:
        Dict with categorized interview questions.
    """
    if not categories:
        categories = ["coding", "system_design", "behavioral"]

    system_prompt = f"""You are an expert technical interviewer.
Generate {num_questions} interview questions for a {difficulty}-level candidate.
Categories to include: {', '.join(categories)}

Return JSON with:
- questions: array of {{
    category: string,
    difficulty: string,
    question: string,
    expected_answer: string (brief expected answer points),
    evaluation_rubric: string (how to evaluate the response),
    follow_up: string (optional follow-up question)
  }}"""

    resume_summary = json.dumps({
        "skills": resume_data.get("skills", [])[:15],
        "experience": [
            {"title": e.get("title"), "company": e.get("company")}
            for e in resume_data.get("experience", [])[:3]
        ],
        "projects": [p.get("name") for p in resume_data.get("projects", [])[:5]],
    })

    job_summary = json.dumps({
        "title": job_data.get("title"),
        "required_skills": job_data.get("required_skills", []),
        "responsibilities": job_data.get("responsibilities", "")[:500],
    })

    user_prompt = (
        f"Generate interview questions for this scenario:\n\n"
        f"Candidate Profile:\n{resume_summary}\n\n"
        f"Job Description:\n{job_summary}"
    )

    return await _call_openai(system_prompt, user_prompt, max_tokens=4000)


async def generate_skill_gap_roadmap(
    missing_skills: List[str],
    target_role: str,
) -> Optional[Dict[str, Any]]:
    """
    Generate a learning roadmap for missing skills.

    Args:
        missing_skills: List of skills the candidate is missing.
        target_role: The job title they're targeting.

    Returns:
        Dict with learning path for each skill.
    """
    system_prompt = """You are a career development advisor.
Create a learning roadmap for the missing skills.
Return JSON with:
- roadmap: array of {
    skill: string,
    importance: "critical" | "important" | "nice_to_have",
    estimated_time: string (e.g., "2-4 weeks"),
    resources: array of {name: string, type: "course" | "tutorial" | "book" | "project", url: string},
    milestones: array of string
  }
- priority_order: array of skill names in recommended learning order"""

    user_prompt = (
        f"Create a learning roadmap for a candidate targeting the role of '{target_role}'.\n"
        f"Missing skills: {', '.join(missing_skills)}"
    )

    return await _call_openai(system_prompt, user_prompt, max_tokens=3000)
