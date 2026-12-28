"""Find the main keywords of a job description and look for them in a resume."""

from collections import Counter
from dataclasses import dataclass, field

import pandas as pd

from modules.text_preprocessing import Word, get_word_groups

FOUND = "Found"
MISSING = "Missing"


@dataclass
class Keyword:
    """A word or two-word phrase, and how often it appears."""

    stems: tuple[str, ...]
    position: int  # order of first appearance
    total: int = 0  # every appearance in the text
    count: int = 0  # appearances used for ranking, without those inside a phrase
    is_name: bool = False
    spellings: Counter = field(default_factory=Counter)

    @property
    def label(self) -> str:
        """The most common spelling, for showing to the user."""
        return self.spellings.most_common(1)[0][0]


def extract_keywords(text: str, top_n: int = 10) -> list[Keyword]:
    """Return the most important keywords of a text.

    Keywords are ranked by how often they appear. On a tie, names such as
    "Python" come first, followed by whichever appears earlier in the text.
    """
    groups = get_word_groups(text)
    words = _count_terms(groups, size=1)
    phrases = _count_terms(groups, size=2)

    # Two neighbouring words are only a phrase if they are repeated, or if both
    # look like names, as in "Power BI".
    keywords = []
    for phrase in sorted(phrases.values(), key=_rank):
        parts = [words[(stem,)] for stem in phrase.stems]
        is_phrase = phrase.count > 1 or phrase.is_name
        if is_phrase and all(part.count >= phrase.count for part in parts):
            keywords.append(phrase)
            # Do not rank the same words again on their own.
            for part in parts:
                part.count -= phrase.count

    keywords.extend(word for word in words.values() if word.count > 0)
    return sorted(keywords, key=_rank)[:top_n]


def compare_keywords(job_text: str, resume_text: str, top_n: int = 10) -> pd.DataFrame:
    """Show how often each main job keyword appears in the job and the resume."""
    resume_groups = get_word_groups(resume_text)
    resume_terms = {
        **_count_terms(resume_groups, size=1),
        **_count_terms(resume_groups, size=2),
    }

    rows = []
    for keyword in extract_keywords(job_text, top_n):
        match = resume_terms.get(keyword.stems)
        rows.append(
            {
                "Keyword": keyword.label,
                "In job description": keyword.total,
                "In resume": match.total if match else 0,
                "Status": FOUND if match else MISSING,
            }
        )
    return pd.DataFrame(
        rows, columns=["Keyword", "In job description", "In resume", "Status"]
    )


def _rank(keyword: Keyword) -> tuple:
    """Sorting key: frequent first, then names, then earliest."""
    return -keyword.count, not keyword.is_name, keyword.position


def _count_terms(groups: list[list[Word]], size: int) -> dict[tuple, Keyword]:
    """Count every run of `size` neighbouring words."""
    terms = {}
    for group in groups:
        for start in range(len(group) - size + 1):
            run = group[start : start + size]
            stems = tuple(word.stem for word in run)
            term = terms.setdefault(stems, Keyword(stems, position=len(terms)))
            term.total += 1
            term.count += 1
            term.is_name = term.is_name or all(word.is_name for word in run)
            # Terms with a name keep their capitals. Others become lower case.
            spelling = " ".join(word.text for word in run)
            if not any(word.is_name for word in run):
                spelling = spelling.lower()
            term.spellings[spelling] += 1
    return terms
