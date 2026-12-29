"""Tests for text preprocessing and keyword extraction."""

import pytest

from modules.keyword_extractor import compare_keywords, extract_keywords
from modules.text_preprocessing import get_word_groups, preprocess


def labels(text: str, top_n: int = 10) -> list[str]:
    return [keyword.label for keyword in extract_keywords(text, top_n)]


def test_stop_words_and_numbers_are_removed():
    assert preprocess("We are looking for 5 years of Python experience") == ["python"]


def test_related_words_share_a_stem():
    assert preprocess("report reports reporting") == ["report"] * 3


def test_technical_names_stay_in_one_piece():
    words = [w.text for g in get_word_groups("C++, C#, .NET, Node.js and R") for w in g]
    assert words == ["C++", "C#", ".NET", "Node.js", "R"]


def test_groups_split_at_punctuation_and_stop_words():
    groups = get_word_groups("Python, machine learning and statistics")
    assert [[w.text for w in g] for g in groups] == [
        ["Python"],
        ["machine", "learning"],
        ["statistics"],
    ]


def test_frequent_words_come_first():
    assert labels("testing cloud testing")[0] == "testing"


def test_names_win_a_tie():
    assert labels("Build dashboards with Python")[0] == "Python"


def test_name_pairs_become_one_keyword():
    assert labels("dashboards in Power BI") == ["Power BI", "dashboards"]


def test_phrase_keeps_its_capitals():
    assert labels("Data Analyst\nWork as a Data Analyst") == ["Data Analyst"]


def test_repeated_phrase_is_not_counted_twice():
    keywords = extract_keywords("machine learning models, machine learning")
    assert [(k.label, k.count) for k in keywords] == [
        ("machine learning", 2),
        ("models", 1),
    ]


def test_number_of_keywords_is_limited():
    text = (
        "alpha, bravo, charlie, delta, echo, foxtrot, golf, hotel, india, juliet, kilo"
    )
    assert len(extract_keywords(text)) == 10


def test_compare_reports_counts_and_status():
    table = compare_keywords(
        "Dashboards in SQL. SQL and Git.", "Built a dashboard with SQL"
    )
    rows = {row["Keyword"]: row for row in table.to_dict("records")}

    assert rows["SQL"]["In job description"] == 2
    assert rows["SQL"]["Status"] == "Found"
    assert rows["dashboards"]["Status"] == "Found"
    assert rows["Git"]["In resume"] == 0
    assert rows["Git"]["Status"] == "Missing"


def test_compare_counts_every_use_of_a_word():
    text = "data analyst, data analyst, data"
    table = compare_keywords(text, text)
    assert dict(zip(table["Keyword"], table["In job description"])) == {
        "data analyst": 2,
        "data": 3,
    }
    assert table["In job description"].tolist() == table["In resume"].tolist()


def test_short_word_does_not_match_inside_a_longer_word():
    table = compare_keywords("Java", "JavaScript")
    assert table["Status"].tolist() == ["Missing"]


@pytest.mark.parametrize("text", ["", "we are the", "2024 !!!"])
def test_text_without_keywords_gives_an_empty_table(text):
    assert compare_keywords(text, "Python").empty


def test_addresses_and_salaries_are_not_keywords():
    text = "Use Python for $80k: https://www.example.com/a or me@example.com"
    assert labels(text) == ["Python"]
