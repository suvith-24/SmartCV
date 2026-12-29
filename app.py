"""SmartCV: entry point, sidebar navigation and Home page.

Run with:  streamlit run app.py
"""

from pathlib import Path

import streamlit as st

LOGO_PATH = Path(__file__).parent / "assets" / "logo.png"

# (title, description) for each step shown on the Home page.
STEPS = [
    ("1. Add your resume", "Upload a PDF or DOCX file, or paste the text."),
    ("2. Paste a job description", "Copy it from any job advert you like."),
    ("3. Review the results", "See your scores, skill gaps and suggestions."),
]

# (icon, title, description) for each feature shown on the Home page.
FEATURES = [
    (
        "speed",
        "Match score",
        "See how similar your resume and the job description are.",
    ),
    (
        "checklist",
        "Skill gaps",
        "Find matched and missing skills, sorted by category.",
    ),
    (
        "key",
        "Keywords",
        "Check whether your resume uses the job's main terms.",
    ),
    (
        "lightbulb",
        "Suggestions",
        "Get practical ideas that never ask you to invent anything.",
    ),
    (
        "compare_arrows",
        "Job comparison",
        "Compare your resume with several jobs in one table.",
    ),
    (
        "picture_as_pdf",
        "PDF report",
        "Download your results to read or print later.",
    ),
]


def show_home() -> None:
    """Draw the Home page."""
    st.title("SmartCV")
    st.subheader("See how well your resume fits a job, and what to improve.")
    st.write(
        "SmartCV compares your resume with a job description using Natural "
        "Language Processing. Everything runs on your own computer, so your resume "
        "is never sent anywhere."
    )
    if st.button("Analyze my resume", type="primary", icon=":material/description:"):
        st.switch_page("pages/1_Resume_Analyzer.py")

    st.header("How it works", divider="gray")
    columns = st.columns(len(STEPS))
    for column, (title, description) in zip(columns, STEPS):
        with column.container(border=True, height="stretch"):
            st.markdown(f"**{title}**  \n{description}")

    st.header("What you get", divider="gray")
    # Use rows of three, so that the order also stays correct on a phone.
    for start in range(0, len(FEATURES), 3):
        row = FEATURES[start : start + 3]
        for column, (icon, title, description) in zip(st.columns(3), row):
            with column.container(border=True, height="stretch"):
                st.markdown(f":material/{icon}: **{title}**  \n{description}")

    st.header("Good to know", divider="gray")
    st.write(
        "The match score is an estimate of **text similarity**. It is not the "
        "probability of being hired. Only add skills and experience to your resume "
        "that you genuinely have."
    )


def main() -> None:
    """Configure the app and show the page chosen in the sidebar."""
    st.set_page_config(page_title="SmartCV", page_icon=str(LOGO_PATH), layout="wide")
    st.logo(str(LOGO_PATH), size="large")

    page = st.navigation(
        [
            st.Page(show_home, title="Home", icon=":material/home:", default=True),
            st.Page(
                "pages/1_Resume_Analyzer.py",
                title="Resume Analyzer",
                icon=":material/description:",
            ),
            st.Page(
                "pages/2_Analysis_Dashboard.py",
                title="Analysis Dashboard",
                icon=":material/dashboard:",
            ),
            st.Page(
                "pages/3_Skill_Gap_Analysis.py",
                title="Skill Gap Analysis",
                icon=":material/checklist:",
            ),
            st.Page(
                "pages/4_Job_Comparison.py",
                title="Job Comparison",
                icon=":material/compare_arrows:",
            ),
            st.Page("pages/5_About.py", title="About", icon=":material/info:"),
        ]
    )
    page.run()


main()
