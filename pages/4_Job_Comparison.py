"""Job Comparison page: compare one resume with several jobs."""

import pandas as pd
import streamlit as st

from modules.resume_parser import MIN_JOB_WORDS, clean_text, count_words
from modules.skill_analyzer import SkillsFileError, load_skills
from modules.ui import escape_markdown, get_saved_resume

saved = st.session_state
# Job titles and their descriptions. Every title can be used once.
saved.setdefault("comparison_jobs", {})
# A new number gives the text boxes new names, which empties them.
saved.setdefault("comparison_form_number", 0)


def find_problem(title: str, description: str) -> str | None:
    """Return a message if a job cannot be added."""
    if not title:
        return "Enter a job title."
    if title in saved.comparison_jobs:
        return "You already added a job with this title. Use a different title."
    if count_words(description) < MIN_JOB_WORDS:
        return f"The job description is too short. Add at least {MIN_JOB_WORDS} words."
    return None


def show_job_form() -> None:
    """Let the user add a job."""
    st.header("Add a job", divider="gray")

    # Offer the job from the Resume Analyzer page, so it need not be pasted again.
    description = saved.get("job_description", "")
    if description and description not in saved.comparison_jobs.values():
        title = saved.get("job_title") or "Analyzed job"
        if title not in saved.comparison_jobs and st.button(
            f"Add {escape_markdown(title)} from Resume Analyzer", icon=":material/add:"
        ):
            saved.comparison_jobs[title] = description
            st.rerun()

    number = saved.comparison_form_number
    title = st.text_input(
        "Job title", key=f"title_{number}", placeholder="Data Analyst at Example Ltd"
    ).strip()
    description = clean_text(
        st.text_area(
            "Job description",
            key=f"description_{number}",
            height=200,
            placeholder="Paste the full job description here.",
        )
    )
    if st.button("Add job", type="primary"):
        problem = find_problem(title, description)
        if problem:
            st.error(problem)
        else:
            saved.comparison_jobs[title] = description
            saved.comparison_form_number += 1
            st.rerun()


def show_comparison(table: pd.DataFrame) -> None:
    """Show all jobs in a table, with the best match first."""
    st.header("Comparison", divider="gray")
    if len(table) == 1:
        st.info("Add another job to compare them.")
    else:
        best_job = escape_markdown(table["Job title"][0])
        st.write(f"The text of your resume is most similar to **{best_job}**.")

    percentage = {"min_value": 0, "max_value": 100, "format": "%.0f%%"}
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Match score": st.column_config.ProgressColumn(**percentage),
            "Skill coverage": st.column_config.ProgressColumn(**percentage),
        },
    )
    if table["Skill coverage"].isna().any():
        st.caption("Skill coverage is empty if a job mentions no known skills.")
    st.caption(
        "The match score is an estimate of text similarity, not your chance of being "
        "hired. Also consider what matters to you, such as the tasks, the location "
        "and the salary."
    )


def show_job_list() -> None:
    """List the added jobs, with a button to remove each of them."""
    st.header("Your jobs", divider="gray")
    for title in list(saved.comparison_jobs):
        with st.expander(escape_markdown(title)):
            st.text(saved.comparison_jobs[title])
            if st.button("Remove", key=f"remove_{title}", icon=":material/delete:"):
                del saved.comparison_jobs[title]
                st.rerun()


def main() -> None:
    st.title("Job Comparison")
    st.write("Compare your resume with several jobs to see which ones fit best.")
    resume_text = get_saved_resume()

    try:
        skills = load_skills()
    except SkillsFileError as error:
        st.error(str(error))
        return

    if saved.comparison_jobs:
        with st.spinner("Comparing the jobs. The first time takes a little longer."):
            # Slow to load, so not imported at the top of the file.
            from modules.job_comparison import compare_jobs

            table = compare_jobs(resume_text, saved.comparison_jobs, skills)
        show_comparison(table)

    show_job_form()
    if saved.comparison_jobs:
        show_job_list()


main()
