"""About page: project information and technology stack."""

import streamlit as st

st.title("About SmartCV")
st.write(
    "SmartCV is a Data Science portfolio project. It shows how classic, "
    "explainable NLP techniques can help job seekers compare their resume "
    "with a job description."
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

st.header("Privacy", divider="gray")
st.write(
    "All analysis runs locally in Python. SmartCV does not call external "
    "services and does not save your resume to disk."
)
