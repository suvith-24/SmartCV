# SmartCV – AI-Powered Resume & Job Description Analyzer

SmartCV is a local web application that compares a resume with a job description using Natural Language Processing (NLP) and Machine Learning techniques.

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

- **Resume upload:** read PDF and DOCX files, or paste the text.
- **Match score:** estimate how similar a resume and a job description are.
- **Skill gap analysis:** list matched, missing and resume-only skills in eight categories.
- **Keyword analysis:** find the top 10 keywords of a job and check them against the resume.
- **Section check:** detect six common resume sections.
- **Suggestions:** get practical ideas that never ask anyone to invent skills or experience.
- **Interactive dashboard:** explore the results in Plotly charts.
- **Job comparison:** compare one resume with several jobs.
- **PDF report:** download the results, including charts.
- **Clear messages:** know what to do if a file is empty, damaged, scanned or password protected.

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
    A[Resume file] --> B[Text extraction]
    B --> R[Resume text]
    R --> P[Preprocessing]
    J[Job description] --> P
    P --> S[Match score]
    P --> K[Keyword analysis]
    R --> G[Skill analysis]
    J --> G
    D[(Skills dictionary)] --> G
    R --> C[Section detection]
    S --> O[Dashboard, comparison and PDF report]
    K --> O
    G --> O
    C --> O
    K --> T[Suggestions]
    G --> T
    C --> T
    T --> O
```

## Folder structure

```text
SmartCV/
├── app.py                       Entry point, navigation and Home page
├── requirements.txt             Python packages
├── pytest.ini                   Test settings
├── .streamlit/config.toml       Theme and app settings
├── data/
│   └── skills.json              Editable skills dictionary
├── modules/
│   ├── resume_parser.py         Reads PDF and DOCX files
│   ├── text_preprocessing.py    Tokenization, stop words and stemming
│   ├── keyword_extractor.py     Finds and compares keywords
│   ├── similarity.py            Calculates the match score
│   ├── skill_analyzer.py        Finds and compares skills
│   ├── section_analyzer.py      Finds resume sections
│   ├── recommendations.py       Creates suggestions
│   ├── analysis.py              Runs all analysis steps together
│   ├── job_comparison.py        Compares several jobs
│   ├── job_summary.py           Picks the main sentences of a job
│   ├── report_generator.py      Creates the PDF report
│   ├── charts.py                Plotly charts
│   └── ui.py                    Display helpers shared by the pages
├── pages/                       One file for each app page
├── assets/                      Logo
├── screenshots/                 Screenshots of the running app
└── tests/                       Automated tests
```

## Installation

You need [Python 3.12](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads).

On Windows, run these commands in PowerShell. Use a folder with a short path, such as `C:\Projects`, because very long paths can stop Python packages from loading.

```powershell
git clone https://github.com/suvith-24/SmartCV.git
cd SmartCV
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On macOS or Linux:

```bash
git clone https://github.com/suvith-24/SmartCV.git
cd SmartCV
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Running the application

On Windows:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS or Linux:

```bash
.venv/bin/python -m streamlit run app.py
```

The app opens at <http://localhost:8501>. Press `Ctrl+C` in the terminal to stop it.

The first analysis after starting the app takes longer, because the NLP libraries have to load. If you edit a file in `modules/`, restart the app to see the change.

To run the tests, use the same Python with `-m pytest`. On Windows:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Example usage

1. Select **Analyze my resume** on the Home page.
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

Save the file, then open any page from the sidebar to use the new skills. Do not reload the browser, because that clears your resume. If the file contains a mistake, the app tells you what to check.

## Screenshots

All screenshots are taken from the running application. The resume shown belongs to a fictional person.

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

These are the results for the fictional resume in the screenshots, compared with three example jobs:

| Job title | Match score | Skill coverage | Matched skills | Missing skills |
| --- | :---: | :---: | :---: | :---: |
| Data Analyst | 34% | 47% | 8 | 9 |
| BI Developer | 23% | 44% | 4 | 5 |
| Marketing Manager | 4% | 40% | 2 | 3 |

The resume belongs to a data analyst, and the data analyst job gets the highest scores. The marketing job shows why SmartCV reports two numbers: its skill coverage is 40% because it mentions only five known skills, while the match score shows that the texts have little in common.

This is one example and not a scientific evaluation. For the data analyst job, SmartCV also:

- Finds 6 of the 10 main keywords. "Energy", "Power BI", "machine learning" and "Git" are missing.
- Finds 5 of the 6 common resume sections. Certifications are missing.
- Gives five suggestions, sorted by priority.

## Limitations

- The match score measures text similarity. It is not the probability of being hired.
- The score compares words, not meaning, so it does not recognise synonyms or judge the quality of the experience.
- Keywords are chosen by simple rules, so the list can include general words or a company name.
- A synonym is not recognised as the same keyword, for example "ML" and "machine learning".
- Rule-based skill matching can only find skills listed in the dictionary. It does not judge how well someone knows a skill, and it does not understand sentences such as "no Java needed".
- Scanned resumes cannot be read, because SmartCV does not include optical character recognition (OCR).
- Text inside Word text boxes is not read, and PDFs with several columns may be read in an unexpected order.
- Resume sections are found by their headings, so a section with an unusual heading can be missed.
- Suggestions follow general rules. They cannot judge how good the writing is or what a particular employer prefers.
- The PDF report uses standard PDF fonts. Characters outside Western European alphabets are shown as "?".
- SmartCV is designed for English text.

## Future improvements

- Support for more languages.
- OCR for scanned resumes.
- Skill dictionaries for specific industries.

## Author and contributions

Created by [suvith-24](https://github.com/suvith-24).

Suggestions are welcome: open an issue to describe a problem or idea, or submit a pull request.
