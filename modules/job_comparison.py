"""Compare one resume with several job descriptions."""

import pandas as pd

from modules.similarity import calculate_match_score
from modules.skill_analyzer import (
    MATCHED,
    MISSING,
    Skills,
    calculate_coverage,
    compare_skills,
)

COLUMNS = [
    "Job title",
    "Match score",
    "Skill coverage",
    "Matched skills",
    "Missing skills",
]


def compare_jobs(
    resume_text: str, jobs: dict[str, str], skills: Skills
) -> pd.DataFrame:
    """Return one row for each job, with the highest match score first.

    `jobs` contains the job titles and their descriptions.
    """
    rows = []
    for title, description in jobs.items():
        table = compare_skills(resume_text, description, skills)
        rows.append(
            {
                "Job title": title,
                "Match score": calculate_match_score(resume_text, description),
                "Skill coverage": calculate_coverage(table),
                "Matched skills": int((table["Status"] == MATCHED).sum()),
                "Missing skills": int((table["Status"] == MISSING).sum()),
            }
        )
    comparison = pd.DataFrame(rows, columns=COLUMNS)
    return comparison.sort_values(
        ["Match score", "Skill coverage"], ascending=False, ignore_index=True
    )
