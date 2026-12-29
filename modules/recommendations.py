"""Suggest practical and honest ways to improve a resume.

Every suggestion comes from a simple rule below. No rule may tell users to
claim a skill, qualification or experience that they do not have.
"""

import re
from dataclasses import dataclass

import pandas as pd

from modules.keyword_extractor import compare_keywords
from modules.section_analyzer import SECTION_HEADINGS, split_sections
from modules.skill_analyzer import MISSING

IMPORTANT = "Start here"
OPTIONAL = "Also worth considering"

# These limits are rough guides. Change them if you prefer other values.
SHORT_RESUME_WORDS = 150
LONG_RESUME_WORDS = 1000
MIN_LINES_WITH_NUMBERS = 2
MIN_SUMMARY_KEYWORDS = 2

WEAK_PHRASES = [
    "responsible for", "worked on", "helped with", "duties included",
    "tasked with", "in charge of", "involved in",
]  # fmt: skip

# What to do if a section is missing: (priority, advice)
MISSING_SECTION_ADVICE = {
    "Professional Summary": (
        IMPORTANT,
        "Start with two or three sentences about your background, your main "
        "strengths and the kind of role you want.",
    ),
    "Skills": (
        IMPORTANT,
        "List the tools and methods you can use, grouped by type, so that they are "
        "easy to find.",
    ),
    "Work Experience": (
        IMPORTANT,
        "List your jobs with the newest first. Internships, part-time work and "
        "volunteering count too.",
    ),
    "Education": (
        IMPORTANT,
        "Add your degree or training, the school and the year. Relevant courses "
        "help if you have little work experience.",
    ),
    "Projects": (
        OPTIONAL,
        "Describe one to three projects that are relevant to this job. Say what you "
        "built, which tools you used and what the result was.",
    ),
    "Certifications": (
        OPTIONAL,
        "If you have completed relevant courses or certificates, list them with the "
        "provider and year. If not, you can leave this section out.",
    ),
}


@dataclass(frozen=True)
class Recommendation:
    """One suggestion for the user."""

    title: str
    advice: str
    priority: str  # IMPORTANT or OPTIONAL


def generate_recommendations(
    resume_text: str, job_text: str, skills: pd.DataFrame, keywords: pd.DataFrame
) -> list[Recommendation]:
    """Return suggestions for a resume, with the important ones first."""
    sections = split_sections(resume_text)
    suggestions = [
        *_check_skills_and_keywords(skills, keywords),
        *_check_summary(sections, job_text, keywords),
        *_check_experience(sections),
        *_check_projects(sections, job_text, keywords),
        *_check_missing_sections(sections),
        *_check_length(resume_text),
    ]
    return sorted(suggestions, key=lambda item: item.priority != IMPORTANT)


def _check_skills_and_keywords(
    skills: pd.DataFrame, keywords: pd.DataFrame
) -> list[Recommendation]:
    suggestions = []
    missing_skills = skills.loc[skills["Status"] == MISSING, "Skill"].tolist()
    if missing_skills:
        suggestions.append(
            Recommendation(
                "Add relevant skills that you genuinely have",
                f"The job mentions {_join(missing_skills)}. If you have used any of "
                "these, add them with an example. Leave out the ones you do not know.",
                IMPORTANT,
            )
        )

    # Do not repeat keywords that are already listed as skills.
    skill_names = {skill.lower() for skill in missing_skills}
    missing_keywords = [
        keyword
        for keyword in keywords.loc[keywords["In resume"] == 0, "Keyword"]
        if keyword.lower() not in skill_names
    ]
    if missing_keywords:
        suggestions.append(
            Recommendation(
                "Use relevant keywords naturally",
                "Not in your resume, but important in the job description: "
                f"{_join(missing_keywords)}. Where this truthfully describes your "
                "work, mention it in a normal sentence. Do not add a list of keywords "
                "without context.",
                OPTIONAL,
            )
        )
    return suggestions


def _check_summary(
    sections: dict[str, str], job_text: str, keywords: pd.DataFrame
) -> list[Recommendation]:
    if "Professional Summary" not in sections:
        return []  # handled by _check_missing_sections

    in_summary = _find_job_keywords(sections["Professional Summary"], job_text)
    in_resume = keywords.loc[keywords["In resume"] > 0, "Keyword"]
    # Only suggest words that the user already has elsewhere in the resume.
    unused = [keyword for keyword in in_resume if keyword not in in_summary]
    if len(in_summary) >= MIN_SUMMARY_KEYWORDS or not unused:
        return []
    return [
        Recommendation(
            "Match your summary to the job",
            "Your summary says little about what this job asks for. Your resume "
            f"already mentions {_join(unused[:5])}, so consider bringing the most "
            "relevant points into the summary.",
            IMPORTANT,
        )
    ]


def _check_experience(sections: dict[str, str]) -> list[Recommendation]:
    if "Work Experience" not in sections:
        return []

    suggestions = []
    experience = sections["Work Experience"]
    count = sum(_has_result_number(line) for line in experience.splitlines())
    if count < MIN_LINES_WITH_NUMBERS:
        finding = "No line" if count == 0 else "Only one line"
        suggestions.append(
            Recommendation(
                "Add measurable achievements",
                f"{finding} in your work experience contains a number, apart from "
                "dates. Where you know the real figures, show the size or result of "
                "your work, such as time saved, number of users or amount of data.",
                IMPORTANT,
            )
        )

    weak_phrases = [
        f'"{phrase}"' for phrase in WEAK_PHRASES if phrase in experience.lower()
    ]
    if weak_phrases:
        suggestions.append(
            Recommendation(
                "Use stronger verbs",
                f"Your work experience uses {_join(weak_phrases)}. Say what you did "
                "instead, with verbs such as built, analyzed, improved or organized.",
                OPTIONAL,
            )
        )
    return suggestions


def _check_projects(
    sections: dict[str, str], job_text: str, keywords: pd.DataFrame
) -> list[Recommendation]:
    if "Projects" not in sections or keywords.empty:
        return []
    if _find_job_keywords(sections["Projects"], job_text):
        return []
    return [
        Recommendation(
            "Show how your projects relate to the job",
            "Your projects do not mention any of the main keywords of this job. Name "
            "the tools and methods you really used, or choose a more relevant "
            "project if you have one.",
            OPTIONAL,
        )
    ]


def _check_missing_sections(sections: dict[str, str]) -> list[Recommendation]:
    suggestions = []
    for section in SECTION_HEADINGS:
        if section not in sections:
            priority, advice = MISSING_SECTION_ADVICE[section]
            title = f"Add a section called {section}"
            suggestions.append(Recommendation(title, advice, priority))
    return suggestions


def _check_length(resume_text: str) -> list[Recommendation]:
    word_count = len(resume_text.split())
    if word_count < SHORT_RESUME_WORDS:
        return [
            Recommendation(
                "Add more detail",
                f"Your resume has about {word_count} words, which is short. Describe "
                "what you did, how you did it and what the result was.",
                OPTIONAL,
            )
        ]
    if word_count > LONG_RESUME_WORDS:
        return [
            Recommendation(
                "Shorten your resume",
                f"Your resume has about {word_count} words, which is long. Keep the "
                "points that matter most for this job.",
                OPTIONAL,
            )
        ]
    return []


def _find_job_keywords(section_text: str, job_text: str) -> list[str]:
    """Return the main job keywords that appear in one resume section."""
    table = compare_keywords(job_text, section_text)
    return table.loc[table["In resume"] > 0, "Keyword"].tolist()


def _has_result_number(line: str) -> bool:
    """Check if a line contains a number that is not part of a date."""
    line = re.sub(r"\b\d{1,2}[/.](?:19|20)\d{2}\b", "", line)  # 03/2022
    line = re.sub(r"\b(?:19|20)\d{2}\b", "", line)  # 2022
    return re.search(r"\d", line) is not None


def _join(names: list[str]) -> str:
    """Join names into a readable list, such as "Git, SQL and Excel"."""
    if len(names) == 1:
        return names[0]
    return f"{', '.join(names[:-1])} and {names[-1]}"
