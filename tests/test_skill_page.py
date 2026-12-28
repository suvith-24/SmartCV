"""Tests for the Skill Gap Analysis page."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

PAGE = Path(__file__).resolve().parent.parent / "pages" / "3_Skill_Gap_Analysis.py"


def open_page(resume: str = "", job: str = ""):
    page = AppTest.from_file(str(PAGE), default_timeout=120)
    page.session_state["resume_text"] = resume
    page.session_state["job_description"] = job
    page.run()
    assert not page.exception
    return page


def test_page_explains_what_to_do_without_a_resume():
    assert "Open Resume Analyzer" in open_page().info[0].value


def test_page_shows_coverage_and_counts():
    page = open_page("Python, Docker", "Python, SQL")

    assert {metric.label: metric.value for metric in page.metric} == {
        "Skill coverage": "50%",
        "Matched": "1",
        "Missing": "1",
        "Only in your resume": "1",
    }


def test_page_handles_a_job_without_known_skills():
    page = open_page("Python", "A friendly baker")
    assert page.metric[0].value == "Not available"
