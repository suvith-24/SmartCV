"""Small display helpers shared by the pages."""

import re

import streamlit as st

# (badge color, icon) for each skill status
BADGE_STYLES = {
    "Matched": ("green", ":material/check:"),
    "Missing": ("orange", ":material/close:"),
    "Only in resume": ("gray", ":material/add:"),
}


def get_saved_texts() -> tuple[str, str]:
    """Return the saved resume and job description.

    If one of them is missing, explain what to do and stop the page.
    """
    resume_text = st.session_state.get("resume_text", "")
    job_description = st.session_state.get("job_description", "")
    if not resume_text or not job_description:
        st.info(
            "Nothing to show yet. Open Resume Analyzer in the sidebar, add your "
            "resume and a job description, then select Analyze."
        )
        st.stop()
    return resume_text, job_description


def get_saved_resume() -> str:
    """Return the saved resume, or explain what to do and stop the page."""
    resume_text = st.session_state.get("resume_text", "")
    if not resume_text:
        st.info(
            "Add your resume first. Open Resume Analyzer in the sidebar, add your "
            "resume and a job description, then select Analyze."
        )
        st.stop()
    return resume_text


def escape_markdown(text: str) -> str:
    """Show symbols such as * and $ as they are, not as formatting."""
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|~$:<>&])", r"\\\1", text)


def get_job_name() -> str:
    """Return the job's name for use in a sentence."""
    job_title = st.session_state.get("job_title")
    return f"the **{escape_markdown(job_title)}** job" if job_title else "this job"


def make_badges(names, status: str) -> str:
    """Return Markdown that shows each name as a colored badge."""
    color, icon = BADGE_STYLES[status]
    return " ".join(f":{color}-badge[{icon} {name}]" for name in names)


def show_chart(figure) -> None:
    """Show a Plotly chart in SmartCV's own style, without the toolbar."""
    st.plotly_chart(
        figure, theme=None, width="stretch", config={"displayModeBar": False}
    )
