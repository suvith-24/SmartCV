"""Resume Analyzer page: add a resume and a job description."""

import pandas as pd
import streamlit as st

from modules.resume_parser import (
    MIN_JOB_WORDS,
    MIN_RESUME_WORDS,
    SUPPORTED_TYPES,
    ResumeError,
    clean_text,
    count_words,
    extract_text,
)

UPLOAD = "Upload a file"
PASTE = "Paste text"

# Streamlit forgets what was typed when the user opens another page.
# Values saved under these names stay available to every page.
saved = st.session_state
saved.setdefault("resume_text", "")
saved.setdefault("resume_source", "")
saved.setdefault("job_title", "")
saved.setdefault("job_description", "")


def get_uploaded_resume() -> tuple[str, str]:
    """Show the file uploader. Return the resume text and its source."""
    file = st.file_uploader(
        "Resume file",
        type=SUPPORTED_TYPES,
        help="PDF or DOCX, up to 10 MB. Scanned images cannot be read.",
    )
    if file is None:
        if saved.resume_text:
            st.info(
                f"Using your saved resume ({saved.resume_source}). "
                "Upload a file to replace it."
            )
        return saved.resume_text, saved.resume_source

    try:
        text = extract_text(file.name, file.getvalue())
    except ResumeError as error:
        st.error(str(error))
        return "", ""

    st.success(f"Read {count_words(text)} words from {file.name}.")
    with st.expander("Check the extracted text"):
        st.text(text)
    return text, file.name


def get_pasted_resume() -> tuple[str, str]:
    """Show a text box for the resume. Return its text and source."""
    text = st.text_area(
        "Resume text",
        value=saved.resume_text,
        height=300,
        placeholder="Paste your full resume here.",
    )
    return clean_text(text), "pasted text"


def find_problems(resume_text: str, job_description: str) -> list[str]:
    """Return a message for each input that is missing or too short."""
    problems = []
    if not resume_text:
        problems.append("Add a readable resume.")
    elif count_words(resume_text) < MIN_RESUME_WORDS:
        problems.append(
            f"Your resume is too short. Add at least {MIN_RESUME_WORDS} words."
        )
    if not job_description:
        problems.append("Paste a job description.")
    elif count_words(job_description) < MIN_JOB_WORDS:
        problems.append(
            "The job description is too short. "
            f"Add at least {MIN_JOB_WORDS} words."
        )
    return problems


def show_match_score(score: float, ring) -> None:
    """Show the text similarity and explain what it means."""
    st.header("Match score", divider="gray")
    ring_column, text_column = st.columns([1, 2], gap="large")
    ring_column.plotly_chart(
        ring, theme=None, width="stretch", config={"displayModeBar": False}
    )
    with text_column:
        st.write(f"Your resume and the job description are **{score:.0f}% similar**.")
        st.write(
            "This is an estimate of text similarity, **not your chance of being "
            "hired**. Scores near 100% are not a realistic goal, because a resume "
            "and a job advert are written for different purposes. The score is most "
            "useful for comparing jobs, or versions of your resume."
        )
        with st.expander("How is this calculated?"):
            st.markdown(
                "1. Common words are removed and the rest are shortened, so "
                "*reports* and *reporting* match.\n"
                "2. **TF-IDF** gives each word a weight. Words used often in a text "
                "weigh more, and words that appear in both texts weigh less.\n"
                "3. **Cosine similarity** compares the two sets of weights. "
                "0% means no words in common. 100% means the same words in the "
                "same proportions."
            )


def show_keywords(table: pd.DataFrame) -> None:
    """Show which main keywords of the job are in the resume."""
    st.header("Keyword analysis", divider="gray")
    if table.empty:
        st.info("No keywords were found. Paste a more detailed job description.")
        return

    missing = table.loc[table["In resume"] == 0, "Keyword"]
    job_name = f"the {saved.job_title} job" if saved.job_title else "this job"
    st.write(
        f"Your resume contains **{len(table) - len(missing)} of the {len(table)}** "
        f"main keywords for {job_name}."
    )
    if missing.empty:
        st.success("No main keywords are missing.")
    else:
        badges = " ".join(f":orange-badge[{keyword}]" for keyword in missing)
        st.markdown(f"**Missing keywords:** {badges}")

    st.dataframe(
        table.style.map(
            lambda status: "background-color: #FEF3C7; color: #92400E"
            if status == "Missing"
            else "background-color: #D1FAE5; color: #065F46",
            subset=["Status"],
        ),
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "Keywords are ranked by how often they appear in the job description. "
        "For the ranking, a word inside a phrase, such as data in Data Analyst, "
        "counts only towards the phrase. "
        "Different forms of a word, such as report and reporting, count as the "
        "same keyword. Only add a keyword if it describes something you have "
        "really done."
    )


st.title("Resume Analyzer")
st.write(
    "Add your resume and a job description. To try another job later, keep the "
    "same resume and replace only the job description."
)

resume_column, job_column = st.columns(2, gap="large")

with resume_column:
    st.header("Your resume", divider="gray")
    method = st.radio("How do you want to add it?", [UPLOAD, PASTE], horizontal=True)
    if method == UPLOAD:
        resume_text, resume_source = get_uploaded_resume()
    else:
        resume_text, resume_source = get_pasted_resume()

with job_column:
    st.header("Job description", divider="gray")
    job_title = st.text_input(
        "Job title (optional)", value=saved.job_title, placeholder="Data Analyst"
    )
    job_description = clean_text(
        st.text_area(
            "Job description text",
            value=saved.job_description,
            height=300,
            placeholder="Paste the full job description here.",
        )
    )

if st.button("Analyze", type="primary"):
    problems = find_problems(resume_text, job_description)
    if problems:
        for problem in problems:
            st.error(problem)
    else:
        saved.resume_text = resume_text
        saved.resume_source = resume_source
        saved.job_title = job_title.strip()
        saved.job_description = job_description
        st.success(
            f"Analyzed a resume of {count_words(resume_text)} words and a job "
            f"description of {count_words(job_description)} words. Open Skill Gap "
            "Analysis in the sidebar to compare the skills."
        )

if saved.resume_text and saved.job_description:
    with st.spinner("Analyzing your resume. The first time takes a little longer."):
        # NLTK and Scikit-learn are slow to load. Importing them here, not at the
        # top of the file, lets the page open quickly.
        from modules.charts import create_score_ring
        from modules.keyword_extractor import compare_keywords
        from modules.similarity import calculate_match_score

        score = calculate_match_score(saved.resume_text, saved.job_description)
        ring = create_score_ring(score)
        keywords = compare_keywords(saved.job_description, saved.resume_text)

    show_match_score(score, ring)
    show_keywords(keywords)
