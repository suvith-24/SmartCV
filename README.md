# SmartCV – AI-Powered Resume & Job Description Analyzer

SmartCV is a local web application that compares a resume with a job description using Natural Language Processing (NLP) and Machine Learning techniques.

> **Status: in development.** Milestones 1 and 2 of 9 are complete. Sections below marked *planned* describe features that are not built yet.

![SmartCV home page](screenshots/home.png)

## Contents

- [Description](#description)
- [Problem statement](#problem-statement)
- [Objectives](#objectives)
- [Features](#features)
- [Technologies](#technologies)
- [How it works](#how-it-works)
- [NLP techniques](#nlp-techniques-planned)
- [Architecture](#architecture-planned)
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
| Text preprocessing and keyword extraction | 3 | Planned |
| Match score with TF-IDF and cosine similarity | 4 | Planned |
| Skill gap analysis | 5 | Planned |
| Interactive dashboard | 6 | Planned |
| Resume section analysis and recommendations | 7 | Planned |
| PDF report and multiple job comparison | 8 | Planned |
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

Step 1 works today. The other steps are planned.

1. Extract the text from the resume and check that both texts are long enough.
2. Clean the resume and job description text.
3. Convert both texts to TF-IDF vectors and measure their cosine similarity.
4. Look for skills from an editable skills dictionary in both texts.
5. Compare keywords and resume sections.
6. Present the scores, charts and suggestions.

## NLP techniques (planned)

- **Tokenization:** splitting text into words.
- **Stop word removal:** ignoring common words such as "the" and "and".
- **Stemming:** reducing related words to a common form, for example "analyzing" to "analyz".
- **TF-IDF:** giving more weight to words that are distinctive in a text.
- **Cosine similarity:** measuring how closely two TF-IDF vectors point in the same direction.
- **Rule-based matching:** finding skills and resume sections with a transparent list of terms.

SmartCV will use NLTK tools that work without downloading additional language data.

## Architecture (planned)

```mermaid
flowchart LR
    A[Resume] --> C[Text extraction]
    C --> D[Preprocessing]
    B[Job description] --> D
    D --> E[Similarity score]
    D --> F[Keyword analysis]
    D --> G[Skill analysis]
    E --> H[Dashboard and PDF report]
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
├── modules/             Analysis code (currently resume_parser.py)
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

To run the tests:

```powershell
python -m pytest
```

## Example usage

1. Open **Resume Analyzer** in the sidebar.
2. Upload a PDF or DOCX resume, or choose **Paste text**.
3. Open **Check the extracted text** to confirm that the file was read correctly.
4. Paste a job description and select **Save resume and job**.
5. To try another job, replace only the job description. The resume is kept until you close or reload the app.

The match score, missing skills and suggestions are planned for later milestones.

## Screenshots

All screenshots are taken from the running application. More are added as each page is completed.

The resume shown belongs to a fictional person.

### Home

![Home page](screenshots/home.png)

### Resume Analyzer

![Resume Analyzer page with an uploaded resume and a job description](screenshots/resume_upload.png)

### About

![About page](screenshots/about.png)

## Results and key capabilities

SmartCV can currently:

- Read text from PDF files and from DOCX headers, paragraphs and tables.
- Explain what to do when a file is empty, damaged, scanned, password protected or of the wrong type.
- Reuse one resume with different job descriptions.

Analysis results will be added once those features are built.

## Limitations

- The match score will measure text similarity. It will not be the probability of being hired.
- Rule-based skill matching can only find skills listed in the dictionary.
- Scanned resumes will not be readable, because SmartCV does not include optical character recognition (OCR).
- Text inside Word text boxes is not read, and PDFs with several columns may be read in an unexpected order.
- The first version is designed for English text.

## Future improvements

- Support for more languages.
- OCR for scanned resumes.
- Skill dictionaries for specific industries.

## Author and contributions

Created by [suvith-24](https://github.com/suvith-24).

Suggestions are welcome: open an issue to describe a problem or idea, or submit a pull request.
