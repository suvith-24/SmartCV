"""Tests for comparing several jobs."""

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from modules.job_comparison import compare_jobs
from modules.skill_analyzer import load_skills

PAGE = Path(__file__).resolve().parent.parent / "pages" / "4_Job_Comparison.py"
RESUME = "Python and SQL developer who builds dashboards"


@pytest.fixture
def page():
    page = AppTest.from_file(str(PAGE), default_timeout=120)
    page.session_state["resume_text"] = RESUME
    return page.run()


def add_job(page, title: str, description: str):
    page.text_input[0].set_value(title)
    page.text_area[0].set_value(description)
    next(button for button in page.button if button.label == "Add job").click()
    page.run()
    assert not page.exception
    return page


def test_jobs_are_sorted_by_match_score():
    jobs = {
        "Baker": "Bake bread and cakes",
        "Developer": "Python, SQL and Git developer",
    }
    table = compare_jobs(RESUME, jobs, load_skills())

    assert table["Job title"].tolist() == ["Developer", "Baker"]
    assert table["Matched skills"].tolist() == [2, 0]
    assert table["Missing skills"].tolist() == [1, 0]
    assert table["Skill coverage"][0] == pytest.approx(66.7)
    assert pd.isna(table["Skill coverage"][1])


def test_page_asks_for_a_resume_first():
    page = AppTest.from_file(str(PAGE), default_timeout=120).run()
    assert "Add your resume first" in page.info[0].value


def test_jobs_can_be_added_compared_and_removed(page):
    add_job(page, "Developer", "Python and SQL " * 10)
    assert page.text_area[0].value == ""  # ready for the next job
    add_job(page, "Baker", "Bake bread and cakes " * 6)

    assert page.dataframe[0].value["Job title"].tolist() == ["Developer", "Baker"]

    page.button(key="remove_Baker").click().run()
    assert page.dataframe[0].value["Job title"].tolist() == ["Developer"]


def test_problems_are_explained_and_the_text_is_kept(page):
    add_job(page, "", "Python and SQL " * 10)
    assert page.error[0].value == "Enter a job title."
    assert page.text_area[0].value.startswith("Python")

    add_job(page, "Developer", "Too short")
    assert "too short" in page.error[0].value

    add_job(page, "Developer", "Python and SQL " * 10)
    add_job(page, "Developer", "Python and SQL " * 10)
    assert "already added" in page.error[0].value


def test_analyzed_job_can_be_added_with_one_click(page):
    page.session_state["job_title"] = "Analyst"
    page.session_state["job_description"] = "Python and SQL " * 10
    page.run()
    page.button[0].click().run()

    assert page.session_state["comparison_jobs"].keys() == {"Analyst"}
