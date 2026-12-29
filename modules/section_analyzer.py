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


def split_sections(resume_text: str) -> dict[str, str]:
    """Return the text below each section heading found in the resume."""
    sections = {}
    current = []  # one heading can start two sections: "Education & Projects"
    for line in resume_text.splitlines():
        found = _get_sections_in_heading(line)
        if found:
            current = found
            # Keep text that follows the heading, as in "Skills: Python, SQL".
            line = line.partition(":")[2]
        for section in current:
            sections[section] = f"{sections.get(section, '')}\n{line}".strip()
    return sections


def find_sections(resume_text: str) -> dict[str, bool]:
    """Return each common section, and whether the resume contains it."""
    found = split_sections(resume_text)
    return {section: section in found for section in SECTION_HEADINGS}


def _get_sections_in_heading(line: str) -> list[str]:
    """Return the sections that a line starts, or nothing for normal text.

    A heading stands on its own line, as in "Education & Certifications", or
    comes before a colon, as in "Skills: Python, SQL".
    """
    heading = line.split(":")[0].lower()
    letters = heading.split()
    if len(letters) > 3 and all(len(letter) == 1 for letter in letters):
        return _get_sections_in_spaced_heading("".join(letters))
    if len(heading.split()) > MAX_HEADING_WORDS:
        return []

    parts = re.split(r"&|/|,|\||\band\b", heading)
    # Remove symbols and numbers around the words, as in "1. Education".
    names = [re.sub(r"[^a-z ]", "", part).strip() for part in parts]
    sections = [
        section
        for section, headings in SECTION_HEADINGS.items()
        if any(name in headings for name in names)
    ]
    # In a list such as "Python, training, SQL", one matching word is not enough.
    is_list = "," in heading or "|" in heading
    if is_list and len(sections) < len(names):
        return []
    return sections


def _get_sections_in_spaced_heading(heading: str) -> list[str]:
    """Return the section for a heading written like "S K I L L S"."""
    return [
        section
        for section, headings in SECTION_HEADINGS.items()
        if heading in [name.replace(" ", "") for name in headings]
    ]
