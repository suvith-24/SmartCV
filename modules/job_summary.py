"""Shorten a job description to its most informative sentences."""

import re

from modules.keyword_extractor import extract_keywords
from modules.text_preprocessing import preprocess

MIN_SENTENCE_WORDS = 5


def summarize_job(job_text: str, max_sentences: int = 3) -> list[str]:
    """Return the sentences that contain the most important keywords.

    The sentences are copied from the job description and not rewritten, so the
    summary cannot contain anything that the job description does not say.
    """
    # Split at line breaks, and after punctuation that is followed by a space.
    sentences = []
    for part in re.split(r"\n|(?<=[.!?])\s+", job_text):
        sentence = re.sub(r"^[\s\-–•*]+", "", part).strip()
        if len(sentence.split()) >= MIN_SENTENCE_WORDS and sentence not in sentences:
            sentences.append(sentence)

    # A sentence earns more points for keywords that are used more often.
    points = {}
    for keyword in extract_keywords(job_text):
        for stem in keyword.stems:
            points[stem] = max(points.get(stem, 0), keyword.total)
    scores = [
        sum(points.get(stem, 0) for stem in set(preprocess(sentence)))
        for sentence in sentences
    ]

    best = sorted(range(len(sentences)), key=lambda i: -scores[i])[:max_sentences]
    # Show the chosen sentences in their original order.
    return [sentences[i] for i in sorted(best)]
