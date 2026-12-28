"""Measure how similar a resume is to a job description."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from modules.text_preprocessing import preprocess


def calculate_match_score(resume_text: str, job_text: str) -> float:
    """Return the text similarity as a percentage from 0 to 100.

    1. TF-IDF turns each text into a list of word weights. A word weighs more
       if it is frequent in that text, and less if it appears in both texts.
    2. Cosine similarity compares the two lists. It is 0 if the texts share no
       words, and 1 if they use the same words in the same proportions.

    This is an estimate of text similarity, not the chance of being hired.
    """
    # Without useful words there is nothing to compare.
    if not preprocess(resume_text) or not preprocess(job_text):
        return 0.0

    # sublinear_tf reduces the effect of repeating the same word many times.
    vectorizer = TfidfVectorizer(analyzer=preprocess, sublinear_tf=True)
    vectors = vectorizer.fit_transform([resume_text, job_text])
    similarity = cosine_similarity(vectors[0], vectors[1])[0, 0]
    return round(min(float(similarity), 1.0) * 100, 1)
