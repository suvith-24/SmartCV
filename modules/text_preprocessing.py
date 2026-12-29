"""Turn raw text into clean words that can be counted and compared."""

import re
from dataclasses import dataclass

from nltk.stem import PorterStemmer
from nltk.tokenize import RegexpTokenizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

# Words that appear in most job adverts but say little about the job itself.
# Edit this list to change which words are ignored.
JOB_ADVERT_WORDS = {
    "ability", "able", "advantage", "applicant", "applicants", "apply", "benefits",
    "bonus", "candidate", "candidates", "closely", "company", "day", "degree",
    "desirable", "don", "duties", "e.g", "environment", "equivalent", "essential",
    "etc", "excellent", "experience", "experienced", "familiar", "familiarity",
    "full-time", "good", "great", "growing", "help", "hiring", "ideal", "ideally",
    "important", "including", "job", "jobs", "join", "key", "knowledge", "like",
    "looking", "minimum", "month", "months", "need", "needed", "new", "nice", "offer",
    "opportunity",
    "part", "plus", "position", "preferred", "proficiency", "proficient", "proven",
    "provide", "qualification", "qualifications", "related", "relevant", "require",
    "required", "requirement", "requirements", "responsibilities", "responsibility",
    "responsible", "role", "salary", "seeking", "skill", "skilled", "skills",
    "similar", "solid", "strong", "success", "successful", "support", "supporting",
    "supports", "team", "teams", "time",
    "understanding", "use", "used", "using", "want", "work", "working", "year",
    "years",
}  # fmt: skip

# Scikit-learn treats "system" as a stop word, but it matters in technical jobs.
STOP_WORDS = (ENGLISH_STOP_WORDS - {"system"}) | JOB_ADVERT_WORDS

# One-letter words are ignored, except for these programming languages.
ONE_LETTER_WORDS = {"c", "r"}

# Finds words, and keeps names such as C++, C#, .NET and Node.js in one piece.
_TOKENIZER = RegexpTokenizer(r"\.NET\b|[A-Za-z]+\.js\b|[^\W_]+(?:\+\+|#)?")
_STEMMER = PorterStemmer()

# A sentence ends at a line break, a colon, or punctuation followed by a space.
_SENTENCE_END = re.compile(r"[\n:•]|[.!?](?=\s|$)")
# These characters separate items inside a sentence, as in "Python, SQL".
_SEPARATOR = re.compile(r"[,;()\[\]/|&–—]|\s-\s")


# Web and email addresses say nothing about the job or the person's skills.
_ADDRESS = re.compile(r"\S+@\S+|(?:https?://|www\.)\S+", re.IGNORECASE)


@dataclass(frozen=True)
class Word:
    """One useful word from a text."""

    text: str  # as written, for example "Dashboards"
    stem: str  # shortened form used for comparing, for example "dashboard"
    is_name: bool  # True if it looks like a name, for example "Python" or "SQL"


def get_word_groups(text: str) -> list[list[Word]]:
    """Return the useful words of a text, grouped by which stand side by side.

    A new group starts at punctuation and wherever a stop word was removed.
    For "Python and machine learning" the groups are [Python] and
    [machine, learning], so "machine learning" can be recognised as a phrase.
    """
    text = _ADDRESS.sub(" ", text)
    text = text.replace("R&D", "research development")
    text = re.sub(r"['’]\w+", "", text)  # "company's" becomes "company"

    groups = []
    for sentence in _SENTENCE_END.split(text):
        is_first_word = True
        for part in _SEPARATOR.split(sentence):
            group = []
            for token in _TOKENIZER.tokenize(part):
                if _is_useful(token):
                    group.append(_make_word(token, is_first_word))
                elif group:
                    groups.append(group)
                    group = []
                is_first_word = False
            if group:
                groups.append(group)
    return groups


def preprocess(text: str) -> list[str]:
    """Return the stems of all useful words, in order."""
    return [word.stem for group in get_word_groups(text) for word in group]


def _is_useful(token: str) -> bool:
    """Reject stop words, numbers such as "2024" or "80k", and single letters."""
    word = token.lower()
    if word in STOP_WORDS or word[0].isdigit():
        return False
    return len(word) > 1 or word in ONE_LETTER_WORDS


def _make_word(token: str, is_first_word: bool) -> Word:
    # The first word of a sentence always has a capital letter, so there it
    # only counts as a name if it has more capitals, as in "SQL".
    capitals = sum(char.isupper() for char in token)
    is_name = capitals > 1 or (token[0].isupper() and not is_first_word)
    return Word(token, _STEMMER.stem(token.lower()), is_name)
