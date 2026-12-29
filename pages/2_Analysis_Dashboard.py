"""Analysis Dashboard page: all results for one resume and one job."""

import streamlit as st

from modules.charts import (
    create_category_chart,
    create_keyword_chart,
    create_score_ring,
)
from modules.recommendations import IMPORTANT, OPTIONAL
from modules.skill_analyzer import MATCHED, MISSING, SkillsFileError, load_skills
from modules.ui import get_job_name, get_saved_texts, make_badges, show_chart


def show_scores(results) -> None:
    """Show the two percentages and the main counts."""
    score_column, coverage_column, count_column = st.columns(3, gap="medium")

    with score_column.container(border=True, height="stretch"):
        st.subheader("Match score")
        show_chart(create_score_ring(results.match_score))
        st.caption("How similar the words in your resume and the job description are.")

    with coverage_column.container(border=True, height="stretch"):
        st.subheader("Skill coverage")
        if results.skill_coverage is None:
            st.info("No known skills were found in the job description.")
        else:
            show_chart(create_score_ring(results.skill_coverage))
            st.caption("The share of the job's skills that are also in your resume.")

    statuses = results.skills["Status"]
    keywords_found = (results.keywords["In resume"] > 0).sum()
    with count_column:
        left, right = st.columns(2)
        left.metric("Matched skills", int((statuses == MATCHED).sum()), border=True)
        right.metric("Missing skills", int((statuses == MISSING).sum()), border=True)
        st.metric(
            "Main keywords found",
            f"{keywords_found} of {len(results.keywords)}",
            border=True,
        )
        st.metric(
            "Resume sections found",
            f"{sum(results.sections.values())} of {len(results.sections)}",
            border=True,
        )


def show_score_explanation() -> None:
    """Explain what the match score means and how it is calculated."""
    st.info(
        "The match score is an estimate of text similarity, **not your chance of "
        "being hired**. Scores near 100% are not a realistic goal, because a resume "
        "and a job advert are written for different purposes. The score is most "
        "useful for comparing jobs, or versions of your resume."
    )
    with st.expander("How is the match score calculated?"):
        st.markdown(
            "1. Common words are removed and the rest are shortened, so "
            "*reports* and *reporting* match.\n"
            "2. **TF-IDF** gives each word a weight. Words used often in a text "
            "weigh more, and words that appear in both texts weigh less.\n"
            "3. **Cosine similarity** compares the two sets of weights. "
            "0% means no words in common. 100% means the same words in the "
            "same proportions."
        )


def show_keywords(results) -> None:
    """Show how often the main job keywords appear."""
    st.header("Main job keywords", divider="gray")
    if results.keywords.empty:
        st.info("No keywords were found. Use a more detailed job description.")
        return

    show_chart(create_keyword_chart(results.keywords))
    st.caption(
        "Bars show how often each keyword appears in the job description. "
        "Point to a bar to see how often it appears in your resume."
    )
    with st.expander("View as a table"):
        st.dataframe(results.keywords, hide_index=True, width="stretch")
        st.caption(
            "Keywords are ranked by how often they appear. For the ranking, a word "
            "inside a phrase, such as data in Data Analyst, counts only towards "
            "the phrase."
        )


def show_skills(results) -> None:
    """Show the job skills by category, and name each of them."""
    st.header("Job skills", divider="gray")
    if results.skill_categories.empty:
        st.info("No known skills were found in the job description.")
        return

    show_chart(create_category_chart(results.skill_categories))
    for status in (MATCHED, MISSING):
        names = results.skills.loc[results.skills["Status"] == status, "Skill"]
        st.markdown(f"**{status}:** {make_badges(names, status) or 'None'}")


def show_sections(results) -> None:
    """Show which common sections the resume contains."""
    st.header("Resume sections", divider="gray")
    sections = list(results.sections.items())
    # Use rows of three, so that the order also stays correct on a phone.
    for start in range(0, len(sections), 3):
        row = sections[start : start + 3]
        for column, (section, is_found) in zip(st.columns(3), row):
            status = MATCHED if is_found else MISSING
            label = "Found" if is_found else "Not found"
            with column.container(border=True):
                st.markdown(f"**{section}**  \n{make_badges([label], status)}")
    st.caption(
        "Sections are found by their headings. A section with an unusual heading "
        "may be shown as not found."
    )


def show_recommendations(results) -> None:
    """Show the suggestions, with the important ones first."""
    st.header("How to improve your resume", divider="gray")
    st.warning(
        "Only add skills, keywords and experience that you **genuinely have**. "
        "Never invent qualifications. If a skill is missing, it can be a good "
        "thing to learn next.",
        icon=":material/verified_user:",
    )
    if not results.recommendations:
        st.success("SmartCV has no suggestions for this resume and job.")

    for priority in (IMPORTANT, OPTIONAL):
        group = [item for item in results.recommendations if item.priority == priority]
        if group:
            st.subheader(priority)
        for item in group:
            with st.container(border=True):
                st.markdown(f"**{item.title}**  \n{item.advice}")


def show_download(report: bytes) -> None:
    """Offer the PDF report."""
    st.download_button(
        "Download PDF report",
        report,
        file_name="smartcv_report.pdf",
        mime="application/pdf",
        type="primary",
        icon=":material/download:",
    )


def main() -> None:
    st.title("Analysis Dashboard")
    resume_text, job_description = get_saved_texts()
    st.write(f"How your resume compares with {get_job_name()}.")

    try:
        skills = load_skills()
    except SkillsFileError as error:
        st.error(str(error))
        return

    with st.spinner("Analyzing your resume. The first time takes a little longer."):
        # NLTK and Scikit-learn are slow to load. Importing them here, not at the
        # top of the file, lets the page open quickly.
        from modules.analysis import analyze
        from modules.report_generator import create_report

        results = analyze(resume_text, job_description, skills)
        job_title = st.session_state.get("job_title", "")
        report = create_report(results, job_description, job_title)

    show_download(report)
    show_scores(results)
    show_score_explanation()

    keyword_column, skill_column = st.columns(2, gap="large")
    with keyword_column:
        show_keywords(results)
    with skill_column:
        show_skills(results)

    show_sections(results)
    show_recommendations(results)


main()
