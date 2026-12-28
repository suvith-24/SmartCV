"""Find skills in a text and compare a resume with a job description.

Skills come from data/skills.json, which you can edit. Each category contains
skills, and each skill has a list of other ways to write it:

    "Databases": {"PostgreSQL": ["Postgres"]}
"""

import json
import re
from pathlib import Path

import pandas as pd

SKILLS_FILE = Path(__file__).resolve().parent.parent / "data" / "skills.json"

MATCHED = "Matched"
MISSING = "Missing"
RESUME_ONLY = "Only in resume"

# These names are also everyday words or letters, so capitals must match.
# For example, "Go" is a programming language but "go" is a verb.
CASE_SENSITIVE_TERMS = {
    "C", "R", "Go", "Excel", "Spark", "Swift", "Rust", "React", "Oracle", "Flask",
    "Ruby", "Angular", "SAS", "SAP",
}  # fmt: skip

Skills = dict[str, dict[str, list[str]]]


class SkillsFileError(Exception):
    """The skills dictionary is missing or not written correctly."""


def load_skills(path: Path = SKILLS_FILE) -> Skills:
    """Read the skills dictionary."""
    try:
        skills = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise SkillsFileError(f"The skills file {path.name} was not found.") from error
    except json.JSONDecodeError as error:
        raise SkillsFileError(
            f"{path.name} has a mistake near line {error.lineno}. "
            "Check for a missing comma, quotation mark or bracket."
        ) from error

    has_valid_layout = isinstance(skills, dict) and all(
        isinstance(category, dict)
        and all(isinstance(other_names, list) for other_names in category.values())
        for category in skills.values()
    )
    if not has_valid_layout:
        raise SkillsFileError(
            f'Every skill in {path.name} needs a list, such as "Python": [].'
        )
    return skills


def find_skills(text: str, skills: Skills) -> dict[str, str]:
    """Return the skills mentioned in a text, with the category of each."""
    return {
        skill: category
        for category, category_skills in skills.items()
        for skill, other_names in category_skills.items()
        if any(_contains(text, term) for term in [skill, *other_names])
    }


def compare_skills(resume_text: str, job_text: str, skills: Skills) -> pd.DataFrame:
    """List every skill found in either text, with its category and status."""
    in_resume = find_skills(resume_text, skills)
    in_job = find_skills(job_text, skills)

    rows = []
    for category, category_skills in skills.items():
        for skill in category_skills:
            if skill in in_job:
                status = MATCHED if skill in in_resume else MISSING
            elif skill in in_resume:
                status = RESUME_ONLY
            else:
                continue
            rows.append({"Skill": skill, "Category": category, "Status": status})
    return pd.DataFrame(rows, columns=["Skill", "Category", "Status"])


def calculate_coverage(table: pd.DataFrame) -> float | None:
    """Return the percentage of the job's skills that are in the resume.

    Returns None if no skills were found in the job description.
    """
    matched = (table["Status"] == MATCHED).sum()
    missing = (table["Status"] == MISSING).sum()
    if matched + missing == 0:
        return None
    return round(100 * float(matched / (matched + missing)), 1)


def count_by_category(table: pd.DataFrame) -> pd.DataFrame:
    """Count the matched and missing job skills in each category."""
    job_skills = table[table["Status"] != RESUME_ONLY]
    counts = pd.crosstab(job_skills["Category"], job_skills["Status"])
    counts = counts.reindex(columns=[MATCHED, MISSING], fill_value=0)
    # Keep the order of the skills file.
    return counts.reindex(job_skills["Category"].unique())


def _contains(text: str, term: str) -> bool:
    """Check if a term appears in a text as a whole word or phrase."""
    # A space in the term also matches a hyphen or a line break in the text.
    pattern = r"[\s-]+".join(re.escape(word) for word in re.split(r"[\s-]+", term))
    if len(term) > 3:
        pattern += "s?"  # also find plurals, such as "REST APIs"

    # The characters around the term must not belong to a longer name. This
    # keeps "Java" out of "JavaScript", "C" out of "C++" and "R" out of "R&D".
    before, after = r"(?<![\w&])", r"(?![\w+#&])"
    if len(term) == 1:
        before, after = r"(?<![\w&.'’-])", r"(?![\w+#&'’-])"

    flags = 0 if term in CASE_SENSITIVE_TERMS else re.IGNORECASE
    return re.search(before + pattern + after, text, flags) is not None
