"""Tests for finding resume sections."""

import pytest

from modules.section_analyzer import find_sections, split_sections


def found(text: str) -> list[str]:
    return [section for section, is_found in find_sections(text).items() if is_found]


def test_all_sections_are_found():
    text = """Alex Morgan
    PROFESSIONAL SUMMARY
    Technical Skills:
    Work Experience
    Education
    Projects
    Certifications"""
    assert len(found(text)) == 6


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("Skills: Python, SQL and Tableau", ["Skills"]),
        ("Education & Certifications", ["Education", "Certifications"]),
        ("1. Education", ["Education"]),
        ("— Projects —", ["Projects"]),
        ("About me", ["Professional Summary"]),
        ("W O R K E X P E R I E N C E", ["Work Experience"]),
    ],
)
def test_different_heading_styles_are_found(line, expected):
    assert found(line) == expected


@pytest.mark.parametrize(
    "line",
    [
        "",
        "Three years of experience in sales",
        "I have strong skills in Python",
        "Managed projects for the education department",
        "Python, training, SQL",
        "A B C D E",
    ],
)
def test_normal_sentences_are_not_headings(line):
    assert found(line) == []


def test_text_is_assigned_to_its_section():
    text = "Alex Morgan\nSkills: Python\nSQL\nEducation & Projects\nStatistics"
    assert split_sections(text) == {
        "Skills": "Python\nSQL",
        "Education": "Statistics",
        "Projects": "Statistics",
    }
