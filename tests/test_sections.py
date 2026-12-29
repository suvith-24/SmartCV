"""Tests for finding resume sections."""

import pytest

from modules.section_analyzer import find_sections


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
    ],
)
def test_normal_sentences_are_not_headings(line):
    assert found(line) == []
