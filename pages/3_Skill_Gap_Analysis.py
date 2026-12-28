"""Skill Gap Analysis page: explore matched, missing and extra skills."""

import pandas as pd
import streamlit as st

from modules.charts import create_category_chart
from modules.skill_analyzer import (
    MATCHED,
    MISSING,
    RESUME_ONLY,
    Skills,
    SkillsFileError,
    calculate_coverage,
    compare_skills,
    count_by_category,
    load_skills,
)

# (status, heading, explanation, badge color, icon)
SKILL_GROUPS = [
    (
        MATCHED,
        "Matched",
        "In the job description and your resume",
        "green",
        ":material/check:",
    ),
    (
        MISSING,
        "Missing",
        "In the job description, but not in your resume",
        "orange",
        ":material/close:",
    ),
    (
        RESUME_ONLY,
        "Only in your resume",
        "Not mentioned in the job description",
        "gray",
        ":material/add:",
    ),
]


def show_summary(table: pd.DataFrame) -> None:
    """Show the skill coverage and the number of skills in each group."""
    coverage = calculate_coverage(table)
    counts = table["Status"].value_counts()

    columns = st.columns(4)
    columns[0].metric(
        "Skill coverage",
        "Not available" if coverage is None else f"{coverage:.0f}%",
        border=True,
        help="The share of the job's skills that are also in your resume.",
    )
    for column, (status, heading, *_) in zip(columns[1:], SKILL_GROUPS):
        column.metric(heading, int(counts.get(status, 0)), border=True)

    if coverage is None:
        st.info(
            "No known skills were found in the job description. "
            "You can add skills to the file data/skills.json."
        )
    else:
        st.caption(
            "Skill coverage only looks at the skills in the list. The match score "
            "on the Resume Analyzer page compares all words."
        )


def show_skill_lists(table: pd.DataFrame) -> None:
    """List the skills of each group, sorted by category."""
    st.header("Skills in detail", divider="gray")
    columns = st.columns(len(SKILL_GROUPS), gap="medium")
    for column, group in zip(columns, SKILL_GROUPS):
        status, heading, explanation, color, icon = group
        with column.container(border=True, height="stretch"):
            st.subheader(heading)
            st.caption(explanation)
            skills = table[table["Status"] == status]
            if skills.empty:
                st.write("None")
            for category, rows in skills.groupby("Category", sort=False):
                badges = " ".join(
                    f":{color}-badge[{icon} {skill}]" for skill in rows["Skill"]
                )
                st.markdown(f"**{category}**  \n{badges}")

    if (table["Status"] == MISSING).any():
        st.info(
            "Do you have a missing skill? Add it to your resume with an example of "
            "how you used it. If you do not have it, treat it as something to "
            "learn. Never list a skill you do not have."
        )


def show_dictionary(skills: Skills) -> None:
    """Show every skill that SmartCV can recognise."""
    with st.expander("Which skills can SmartCV find?"):
        st.write(
            "SmartCV looks for the skills below. To add your own, edit the file "
            "data/skills.json and reload this page."
        )
        for category, category_skills in skills.items():
            st.markdown(f"**{category}:** {', '.join(category_skills)}")


def main() -> None:
    st.title("Skill Gap Analysis")

    resume_text = st.session_state.get("resume_text", "")
    job_description = st.session_state.get("job_description", "")
    if not resume_text or not job_description:
        st.info(
            "Nothing to show yet. Open Resume Analyzer in the sidebar, add your "
            "resume and a job description, then select Analyze."
        )
        return

    try:
        skills = load_skills()
    except SkillsFileError as error:
        st.error(str(error))
        return

    job_title = st.session_state.get("job_title")
    job_name = f"the **{job_title}** job" if job_title else "this job"
    st.write(f"How the skills in your resume compare with {job_name}.")

    table = compare_skills(resume_text, job_description, skills)
    show_summary(table)

    counts = count_by_category(table)
    if not counts.empty:
        st.header("Job skills by category", divider="gray")
        st.plotly_chart(
            create_category_chart(counts),
            theme=None,
            width="stretch",
            config={"displayModeBar": False},
        )

    show_skill_lists(table)
    show_dictionary(skills)


main()
