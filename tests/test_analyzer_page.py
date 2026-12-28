"""Tests for the Resume Analyzer page."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

# Loading NLTK and Scikit-learn for the first time can take a while.
TIMEOUT_SECONDS = 120
PAGE = Path(__file__).resolve().parent.parent / "pages" / "1_Resume_Analyzer.py"


@pytest.fixture
def page():
    return AppTest.from_file(str(PAGE), default_timeout=TIMEOUT_SECONDS).run()


def submit_pasted_text(page, resume: str, job: str):
    page.radio[0].set_value("Paste text").run()
    page.text_area[0].set_value(resume)
    page.text_area[1].set_value(job)
    return page.button[0].click().run()


def test_missing_inputs_show_errors(page):
    page.button[0].click().run()

    assert [error.value for error in page.error] == [
        "Add a readable resume.",
        "Paste a job description.",
    ]


def test_short_inputs_show_errors_and_are_not_saved(page):
    submit_pasted_text(page, "Python", "Analyst")

    assert len(page.error) == 2
    assert all("too short" in error.value for error in page.error)
    assert page.session_state["resume_text"] == ""


def test_keywords_are_compared_after_analyzing(page):
    submit_pasted_text(page, "python " * 40, "Python, Git, " * 15)

    table = page.dataframe[0].value
    assert dict(zip(table["Keyword"], table["Status"])) == {
        "Python": "Found",
        "Git": "Missing",
    }


def test_match_score_is_shown_after_analyzing(page):
    submit_pasted_text(page, "python " * 40, "python " * 25)

    assert not page.exception
    assert any("100% similar" in text.value for text in page.markdown)


def test_valid_inputs_are_saved(page):
    submit_pasted_text(page, "python " * 40, "analyst " * 25)

    assert not page.exception
    assert not page.error
    assert page.session_state["resume_text"].startswith("python")
    assert page.session_state["job_description"].startswith("analyst")
