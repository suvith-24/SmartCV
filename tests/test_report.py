"""Tests for the job summary and the PDF report."""

from datetime import date

import pymupdf
import pytest

from modules.analysis import analyze
from modules.job_summary import summarize_job
from modules.report_generator import create_report
from modules.skill_analyzer import load_skills

SKILLS = load_skills()
RESUME = "Skills\nPython and SQL\nExperience\nBuilt reports"
JOB = """We offer free coffee in the office every day.
- Build dashboards with Python and SQL for sales
Python and SQL are used by the whole sales team.
Short line"""


def read_report(resume: str, job: str, title: str = "") -> str:
    results = analyze(resume, job, SKILLS)
    data = create_report(results, job, title, created=date(2026, 1, 5))
    with pymupdf.open(stream=data, filetype="pdf") as document:
        text = " ".join(page.get_text() for page in document)
    return " ".join(text.split())


def test_summary_keeps_the_most_relevant_sentences_in_order():
    assert summarize_job(JOB, max_sentences=2) == [
        "Build dashboards with Python and SQL for sales",
        "Python and SQL are used by the whole sales team.",
    ]


def test_summary_of_an_empty_text_is_empty():
    assert summarize_job("") == []


def test_report_contains_every_part():
    text = read_report(RESUME, JOB + "\nGit is a plus", "Data Analyst")
    for part in [
        "Job: Data Analyst",
        "5 January 2026",
        "Match score",
        "not the chance of being hired",
        "Job description summary",
        "Matched skills (2)",
        "Missing skills (1)",
        "Main job keywords",
        "Resume sections",
        "How to improve your resume",
        "genuinely have",
        "Page 1",
    ]:
        assert part in text, part


def test_report_accepts_special_characters():
    job = JOB + "\nWork with <b>R&D</b> & \u6771\u4eac teams on Python and SQL sales"
    text = read_report(RESUME, job, "R&D <Lead> \u20ac")
    assert "R&D <Lead> \u20ac" in text


@pytest.mark.parametrize("job", ["we are the", JOB * 60])
def test_report_works_for_very_short_and_very_long_jobs(job):
    assert "SmartCV resume report" in read_report(RESUME, job)


def test_report_works_with_extreme_scores():
    assert "100%" in read_report(JOB, JOB)
    assert "0%" in read_report("Baker", JOB)
