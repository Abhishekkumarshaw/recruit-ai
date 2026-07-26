"""
Resume & JD Parser — NLP Pipeline

Handles:
- PDF text extraction (PyMuPDF)
- DOCX text extraction (python-docx)
- NLP-based entity extraction (spaCy)
- Structured data extraction (regex + heuristics)
- GPT-assisted extraction (optional, for complex fields)

This is the core AI parsing engine that converts unstructured
resume/JD text into structured JSON data.
"""

import io
import re
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# ─── Skill Taxonomy ────────────────────────────────────
# Common technical skills for matching/extraction
SKILL_TAXONOMY = {
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
    "rust", "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "perl",
    "dart", "lua", "haskell", "elixir", "clojure",
    # Frontend
    "react", "reactjs", "react.js", "angular", "vue", "vuejs", "vue.js",
    "next.js", "nextjs", "nuxt", "svelte", "html", "css", "sass", "scss",
    "tailwind", "tailwindcss", "bootstrap", "material ui", "chakra ui",
    "jquery", "webpack", "vite", "redux", "zustand",
    # Backend
    "node.js", "nodejs", "express", "fastapi", "django", "flask", "spring",
    "spring boot", ".net", "asp.net", "rails", "laravel", "gin", "fiber",
    "nest.js", "nestjs", "graphql", "rest api", "grpc",
    # Databases
    "postgresql", "postgres", "mysql", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "sqlite", "oracle", "sql server", "mariadb",
    "neo4j", "firebase", "supabase", "cockroachdb",
    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
    "terraform", "ansible", "jenkins", "github actions", "gitlab ci",
    "ci/cd", "nginx", "apache", "linux", "unix", "bash",
    # AI/ML
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
    "pandas", "numpy", "opencv", "transformers", "hugging face",
    "langchain", "llm", "gpt", "openai", "bert", "spacy",
    # Data
    "sql", "nosql", "data engineering", "etl", "apache spark", "hadoop",
    "airflow", "kafka", "rabbitmq", "data pipeline", "data warehouse",
    "snowflake", "bigquery", "redshift", "dbt", "tableau", "power bi",
    # Mobile
    "android", "ios", "react native", "flutter", "xamarin", "swiftui",
    # Tools
    "git", "github", "gitlab", "bitbucket", "jira", "confluence",
    "figma", "postman", "swagger", "vs code",
    # Concepts
    "microservices", "api design", "system design", "agile", "scrum",
    "tdd", "unit testing", "integration testing", "solid principles",
    "design patterns", "oop", "functional programming",
}


# ─── Text Extraction ───────────────────────────────────

async def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract text from a PDF file using PyMuPDF.

    Args:
        file_bytes: Raw PDF file bytes.

    Returns:
        Extracted text string.
    """
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text_parts = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")
            if text.strip():
                text_parts.append(text)

        doc.close()
        full_text = "\n".join(text_parts)

        if not full_text.strip():
            raise ValueError("No text could be extracted from the PDF")

        logger.info("parser.pdf_extracted", pages=len(text_parts), chars=len(full_text))
        return full_text

    except ImportError:
        raise RuntimeError("PyMuPDF (fitz) is required for PDF parsing")
    except Exception as e:
        logger.error("parser.pdf_extraction_failed", error=str(e))
        raise


async def extract_text_from_docx(file_bytes: bytes) -> str:
    """
    Extract text from a DOCX file using python-docx.

    Args:
        file_bytes: Raw DOCX file bytes.

    Returns:
        Extracted text string.
    """
    try:
        from docx import Document

        doc = Document(io.BytesIO(file_bytes))
        text_parts = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        # Also extract from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)

        full_text = "\n".join(text_parts)

        if not full_text.strip():
            raise ValueError("No text could be extracted from the DOCX file")

        logger.info("parser.docx_extracted", paragraphs=len(text_parts), chars=len(full_text))
        return full_text

    except ImportError:
        raise RuntimeError("python-docx is required for DOCX parsing")
    except Exception as e:
        logger.error("parser.docx_extraction_failed", error=str(e))
        raise


# ─── Resume Parsing ────────────────────────────────────

async def parse_resume_text(text: str) -> Dict[str, Any]:
    """
    Extract structured data from resume text using NLP.

    Combines regex patterns, spaCy NER, and heuristic rules
    to extract personal info, skills, experience, education, etc.

    Args:
        text: Raw resume text.

    Returns:
        Dictionary with all extracted fields.
    """
    result = {
        "name": None,
        "email": None,
        "phone": None,
        "location": None,
        "summary": None,
        "skills": [],
        "experience": [],
        "education": [],
        "projects": [],
        "certifications": [],
        "achievements": [],
        "languages": [],
        "github_url": None,
        "linkedin_url": None,
        "portfolio_url": None,
        "total_experience_years": None,
    }

    # Extract contact information
    result["email"] = _extract_email(text)
    result["phone"] = _extract_phone(text)
    result["github_url"] = _extract_github_url(text)
    result["linkedin_url"] = _extract_linkedin_url(text)
    result["portfolio_url"] = _extract_portfolio_url(text)

    # Use spaCy for NER
    try:
        nlp_data = await _spacy_extract(text)
        result["name"] = nlp_data.get("name") or _extract_name(text)
        result["location"] = nlp_data.get("location")
    except Exception as e:
        logger.warning("parser.spacy_failed", error=str(e))
        result["name"] = _extract_name(text)

    # Section-based extraction
    sections = _split_into_sections(text)

    result["summary"] = _extract_summary(sections, text)
    result["skills"] = _extract_skills(text, sections)
    result["experience"] = _extract_experience(sections)
    result["education"] = _extract_education(sections)
    result["projects"] = _extract_projects(sections)
    result["certifications"] = _extract_certifications(sections, text)
    result["achievements"] = _extract_achievements(sections)
    result["languages"] = _extract_languages(sections, text)
    result["total_experience_years"] = _calculate_total_experience(result["experience"])

    logger.info(
        "parser.resume_parsed",
        skills_found=len(result["skills"]),
        experience_entries=len(result["experience"]),
        education_entries=len(result["education"]),
    )

    return result


# ─── JD Parsing ────────────────────────────────────────

async def extract_jd_data(text: str) -> Dict[str, Any]:
    """
    Extract structured data from a job description.

    Args:
        text: Job description text.

    Returns:
        Dictionary with skills, responsibilities, qualifications.
    """
    result = {
        "skills": [],
        "responsibilities": [],
        "qualifications": [],
    }

    # Extract skills from text
    result["skills"] = _extract_skills_from_text(text)

    # Extract responsibilities (bullet points under "Responsibilities" section)
    sections = _split_into_sections(text)
    for key, content in sections.items():
        if any(word in key.lower() for word in ["responsibilit", "duties", "role", "what you"]):
            result["responsibilities"] = _extract_bullet_points(content)
        if any(word in key.lower() for word in ["qualificat", "require", "must have", "what we"]):
            result["qualifications"] = _extract_bullet_points(content)

    # If GPT is available, enhance extraction
    if settings.has_openai:
        try:
            from app.ai.openai_client import extract_jd_with_gpt
            gpt_data = await extract_jd_with_gpt(text)
            if gpt_data:
                # Merge GPT results with NLP results
                result["skills"] = list(set(result["skills"] + gpt_data.get("skills", [])))
                if gpt_data.get("responsibilities"):
                    result["responsibilities"] = gpt_data["responsibilities"]
                if gpt_data.get("qualifications"):
                    result["qualifications"] = gpt_data["qualifications"]
        except Exception as e:
            logger.warning("parser.gpt_jd_extraction_failed", error=str(e))

    return result


# ─── Private Helper Functions ──────────────────────────

def _extract_email(text: str) -> Optional[str]:
    """Extract email address from text."""
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else None


def _extract_phone(text: str) -> Optional[str]:
    """Extract phone number from text."""
    patterns = [
        r'(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # US
        r'\+?\d{1,3}[-.\s]?\d{3,5}[-.\s]?\d{4,}',  # International
        r'\+\d{10,13}',  # Simple international
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0).strip()
    return None


def _extract_github_url(text: str) -> Optional[str]:
    """Extract GitHub profile URL."""
    pattern = r'(?:https?://)?(?:www\.)?github\.com/[\w-]+'
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        url = match.group(0)
        return url if url.startswith("http") else f"https://{url}"
    return None


def _extract_linkedin_url(text: str) -> Optional[str]:
    """Extract LinkedIn profile URL."""
    pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+'
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        url = match.group(0)
        return url if url.startswith("http") else f"https://{url}"
    return None


def _extract_portfolio_url(text: str) -> Optional[str]:
    """Extract portfolio/website URL (not GitHub or LinkedIn)."""
    pattern = r'https?://(?!(?:www\.)?(?:github|linkedin)\.com)[\w.-]+\.[a-z]{2,}(?:/[\w.-]*)*'
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(0) if match else None


def _extract_name(text: str) -> Optional[str]:
    """Extract name from the first few lines (heuristic)."""
    lines = text.strip().split("\n")
    for line in lines[:5]:
        line = line.strip()
        if not line or "@" in line or re.match(r'[\d()+\-.]', line):
            continue
        # A name is likely a short line at the top without special characters
        if len(line) < 60 and re.match(r'^[A-Z][a-zA-Z\s.\'-]+$', line):
            return line.strip()
    return None


async def _spacy_extract(text: str) -> Dict[str, Any]:
    """Use spaCy NER to extract entities."""
    import spacy

    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        logger.warning("parser.spacy_model_not_found", message="Downloading en_core_web_sm")
        from spacy.cli import download
        download("en_core_web_sm")
        nlp = spacy.load("en_core_web_sm")

    # Process only the first portion for personal info
    doc = nlp(text[:2000])

    result = {"name": None, "location": None}

    persons = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
    if persons:
        result["name"] = persons[0]

    locations = [ent.text for ent in doc.ents if ent.label_ in ("GPE", "LOC")]
    if locations:
        result["location"] = locations[0]

    return result


def _split_into_sections(text: str) -> Dict[str, str]:
    """
    Split resume text into labeled sections.

    Detects common section headers and splits text accordingly.
    """
    section_patterns = [
        r'(?i)^(?:professional\s+)?summary',
        r'(?i)^(?:work\s+)?experience',
        r'(?i)^employment\s+history',
        r'(?i)^education',
        r'(?i)^(?:technical\s+)?skills',
        r'(?i)^(?:core\s+)?competencies',
        r'(?i)^projects?',
        r'(?i)^certifications?',
        r'(?i)^(?:awards?|achievements?|honors?)',
        r'(?i)^languages?',
        r'(?i)^(?:interests?|hobbies?)',
        r'(?i)^references?',
        r'(?i)^objective',
        r'(?i)^profile',
        r'(?i)^publications?',
        r'(?i)^volunteer',
    ]

    combined_pattern = "|".join(f"({p})" for p in section_patterns)
    lines = text.split("\n")
    sections = {}
    current_header = "header"
    current_content = []

    for line in lines:
        stripped = line.strip()
        if stripped and re.match(combined_pattern, stripped):
            # Save previous section
            if current_content:
                sections[current_header] = "\n".join(current_content)
            current_header = stripped.lower().strip(":").strip()
            current_content = []
        else:
            current_content.append(line)

    # Save last section
    if current_content:
        sections[current_header] = "\n".join(current_content)

    return sections


def _extract_summary(sections: Dict[str, str], full_text: str) -> Optional[str]:
    """Extract professional summary."""
    for key in ["summary", "professional summary", "profile", "objective", "about"]:
        if key in sections:
            summary = sections[key].strip()
            if len(summary) > 20:
                return summary[:1000]  # Cap at 1000 chars
    return None


def _extract_skills(text: str, sections: Dict[str, str]) -> List[str]:
    """Extract skills using taxonomy matching and section parsing."""
    found_skills = set()

    # Match against taxonomy
    text_lower = text.lower()
    for skill in SKILL_TAXONOMY:
        # Use word boundary matching
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill.title() if len(skill) > 3 else skill.upper())

    # Also extract from skills section if present
    for key in sections:
        if any(word in key for word in ["skill", "competenc", "technolog", "tools"]):
            section_text = sections[key]
            # Extract comma/pipe/bullet-separated skills
            items = re.split(r'[,|•●◦▪▸►\n]', section_text)
            for item in items:
                item = item.strip().strip("-").strip("•").strip()
                if 2 <= len(item) <= 50 and not item.startswith(("http", "www")):
                    found_skills.add(item)

    return sorted(list(found_skills))


def _extract_skills_from_text(text: str) -> List[str]:
    """Extract skills from any text (used for JD parsing)."""
    found_skills = set()
    text_lower = text.lower()
    for skill in SKILL_TAXONOMY:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill.title() if len(skill) > 3 else skill.upper())
    return sorted(list(found_skills))


def _extract_experience(sections: Dict[str, str]) -> List[Dict[str, Any]]:
    """Extract work experience entries."""
    experiences = []

    for key in sections:
        if any(word in key for word in ["experience", "employment", "work history"]):
            text = sections[key]
            entries = _split_experience_entries(text)
            for entry in entries:
                exp = _parse_experience_entry(entry)
                if exp and (exp.get("company") or exp.get("title")):
                    experiences.append(exp)

    return experiences


def _split_experience_entries(text: str) -> List[str]:
    """Split experience section into individual entries."""
    # Split on patterns that look like new job entries
    # (lines with dates, or lines that are all caps / bold-like)
    lines = text.split("\n")
    entries = []
    current_entry = []

    date_pattern = r'(?:\d{4}|present|current|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)'

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if current_entry:
                entries.append("\n".join(current_entry))
                current_entry = []
            continue

        # Check if this line starts a new entry (has a date or looks like a title)
        has_date = bool(re.search(date_pattern, stripped, re.IGNORECASE))
        is_title_like = (
            len(stripped) < 100 and
            not stripped.startswith(("•", "-", "●", "*")) and
            has_date
        )

        if is_title_like and current_entry:
            entries.append("\n".join(current_entry))
            current_entry = [stripped]
        else:
            current_entry.append(stripped)

    if current_entry:
        entries.append("\n".join(current_entry))

    return entries


def _parse_experience_entry(text: str) -> Dict[str, Any]:
    """Parse a single experience entry into structured data."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not lines:
        return {}

    entry = {
        "company": None,
        "title": None,
        "location": None,
        "start_date": None,
        "end_date": None,
        "duration_months": None,
        "description": None,
        "technologies": [],
    }

    # First non-bullet line is likely the title/company
    for i, line in enumerate(lines):
        if not line.startswith(("•", "-", "●", "*")):
            if i == 0:
                # Try to split "Title at Company" or "Title | Company"
                for sep in [" at ", " - ", " | ", " @ "]:
                    if sep in line:
                        parts = line.split(sep, 1)
                        entry["title"] = parts[0].strip()
                        entry["company"] = parts[1].strip()
                        break
                if not entry["title"]:
                    entry["title"] = line
            elif i == 1 and not entry["company"]:
                entry["company"] = line
            break

    # Extract dates
    date_pattern = r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4})\s*[-–—to]+\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4}|[Pp]resent|[Cc]urrent)'
    date_match = re.search(date_pattern, text)
    if date_match:
        entry["start_date"] = date_match.group(1).strip()
        entry["end_date"] = date_match.group(2).strip()

    # Extract bullet point descriptions
    bullets = [l.lstrip("•-●* ") for l in lines if l.startswith(("•", "-", "●", "*"))]
    if bullets:
        entry["description"] = "\n".join(bullets)

    return entry


def _extract_education(sections: Dict[str, str]) -> List[Dict[str, Any]]:
    """Extract education entries."""
    education = []

    for key in sections:
        if "education" in key or "academic" in key:
            text = sections[key]
            lines = [l.strip() for l in text.split("\n") if l.strip()]

            current_entry = {}
            for line in lines:
                # Look for degree patterns
                degree_match = re.search(
                    r'(Bachelor|Master|PhD|Doctor|B\.?S\.?|M\.?S\.?|B\.?A\.?|M\.?A\.?|B\.?Tech|M\.?Tech|MBA|Associate)',
                    line, re.IGNORECASE
                )
                if degree_match:
                    if current_entry and current_entry.get("degree"):
                        education.append(current_entry)
                        current_entry = {}
                    current_entry["degree"] = line

                    # Try to extract field of study
                    field_match = re.search(r'(?:in|of)\s+(.+?)(?:\s*[-,|]|\s*$)', line, re.IGNORECASE)
                    if field_match:
                        current_entry["field_of_study"] = field_match.group(1).strip()

                # Look for institution names (lines without degree keywords)
                elif not degree_match and len(line) < 100:
                    if "institution" not in current_entry:
                        current_entry["institution"] = line

                # Look for years
                year_match = re.findall(r'\b(19|20)\d{2}\b', line)
                if year_match:
                    years = sorted([int(y) for y in year_match])
                    if len(years) >= 2:
                        current_entry["start_year"] = years[0]
                        current_entry["end_year"] = years[-1]
                    elif len(years) == 1:
                        current_entry["end_year"] = years[0]

            if current_entry:
                education.append(current_entry)

    return education


def _extract_projects(sections: Dict[str, str]) -> List[Dict[str, Any]]:
    """Extract project entries."""
    projects = []

    for key in sections:
        if "project" in key:
            text = sections[key]
            lines = [l.strip() for l in text.split("\n") if l.strip()]

            current_project: Dict[str, Any] = {}
            for line in lines:
                if not line.startswith(("•", "-", "●", "*")) and len(line) < 100:
                    if current_project and current_project.get("name"):
                        projects.append(current_project)
                    current_project = {"name": line, "description": "", "technologies": [], "url": None}
                elif line.startswith(("•", "-", "●", "*")):
                    desc = line.lstrip("•-●* ")
                    if current_project:
                        if current_project.get("description"):
                            current_project["description"] += f" {desc}"
                        else:
                            current_project["description"] = desc

                # Extract URLs from project lines
                url_match = re.search(r'https?://\S+', line)
                if url_match and current_project:
                    current_project["url"] = url_match.group(0)

            if current_project and current_project.get("name"):
                projects.append(current_project)

    return projects


def _extract_certifications(sections: Dict[str, str], full_text: str) -> List[Dict[str, Any]]:
    """Extract certifications."""
    certs = []

    for key in sections:
        if "certif" in key:
            text = sections[key]
            lines = [l.strip() for l in text.split("\n") if l.strip()]
            for line in lines:
                line = line.lstrip("•-●* ")
                if len(line) > 3:
                    cert: Dict[str, Any] = {"name": line, "issuer": None, "year": None}
                    year_match = re.search(r'\b(20\d{2})\b', line)
                    if year_match:
                        cert["year"] = int(year_match.group(1))
                    certs.append(cert)

    return certs


def _extract_achievements(sections: Dict[str, str]) -> List[str]:
    """Extract achievements/awards."""
    achievements = []

    for key in sections:
        if any(word in key for word in ["achiev", "award", "honor"]):
            text = sections[key]
            lines = [l.strip().lstrip("•-●* ") for l in text.split("\n") if l.strip()]
            achievements.extend([l for l in lines if len(l) > 5])

    return achievements


def _extract_languages(sections: Dict[str, str], full_text: str) -> List[str]:
    """Extract spoken languages."""
    languages = []

    for key in sections:
        if "language" in key:
            text = sections[key]
            items = re.split(r'[,|•●\n]', text)
            for item in items:
                item = item.strip().lstrip("•-● ")
                # Remove proficiency levels
                item = re.sub(r'\s*[-–(].*$', '', item).strip()
                if 2 <= len(item) <= 30:
                    languages.append(item)

    return languages


def _extract_bullet_points(text: str) -> List[str]:
    """Extract bullet point items from text."""
    lines = text.split("\n")
    bullets = []
    for line in lines:
        stripped = line.strip()
        if stripped and (stripped.startswith(("•", "-", "●", "*", "▪", "►")) or re.match(r'^\d+[.)]\s', stripped)):
            item = re.sub(r'^[\s•\-●*▪►\d.)]+', '', stripped).strip()
            if len(item) > 5:
                bullets.append(item)
    return bullets


def _calculate_total_experience(experiences: List[Dict[str, Any]]) -> Optional[float]:
    """Calculate total years of experience from experience entries."""
    if not experiences:
        return None

    total_months = 0
    for exp in experiences:
        start = exp.get("start_date", "")
        end = exp.get("end_date", "")

        # Extract years
        start_year_match = re.search(r'(20|19)\d{2}', str(start))
        end_year_match = re.search(r'(20|19)\d{2}', str(end))

        if start_year_match:
            start_year = int(start_year_match.group(0))
            if end_year_match:
                end_year = int(end_year_match.group(0))
            elif str(end).lower() in ("present", "current", ""):
                from datetime import datetime
                end_year = datetime.now().year
            else:
                continue

            months = max(0, (end_year - start_year) * 12)
            total_months += months

    return round(total_months / 12, 1) if total_months > 0 else None
