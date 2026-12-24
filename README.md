# ClauseGuard AI

Spot contract traps before you sign — with anti-hallucination quote verification, plain-language clause translation, synchronized document highlighting, and an instant negotiation email builder.

Built for **SLAY HACKS 2026** for freelancers, students, and tenants reviewing leases, NDAs, freelance agreements, and Terms of Service.

## Features

- **PDF & Text Scanning** — Upload text-based `.pdf` or `.txt` files (drag-and-drop or file picker), paste contract text (up to 60,000 characters), or load `sample_contract.txt` in one click.
- **Anti-Hallucination Quote Verification** — Server-side span matching in `core.py` (`SWAP` typography normalization + regex span lookup) checks every AI-returned quote against the uploaded text and rejects unverified or fabricated quotes before rendering.
- **Plain-Language Translation** — Translates legalese into everyday English with a client-side **Plain English / Short TL;DR** toggle.
- **Highlighted Document View** — Renders `High`, `Medium`, and `Low` risk spans directly inside the contract pane.
- **Negotiation Email Builder** — Toggle specific flagged clauses (optionally including plain-language notes) and copy a draft email.
- **Authentication & Saved Reports** — Email/password login with `werkzeug.security` password hashing and SQLite persistence (`clauseguard.db`, created automatically at runtime).
- **Demo Fallback** — Falls back to keyword rules when `GEMINI_API_KEY` is unset, while showing a **Gemini Live / Demo Mode** badge in the top bar.

## Tech Stack

- **Backend:** Python 3, Flask, Gunicorn
- **AI & Validation:** `google-genai`, `gemini-3.5-flash-lite`, Pydantic structured outputs
- **Document Parsing:** `pypdf`
- **Database:** SQLite
- **Frontend:** HTML5, Vanilla CSS, Vanilla JavaScript
- **Hosting:** Render (Web Service)

## Project Structure

```text
ClauseGuard-AI/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── sample_contract.txt
├── app.py
├── core.py
├── static/
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── app.js
└── templates/
    ├── base.html
    ├── auth.html
    ├── dashboard.html
    └── report.html
```

## Run Locally

```bash
git clone [https://github.com/Vaidehigupta05/ClauseGuard-AI.git](https://github.com/Vaidehigupta05/ClauseGuard-AI.git)
cd ClauseGuard-AI
python -m pip install -r requirements.txt
copy .env.example .env
```


## env
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=replace_with_a_long_random_secret_key
GEMINI_MODEL=gemini-3.5-flash-lite
DATABASE_PATH=clauseguard.db

## Start the server
python app.py

## Deploy on Render

Create a Web Service on Render connected to `Vaidehigupta05/ClauseGuard-AI` (e.g., Singapore region).

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`
- **Environment Variables:** `GEMINI_API_KEY`, `SECRET_KEY`, and `GEMINI_MODEL=gemini-3.5-flash-lite`.

## Disclaimer
ClauseGuard AI is for informational purposes only and is not legal advice. Remove IDs, phone numbers, bank details, and other sensitive personal data before scanning.

