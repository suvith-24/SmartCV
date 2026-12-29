"""Run every analysis step and collect the results in one place."""

from dataclasses import dataclass

import pandas as pd

from modules.keyword_extractor import compare_keywords
from modules.recommendations import Recommendation, generate_recommendations
from modules.section_analyzer import find_sections
from modules.similarity import calculate_match_score
from modules.skill_analyzer import (
    Skills,
    calculate_coverage,
    compare_skills,
    count_by_category,
)


@dataclass
class Analysis:
    """All results for one resume and one job description."""

    match_score: float
    skill_coverage: float | None  # None if the job mentions no known skills
    skills: pd.DataFrame
    skill_categories: pd.DataFrame
    keywords: pd.DataFrame
    sections: dict[str, bool]
    recommendations: list[Recommendation]


def analyze(resume_text: str, job_text: str, skills: Skills) -> Analysis:
    """Compare a resume with a job description."""
    skill_table = compare_skills(resume_text, job_text, skills)
    keywords = compare_keywords(job_text, resume_text)
    return Analysis(
        match_score=calculate_match_score(resume_text, job_text),
        skill_coverage=calculate_coverage(skill_table),
        skills=skill_table,
        skill_categories=count_by_category(skill_table),
        keywords=keywords,
        sections=find_sections(resume_text),
        recommendations=generate_recommendations(
            resume_text, job_text, skill_table, keywords
        ),
    )
