"""About page: project information and technology stack."""

import streamlit as st

REPOSITORY_URL = "https://github.com/suvith-24/SmartCV"

st.title("About SmartCV")
st.write(
    "SmartCV is a Data Science portfolio project. It shows how classic, "
    "explainable NLP techniques can help job seekers compare their resume "
    "with a job description."
)
st.link_button("View the code on GitHub", REPOSITORY_URL, icon=":material/code:")

st.header("How the results are calculated", divider="gray")
st.table(
    [
        {
            "Result": "Match score",
            "Method": "TF-IDF word weights, compared with cosine similarity",
        },
        {
            "Result": "Skill coverage",
            "Method": "Matched skills divided by all skills found in the job",
        },
        {
            "Result": "Main keywords",
            "Method": "The terms that appear most often in the job description",
        },
        {
            "Result": "Resume sections",
            "Method": "Common headings, such as Education or Projects",
        },
        {
            "Result": "Suggestions",
            "Method": "Simple rules based on all the results above",
        },
    ]
)

st.header("Technology stack", divider="gray")
st.table(
    [
        {"Library": "Streamlit", "Used for": "Web interface"},
        {"Library": "Pandas and NumPy", "Used for": "Data handling"},
        {"Library": "NLTK", "Used for": "Splitting text into words and stemming"},
        {"Library": "Scikit-learn", "Used for": "TF-IDF and cosine similarity"},
        {"Library": "Plotly", "Used for": "Interactive charts"},
        {"Library": "PyMuPDF and python-docx", "Used for": "Reading resumes"},
        {"Library": "ReportLab", "Used for": "PDF report export"},
    ]
)

st.header("Limits", divider="gray")
st.markdown(
    "- SmartCV compares words. It does not understand meaning or judge quality.\n"
    "- It only finds skills that are in its skills list, which you can extend.\n"
    "- It is designed for English texts and cannot read scanned documents."
)

st.header("Privacy", divider="gray")
st.write(
    "All analysis runs locally in Python. SmartCV does not send your resume to any "
    "service and does not save it to disk. Your texts are gone when you close or "
    "reload the app."
)
