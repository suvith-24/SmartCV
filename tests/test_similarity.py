"""Tests for the match score."""

import pytest

from modules.charts import create_score_ring
from modules.similarity import calculate_match_score

JOB = "Data analyst with Python, SQL and Tableau to build sales dashboards"


def test_identical_texts_score_100():
    assert calculate_match_score(JOB, JOB) == 100


def test_unrelated_texts_score_0():
    assert calculate_match_score("Pastry chef baking bread", JOB) == 0


def test_relevant_resume_scores_higher_than_a_less_relevant_one():
    relevant = calculate_match_score("Analyst using Python, SQL and Tableau", JOB)
    less_relevant = calculate_match_score("Sales assistant in a clothes shop", JOB)
    assert 0 < less_relevant < relevant < 100


def test_different_word_forms_match():
    assert calculate_match_score("dashboard", "dashboards") == 100


def test_order_of_the_texts_does_not_matter():
    resume = "Python developer with SQL"
    assert calculate_match_score(resume, JOB) == calculate_match_score(JOB, resume)


@pytest.mark.parametrize("text", ["", "the and of", "2024 !!!"])
def test_text_without_useful_words_scores_0(text):
    assert calculate_match_score(text, JOB) == 0
    assert calculate_match_score(JOB, text) == 0


@pytest.mark.parametrize("score", [0, 42.4, 100])
def test_score_ring_shows_the_score(score):
    figure = create_score_ring(score)
    assert list(figure.data[0]["values"]) == [score, 100 - score]
    assert f"{score:.0f}%" in figure.layout.annotations[0].text
