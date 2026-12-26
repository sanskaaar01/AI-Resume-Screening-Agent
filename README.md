# NEXUS AI — Resume Intelligence Platform

An AI-powered resume screening and job-matching platform that helps candidates understand their resumes, evaluate job fit, identify skill gaps, and improve their applications.

## Overview

**NEXUS AI** is a Streamlit-based application that uses Large Language Models (LLMs) to analyze resumes and compare them against job descriptions.

Upload a PDF resume, provide a job description, and get structured insights into your profile, including relevant skills, missing skills, strengths, and areas for improvement.

The platform is designed to make resume analysis more accessible, understandable, and actionable.

## Features

- **Resume Analysis:** Extracts and evaluates information from PDF resumes.
- **Job Matching:** Compares resume content with a provided job description.
- **Skill Gap Analysis:** Identifies relevant skills that may be missing from the resume.
- **Resume Improvement:** Provides suggestions to improve resume content and presentation.
- **AI-Powered Insights:** Uses an LLM to generate structured feedback.
- **Modern Dashboard:** Clean, minimal interface with dedicated sections for different analysis workflows.
- **Session History:** Keeps analysis results available during the current application session.

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | Python |
| AI Integration | OpenRouter API |
| LLM | GPT-4o-mini |
| PDF Processing | PyPDF2 |
| API Client | OpenAI Python SDK |
| Version Control | Git & GitHub |

## Project Structure

```text
AI-Resume-Screening-Agent/
│
├── app.py
├── requirements.txt
├── .gitignore
├── README.md
│
└── .streamlit/
    └── secrets.toml
```

**Note:** `secrets.toml` contains private API credentials and must never be committed to GitHub.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/sanskaaar01/AI-Resume-Screening-Agent.git
cd AI-Resume-Screening-Agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Create a folder named `.streamlit` in the project directory.

Inside it, create `secrets.toml`:

```toml
OPENROUTER_API_KEY = "your_openrouter_api_key"
```

Get an API key from [OpenRouter](https://openrouter.ai/).

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## How It Works

1. Upload your resume in PDF format.
2. The application extracts the resume text.
3. Submit a job description for comparison.
4. The AI analyzes your resume against the job requirements.
5. Review your match insights, skill gaps, and improvement suggestions.

## Deployment

The application can be deployed using [Streamlit Community Cloud](https://share.streamlit.io/).

1. Push the project to GitHub.
2. Connect the repository to Streamlit Community Cloud.
3. Select `app.py` as the main application file.
4. Add your `OPENROUTER_API_KEY` under the app's Secrets settings.
5. Deploy the application.

## Important Notes

- Resume analysis depends on the quality and readability of the uploaded PDF.
- Scoring and matching results are AI-generated estimates, not official ATS scores.
- AI-generated recommendations should be reviewed before making changes to a resume.
- Uploaded resume content is processed by the application and its configured AI provider.
- API credentials should always be stored securely.

## Future Improvements

- DOCX resume support.
- OCR support for scanned resumes.
- Advanced resume parsing and section-level feedback.
- More detailed job-to-candidate matching.
- Persistent user accounts and analysis history.
- Resume export and improvement reports.

## Author

**Sanskar Bhosle**

B.Tech Integrated — Data Science

GitHub: [@sanskaaar01](https://github.com/sanskaaar01)

---

*Built to make resume analysis smarter, simpler, and more actionable.*
