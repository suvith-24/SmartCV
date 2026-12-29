"""Tests for the resume suggestions."""

import pytest

from modules.analysis import analyze
from modules.recommendations import IMPORTANT, OPTIONAL
from modules.skill_analyzer import load_skills

SKILLS = load_skills()
JOB = "Data Analyst with Python, SQL and Git. Python and SQL for sales dashboards."

GOOD_RESUME = f"""Summary
Data Analyst using Python and SQL for sales dashboards
Skills
Python, SQL, Git
Experience
Data Analyst, 2022 to 2025
Built dashboards for 30 users
Cut reporting time by 40%
Education
BSc Statistics
Projects
Python tool for sales data
Certifications
SQL course
{"Further detail about the work. " * 30}"""


def suggest(resume: str, job: str = JOB) -> dict:
    results = analyze(resume, job, SKILLS)
    return {item.title: item for item in results.recommendations}


def test_strong_resume_gets_no_suggestions():
    assert suggest(GOOD_RESUME) == {}


def test_missing_skill_is_only_suggested_if_genuine():
    advice = suggest(GOOD_RESUME.replace(", Git", ""))[
        "Add relevant skills that you genuinely have"
    ].advice
    assert "Git" in advice
    assert "Leave out the ones you do not know" in advice


def test_keywords_already_listed_as_skills_are_not_repeated():
    result = suggest(GOOD_RESUME.replace(", Git", "").replace("sales", "shop"))
    advice = result["Use relevant keywords naturally"].advice
    assert "sales" in advice
    assert "Git" not in advice


def test_summary_suggestion_only_uses_words_from_the_resume():
    resume = GOOD_RESUME.replace(
        "Data Analyst using Python and SQL for sales dashboards", "Friendly person"
    ).replace(", Git", "")
    advice = suggest(resume)["Match your summary to the job"].advice
    assert "Python" in advice
    assert "Git" not in advice


@pytest.mark.parametrize(
    ("first", "second", "is_suggested"),
    [
        ("Built dashboards", "Cut reporting time", True),
        ("Built dashboards for 30 users", "Cut reporting time", True),
        ("Since 03/2022", "Until 2025", True),
        ("Built dashboards for 30 users", "Saved 5 hours", False),
    ],
)
def test_dates_do_not_count_as_achievements(first, second, is_suggested):
    resume = GOOD_RESUME.replace("Built dashboards for 30 users", first)
    resume = resume.replace("Cut reporting time by 40%", second)
    assert ("Add measurable achievements" in suggest(resume)) == is_suggested


def test_weak_phrases_are_found():
    resume = GOOD_RESUME.replace("Built dashboards", "Responsible for dashboards")
    assert '"responsible for"' in suggest(resume)["Use stronger verbs"].advice


def test_unrelated_projects_are_noticed():
    resume = GOOD_RESUME.replace("Python tool for sales data", "Garden design")
    assert "Show how your projects relate to the job" in suggest(resume)


def test_missing_sections_are_suggested_and_important_ones_come_first():
    result = suggest("Python " * 200)
    assert result["Add a section called Education"].priority == IMPORTANT
    assert result["Add a section called Certifications"].priority == OPTIONAL

    priorities = [item.priority for item in result.values()]
    assert priorities == sorted(priorities, key=lambda name: name != IMPORTANT)


def test_very_short_and_very_long_resumes_are_noticed():
    assert "Add more detail" in suggest("Python developer")
    assert "Shorten your resume" in suggest("Python developer " * 600)


def test_job_without_skills_or_keywords_does_not_fail():
    assert suggest(GOOD_RESUME, "we are the") == {}
