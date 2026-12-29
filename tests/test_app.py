"""Smoke tests: check that each page opens without an error."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from modules.ui import escape_markdown

PROJECT_DIR = Path(__file__).resolve().parent.parent


def test_home_page_loads():
    app = AppTest.from_file(str(PROJECT_DIR / "app.py"), default_timeout=120).run()

    assert not app.exception
    assert app.title[0].value == "SmartCV"


def test_symbols_in_a_job_title_are_not_formatting():
    assert escape_markdown("C# *Lead* $80k") == r"C\# \*Lead\* \$80k"


def test_about_page_loads():
    page = PROJECT_DIR / "pages" / "5_About.py"
    app = AppTest.from_file(str(page), default_timeout=120).run()

    assert not app.exception
    assert app.title[0].value == "About SmartCV"
