"""Tests for the Analysis Dashboard page."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

PAGE = Path(__file__).resolve().parent.parent / "pages" / "2_Analysis_Dashboard.py"


def open_page(resume: str = "", job: str = ""):
    # Loading NLTK and Scikit-learn for the first time can take a while.
    page = AppTest.from_file(str(PAGE), default_timeout=120)
    page.session_state["resume_text"] = resume
    page.session_state["job_description"] = job
    page.run()
    assert not page.exception
    return page


def test_page_explains_what_to_do_without_a_resume():
    page = open_page()
    assert "Open Resume Analyzer" in page.info[0].value
    assert len(page.metric) == 0


def test_page_shows_the_main_numbers():
    page = open_page("Skills\nPython, Docker\nEducation", "Python, Git, SQL. Python.")

    assert {metric.label: metric.value for metric in page.metric} == {
        "Matched skills": "1",
        "Missing skills": "2",
        "Main keywords found": "1 of 3",
        "Resume sections found": "2 of 6",
    }


def test_page_handles_a_job_without_skills_or_keywords():
    page = open_page("Python", "we are the")
    messages = [message.value for message in page.info]
    assert "No known skills were found in the job description." in messages
    assert any("No keywords were found" in message for message in messages)


def test_page_shows_suggestions_and_the_honesty_reminder():
    page = open_page("Skills\nPython", "Python and Git")

    assert "genuinely have" in page.warning[0].value
    text = " ".join(item.value for item in page.markdown)
    assert "Add relevant skills that you genuinely have" in text
    assert "Add a section called Education" in text
