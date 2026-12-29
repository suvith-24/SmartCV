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
    ("3. Review the results", "See your match score, skill gaps and suggestions."),
]

# Milestones finished so far. Update this number after each one.
COMPLETED_MILESTONE = 8

# (feature, what it does, milestone in which it is built)
FEATURES = [
    ("Resume upload", "Read text from PDF and DOCX files", 2),
    ("Keyword analysis", "Find the job's most important terms", 3),
    ("Match score", "Compare texts with TF-IDF and cosine similarity", 4),
    ("Skill gap analysis", "List matched, missing and extra skills", 5),
    ("Dashboard", "Explore the results in interactive charts", 6),
    ("Recommendations", "Get honest, practical resume suggestions", 7),
    ("PDF report and job comparison", "Export results and compare several jobs", 8),
]


def show_home() -> None:
    """Draw the Home page."""
    st.title("SmartCV")
    st.subheader("See how well your resume fits a job, and what to improve.")
    st.write(
        "SmartCV compares your resume with a job description using Natural "
        "Language Processing. Everything runs on your own computer: no API "
        "keys, no external datasets, and your resume is never sent anywhere."
    )

    st.header("How it works", divider="gray")
    for column, (title, description) in zip(st.columns(len(STEPS)), STEPS):
        with column.container(border=True, height="stretch"):
            st.markdown(f"**{title}**")
            st.write(description)

    st.header("Features", divider="gray")
    st.info(
        "SmartCV is being built in milestones. Planned features appear in "
        "the sidebar as they are finished."
    )
    st.table(
        [
            {
                "Feature": name,
                "What it does": description,
                "Status": "Available"
                if number <= COMPLETED_MILESTONE
                else f"Planned (milestone {number})",
            }
            for name, description, number in FEATURES
        ]
    )

    st.header("Good to know", divider="gray")
    st.write(
        "The match score is an estimate of **text similarity**. It is not "
        "the probability of being hired. Only add skills and experience to your "
        "resume that you genuinely have."
    )


def main() -> None:
    """Configure the app and show the page chosen in the sidebar."""
    st.set_page_config(page_title="SmartCV", page_icon=str(LOGO_PATH), layout="wide")
    st.logo(str(LOGO_PATH), size="large")

    # New pages are added to this list as each milestone is completed.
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
