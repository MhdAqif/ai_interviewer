# AI Interviewer

An AI-powered interview practice app built with **Python** and **Streamlit**. It helps students, fresh graduates, and job seekers practise a role-specific interview using their resume, then understand how they performed and what to improve next.

<p align="center">
  <a href="https://mhdaqif-ai-interviewer.streamlit.app/"><strong>🚀 Try the Live Demo</strong></a>
</p>

**Live Demo:** https://mhdaqif-ai-interviewer.streamlit.app/

---

## Overview

AI Interviewer creates a short, personalised mock interview based on a candidate's target role and PDF resume. Users can create an account, sign in, or try the application in demo mode.

The app analyses the resume, generates three tailored interview questions, and lets the candidate complete the interview using either a video interviewer or text mode. At the end, an AI-generated scorecard highlights answer quality, resume fit, missing skills, and one practical project to build next.

## Features

- **Account creation and sign-in** — Register with a name, email address, and password, or sign in to an existing account.
- **Try Demo** — Access the interview flow without creating an account.
- **PDF resume analysis** — Extracts text from an uploaded PDF resume in memory.
- **Personalised questions** — Generates exactly three questions based on the target role and resume.
- **Video interview** — Practise with the Beyond Presence AI avatar interviewer.
- **Text interview** — Answer the same three questions by typing into the app.
- **Answer-by-answer evaluation** — Receive a score, a short summary, and missing points for each answer.
- **Resume fit assessment** — Get a percentage indicating how closely the resume matches the target role.
- **Missing skills** — Discover three to five relevant skills not demonstrated in the resume.
- **Next-project recommendation** — Receive one realistic project idea designed to help address skill gaps.
- **Privacy-conscious session handling** — Interview content and scorecards are kept in Streamlit session state, not stored in the account database.

## How It Works

1. **Create an account, sign in, or try the demo.**
2. **Enter your name and target job role.**
3. **Upload a PDF resume** (maximum 5 MB).
4. **Let AI prepare three questions** using the role and resume.
5. **Choose an interview mode:** video or text.
6. **Complete the three-question interview.**
7. **Review your scorecard**, including the interview score, resume fit, answer feedback, missing skills, and suggested project.

## Interview Scorecard

The scorecard contains:

| Result | Description |
|---|---|
| Interview score | Overall score out of 100, calculated from the three answer scores. |
| Resume fit | Percentage showing how well the resume matches the target role. |
| Answer feedback | Each question receives a score from 0 to 10, a one-sentence answer summary, and points that were missing. |
| Missing skills | Three to five relevant skills not shown on the resume. |
| Project idea | One practical project recommendation to help strengthen the candidate's portfolio. |

The overall interview score is calculated by the application using:

`round((sum of the three answer scores / 30) * 100)`

Each answer is scored from 0 to 10. The evaluation is intended for practice and learning; it is not a formal hiring assessment.

## Technology Stack

- **Python 3.10+** — Main programming language.
- **Streamlit** — Web application and user interface.
- **Groq API** — Generates role- and resume-based questions and evaluates interview answers.
- **Groq model** — `openai/gpt-oss-120b` (as specified in the project requirements).
- **Beyond Presence** — Provides the video avatar interviewer and interview transcript.
- **SQLite** — Stores account information.
- **PBKDF2 password hashing** — Stores salted password hashes instead of plain-text passwords.
- **pypdf** — Extracts text from PDF resumes.

## Project Structure

The project specification defines the following Python files:

```text
ai-interviewer/
├── app.py                 # Streamlit screens, navigation, authentication UI and interview flow
├── utils.py               # Account helpers, API key loading and PDF resume extraction
├── ai_helpers.py          # Groq question generation and interview scoring
├── avatar.py              # Beyond Presence API and video interviewer functions
├── requirements.txt       # Python dependencies
├── .env.example           # Template for required API keys
├── .gitignore             # Excludes secrets and local database files
└── .streamlit/
    └── config.toml        # Streamlit theme and upload-size configuration
```

The local `accounts.sqlite3` database is created by the application when needed. It should not be committed to version control.

## Run Locally

### Requirements

- Python 3.10 or newer.
- A Groq API key.
- A Beyond Presence API key.
- Git.

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd <YOUR_PROJECT_DIRECTORY>
```

Replace the placeholders with your repository URL and folder name.

### 2. Create a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add API keys

Copy `.env.example` to a new file named `.env` in the project root. Add your own API keys:

```env
GROQ_API_KEY=your_groq_api_key
BEY_API_KEY=your_beyond_presence_api_key
```

Keep the real `.env` file private. Never commit API keys or other secrets to GitHub.

For Streamlit Community Cloud deployment, add the same keys to the app's **Settings → Secrets** area:

```toml
GROQ_API_KEY = "your_groq_api_key"
BEY_API_KEY = "your_beyond_presence_api_key"
```

### 5. Start the application

```bash
streamlit run app.py
```

Open the local URL shown in the terminal (usually `http://localhost:8501`).

## API Services

### Groq

Groq is used to:
- Generate exactly three interview questions from the candidate's role and resume.
- Evaluate the interview answers.
- Produce answer summaries, scores, missing points, resume-fit percentage, missing skills, and a project recommendation.

### Beyond Presence

Beyond Presence is used to:
- Create the AI video interviewer.
- Deliver the avatar-based interview experience.
- Retrieve the interview conversation transcript.
- Check the remaining monthly avatar usage where available.

Video mode depends on Beyond Presence availability, account limits, and browser microphone permissions. Text mode is available as an alternative.

## Data, Privacy, and Security

- Passwords are stored as salted PBKDF2 hashes, never as plain text.
- Account details are stored locally in SQLite.
- Interview data—including resume text, questions, answers, transcripts, and scorecards—is held in Streamlit session state only.
- Interview content and results are not saved to the account database.
- Uploaded resume PDFs are read in memory and are not intentionally saved to disk by the application.
- API keys belong in `.env` locally or Streamlit Secrets in deployment.
- Do not upload `.env`, `accounts.sqlite3`, or other private data to a public repository.

**Session limitation:** Refreshing or closing the browser tab clears the current interview session and its results. This is expected behaviour in Version 1.

## Current Scope and Limitations

- English-language interviews only.
- Three questions per interview.
- Video interviews are subject to the provider's usage limits.
- Resume parsing relies on extractable PDF text; scanned image-only PDFs may not work.
- Interview results are not saved as interview history.
- AI-generated scores and recommendations may be imperfect and should be treated as guidance, not guarantees.

## Out of Scope for Version 1

The current specification does not include payments, paid plans, persistent interview history, multiple languages, scorecard downloads, video recording, avatar selection, email features, or a mobile app.

## Author

**Mohammed Aqif**

---

## Live Application

Ready to practise?

**[Open AI Interviewer](https://mhdaqif-ai-interviewer.streamlit.app/)**
