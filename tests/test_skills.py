"""Tests for the skills dictionary and the skill comparison."""

import pytest

from modules.charts import create_category_chart
from modules.skill_analyzer import (
    SkillsFileError,
    calculate_coverage,
    compare_skills,
    count_by_category,
    find_skills,
    load_skills,
)

SKILLS = load_skills()


def found(text: str) -> set[str]:
    return set(find_skills(text, SKILLS))


def test_every_skill_is_listed_once():
    names = [skill for category in SKILLS.values() for skill in category]
    assert len(names) == len(set(names))


def test_every_listed_term_can_be_found():
    for category in SKILLS.values():
        for skill, other_names in category.items():
            for term in [skill, *other_names]:
                assert skill in found(f"Used {term}, daily."), term


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("python and POSTGRES", {"Python", "PostgreSQL"}),
        ("problem-solving", {"Problem solving"}),
        ("machine\nlearning", {"Machine learning"}),
        ("building REST APIs", {"REST API"}),
        ("C, C++ and C#", {"C", "C++", "C#"}),
        ("C/C++", {"C", "C++"}),
        ("Analysis in R.", {"R"}),
        ("scikit learn", {"Scikit-learn"}),
    ],
)
def test_skills_are_found(text, expected):
    assert found(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "R&D department",
        "C-level managers",
        "We go to market and excel at it",
        "excellent digital results",
        "react quickly and spark ideas",
        "",
    ],
)
def test_everyday_words_are_not_skills(text):
    assert found(text) == set()


def test_short_name_is_not_found_inside_a_longer_one():
    assert found("JavaScript, MySQL, GitHub") == {"JavaScript", "MySQL", "GitHub"}


def test_compare_gives_status_and_coverage():
    table = compare_skills("Python, SQL, Docker", "Python, SQL, Git, Tableau", SKILLS)

    assert dict(zip(table["Skill"], table["Status"])) == {
        "Python": "Matched",
        "SQL": "Matched",
        "Tableau": "Missing",
        "Git": "Missing",
        "Docker": "Only in resume",
    }
    assert calculate_coverage(table) == 50


def test_no_job_skills_means_no_coverage():
    table = compare_skills("Python", "A friendly baker", SKILLS)
    assert calculate_coverage(table) is None
    assert calculate_coverage(compare_skills("", "", SKILLS)) is None


def test_category_counts_and_chart():
    table = compare_skills("Python, Docker", "Python, Java, SQL", SKILLS)
    counts = count_by_category(table)

    assert counts.loc["Programming"].tolist() == [1, 1]
    assert counts.loc["Databases"].tolist() == [0, 1]
    assert "Cloud and DevOps" not in counts.index
    assert [bar.name for bar in create_category_chart(counts).data] == [
        "Matched",
        "Missing",
    ]


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ('{"Tools": {"Git": [] "Jira": []}}', "mistake near line 1"),
        ('{"Tools": {"Git": "git"}}', "needs a list"),
        ('["Git"]', "needs a list"),
    ],
)
def test_mistakes_in_the_skills_file_are_explained(tmp_path, content, message):
    path = tmp_path / "skills.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(SkillsFileError, match=message):
        load_skills(path)


def test_missing_skills_file_is_explained(tmp_path):
    with pytest.raises(SkillsFileError, match="not found"):
        load_skills(tmp_path / "skills.json")
