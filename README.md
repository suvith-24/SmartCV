# SmartCV – AI-Powered Resume & Job Description Analyzer

SmartCV is a local web application that compares a resume with a job description using Natural Language Processing (NLP) and Machine Learning techniques.

> **Status: in development.** Milestones 1 to 8 of 9 are complete. All planned features work. Final design improvements, testing and documentation follow in milestone 9.

![SmartCV home page](screenshots/home.png)

## Contents

- [Description](#description)
- [Problem statement](#problem-statement)
- [Objectives](#objectives)
- [Features](#features)
- [Technologies](#technologies)
- [How it works](#how-it-works)
- [NLP techniques](#nlp-techniques)
- [Architecture](#architecture)
- [Folder structure](#folder-structure)
- [Installation](#installation)
- [Running the application](#running-the-application)
- [Example usage](#example-usage)
- [Screenshots](#screenshots)
- [Results and key capabilities](#results-and-key-capabilities)
- [Limitations](#limitations)
- [Future improvements](#future-improvements)
- [Author and contributions](#author-and-contributions)

## Description

A user provides a resume and a job description. SmartCV estimates how similar the two texts are, shows which skills and keywords are missing, and suggests practical improvements. All processing happens on the user's computer. No API keys, paid services or external datasets are needed.

## Problem statement

Job seekers often send the same resume to many employers without knowing how well it reflects each job description. Comparing the two by hand is slow, and it is easy to overlook a relevant skill or keyword.

## Objectives

- Estimate how relevant a resume is to a particular job.
- Identify matched and missing skills.
- Find important keywords that the resume does not mention.
- Give practical and honest suggestions for improvement.
- Keep every calculation simple enough to explain.

## Features

| Feature | Milestone | Status |
| --- | :---: | --- |
| Project setup, Home page and About page | 1 | Done |
| Resume upload (PDF, DOCX or pasted text) and job description input | 2 | Done |
| Text preprocessing and keyword analysis | 3 | Done |
| Match score with TF-IDF and cosine similarity | 4 | Done |
| Skill gap analysis and skill coverage | 5 | Done |
| Interactive dashboard and resume section detection | 6 | Done |
| Section suggestions and resume recommendations | 7 | Done |
| PDF report and multiple job comparison | 8 | Done |
| Final design, testing and documentation | 9 | Planned |

## Technologies

| Area | Libraries |
| --- | --- |
| Interface | Streamlit |
| Data handling | Pandas, NumPy |
| NLP and Machine Learning | NLTK, Scikit-learn |
| Charts | Plotly |
| Document reading | PyMuPDF, python-docx |
| Report export | ReportLab |
| Testing | pytest |

## How it works

1. Extract the text from the resume and check that both texts are long enough.
2. Clean the resume and job description text.
3. Find the top 10 keywords of the job description and count them in the resume.
4. Convert both texts to TF-IDF vectors and measure their cosine similarity.
5. Look for skills from an editable skills dictionary in both texts.
6. Check which common resume sections are present.
7. Present the scores, charts and suggestions.

## NLP techniques

- **Tokenization:** splitting text into words with NLTK. Names such as C++, C#, .NET and Node.js stay in one piece.
- **Stop word removal:** ignoring common words such as "the", and typical job advert words such as "candidate". You can edit the list in `modules/text_preprocessing.py`.
- **Stemming:** reducing related words to a common form with NLTK's Porter stemmer. For example, "report" and "reporting" both become "report".
- **Keyword extraction:** ranking terms by how often they appear. If two terms are tied, names such as Python come first. Two neighbouring words count as a phrase if they are repeated, or if both are written like names, as in "Power BI".
- **TF-IDF:** turning each text into word weights with Scikit-learn. A word used often in a text weighs more, and a word that appears in both texts weighs less.
- **Cosine similarity:** comparing the two sets of weights. The result is 0% if the texts share no words, and 100% if they use the same words in the same proportions.
- **Rule-based skill matching:** finding skills from a dictionary with regular expressions. Only whole names match, so "Java" is not found in "JavaScript". Capitals must match for names that are also everyday words, such as Go and Excel.
- **Skill coverage:** the number of matched skills divided by the number of skills in the job description.
- **Section detection:** finding resume sections by their headings, using an editable list in `modules/section_analyzer.py`.
- **Rule-based suggestions:** each suggestion comes from a simple rule in `modules/recommendations.py`. For example, one rule looks for work experience without any numbers apart from dates.
- **Extractive summary:** the PDF report quotes the three sentences of the job description that contain the most important keywords. Nothing is rewritten.

SmartCV only uses NLTK tools that work without downloading additional language data.

## Architecture

```mermaid
flowchart LR
    A[Resume] --> C[Text extraction]
    C --> D[Preprocessing]
    B[Job description] --> D
    D --> E[Similarity score]
    D --> F[Keyword analysis]
    D --> G[Skill analysis]
    C --> I[Section detection]
    E --> H[Dashboard and PDF report]
    I --> H
    F --> H
    G --> H
```

## Folder structure

```text
SmartCV/
├── app.py               Entry point, navigation and Home page
├── requirements.txt     Python packages
├── pytest.ini           Test settings
├── .streamlit/          Theme and app settings
├── data/                Editable skills dictionary (skills.json)
├── modules/             Analysis code (parsing, NLP, scoring, skills, suggestions, charts and report)
├── pages/               One file for each app page
├── assets/              Logo
├── screenshots/         Screenshots of the running app
└── tests/               Automated tests
```

## Installation

You need [Python 3.12](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads).

```powershell
git clone https://github.com/suvith-24/SmartCV.git
cd SmartCV
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS or Linux, create and activate the environment with:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

## Running the application

```powershell
streamlit run app.py
```

The app opens at <http://localhost:8501>. Press `Ctrl+C` in the terminal to stop it.

The first analysis after starting the app takes longer, because the NLP libraries have to load. If you edit a file in `modules/`, restart the app to see the change.

To run the tests:

```powershell
python -m pytest
```

## Example usage

1. Open **Resume Analyzer** in the sidebar.
2. Upload a PDF or DOCX resume, or choose **Paste text**.
3. Open **Check the extracted text** to confirm that the file was read correctly.
4. Paste a job description and select **Analyze**.
5. Review the **Analysis Dashboard**, which opens automatically. Point to a chart to see details.
6. Read **How to improve your resume** at the bottom of the dashboard. Only follow suggestions that are true for you.
7. Open **Skill Gap Analysis** to explore the matched, missing and resume-only skills by category.
8. Select **Download PDF report** at the top of the dashboard to save the results.
9. Open **Job Comparison** to compare the same resume with several jobs.

Your resume and jobs are kept until you close or reload the app.

### Adding your own skills

Open `data/skills.json` and add a skill to a category. The list after each skill holds other ways to write it:

```json
"Databases": {
  "PostgreSQL": ["Postgres"],
  "MariaDB": []
}
```

Save the file and reload the page. If the file contains a mistake, the app tells you what to check.

## Screenshots

All screenshots are taken from the running application. More are added as each page is completed.

The resume shown belongs to a fictional person.

### Home

![Home page](screenshots/home.png)

### Resume Analyzer

![Resume Analyzer page with an uploaded resume and a job description](screenshots/resume_upload.png)

### Analysis Dashboard

![Analysis Dashboard with match score, skill coverage, keyword and skill charts, and resume sections](screenshots/dashboard.png)

### Resume suggestions

![Suggestions for improving the resume, sorted by priority](screenshots/recommendations.png)

### Skill Gap Analysis

![Skill Gap Analysis page with skill coverage, a category chart and lists of skills](screenshots/skill_analysis.png)

### Job Comparison

![Job Comparison page with a table of three jobs, sorted by match score](screenshots/job_comparison.png)

### PDF report

![First page of the PDF report](screenshots/pdf_report.png)

### About

![About page](screenshots/about.png)

## Results and key capabilities

SmartCV can currently:

- Read text from PDF files and from DOCX headers, paragraphs and tables.
- Explain what to do when a file is empty, damaged, scanned, password protected or of the wrong type.
- Show which of six common sections a resume contains.
- Suggest practical improvements, without encouraging anyone to invent skills or experience.
- Present all results in one dashboard with interactive charts.
- Compare one resume with several job descriptions in a sortable table.
- Export the results as a PDF report with charts.
- Estimate the text similarity between a resume and a job description as a percentage.
- Find matched, missing and resume-only skills in eight categories, and calculate the skill coverage.
- Find the top 10 keywords of a job description, count them, and highlight those missing from the resume.

In the example above, the fictional resume is 32% similar to the job description and contains 6 of its 10 main keywords. It covers 8 of the 17 skills in the job description, which is 47%, and has 5 of the 6 common sections. It is missing "Energy", "Power BI", "machine learning" and "Git".

## Limitations

- The match score measures text similarity. It is not the probability of being hired.
- The score compares words, not meaning, so it does not recognise synonyms or judge the quality of the experience.
- Keywords are chosen by simple rules, so the list can include general words or a company name.
- A synonym is not recognised as the same keyword, for example "ML" and "machine learning".
- Rule-based skill matching can only find skills listed in the dictionary. It does not judge how well someone knows a skill, and it does not understand sentences such as "no Java needed".
- Scanned resumes will not be readable, because SmartCV does not include optical character recognition (OCR).
- Text inside Word text boxes is not read, and PDFs with several columns may be read in an unexpected order.
- Resume sections are found by their headings, so a section with an unusual heading can be missed.
- Suggestions follow general rules. They cannot judge how good the writing is or what a particular employer prefers.
- The PDF report uses standard PDF fonts. Characters outside Western European alphabets are shown as "?".
- The first version is designed for English text.

## Future improvements

- Support for more languages.
- OCR for scanned resumes.
- Skill dictionaries for specific industries.

## Author and contributions

Created by [suvith-24](https://github.com/suvith-24).

Suggestions are welcome: open an issue to describe a problem or idea, or submit a pull request.
