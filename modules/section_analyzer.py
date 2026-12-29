"""Find out which common sections a resume contains."""

import re

# Headings that start each section, in lower case. Edit the lists to add more.
SECTION_HEADINGS = {
    "Professional Summary": [
        "summary", "professional summary", "career summary", "executive summary",
        "profile", "professional profile", "personal profile", "about", "about me",
        "objective", "career objective", "personal statement",
    ],
    "Skills": [
        "skills", "technical skills", "key skills", "core skills", "soft skills",
        "professional skills", "core competencies", "competencies", "expertise",
        "areas of expertise", "technologies", "tech stack", "skills summary",
    ],
    "Work Experience": [
        "experience", "work experience", "professional experience", "employment",
        "relevant experience", "employment history", "work history",
        "career history", "internships", "internship experience",
    ],
    "Education": [
        "education", "academic background", "educational background",
        "academic qualifications", "education history", "studies",
    ],
    "Projects": [
        "projects", "personal projects", "academic projects", "key projects",
        "selected projects", "project experience", "data science projects",
        "portfolio",
    ],
    "Certifications": [
        "certifications", "certification", "certificates", "licenses",
        "professional certifications", "courses", "training",
    ],
}  # fmt: skip

MAX_HEADING_WORDS = 6


def find_sections(resume_text: str) -> dict[str, bool]:
    """Return each common section, and whether the resume contains it."""
    headings = set()
    for line in resume_text.splitlines():
        headings.update(_get_possible_headings(line))
    return {
        section: any(name in headings for name in names)
        for section, names in SECTION_HEADINGS.items()
    }


def _get_possible_headings(line: str) -> list[str]:
    """Return the headings a line could contain, or nothing for normal text.

    A heading stands on its own line, as in "Education & Certifications", or
    comes before a colon, as in "Skills: Python, SQL".
    """
    heading = line.split(":")[0].lower()
    if len(heading.split()) > MAX_HEADING_WORDS:
        return []
    parts = re.split(r"&|/|,|\||\band\b", heading)
    # Remove symbols and numbers around the words, as in "1. Education".
    return [re.sub(r"[^a-z ]", "", part).strip() for part in parts]
