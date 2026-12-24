# ClauseGuard AI
Finds risky clauses in contracts, explains them in plain English and drafts a negotiation email.
**Not legal advice.**

## Run
    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env            # Windows: copy .env.example .env ; then add your key
    python app.py                   # open http://localhost:5000

## Deploy (Render, web service)
Build `pip install -r requirements.txt`, start `gunicorn app:app --timeout 120`.
Set GEMINI_API_KEY and SECRET_KEY. SQLite data resets on redeploy or restart on the free tier.

## AI and responsible use
- Gemini (default `gemini-3.5-flash-lite`, change with GEMINI_MODEL) finds, rates and explains clauses and drafts emails.
- Every quote is checked against the document; unmatched findings are removed.
- The document is treated as data, to resist prompt injection.
- Limits: it can miss clauses or rate them wrongly, verified quotes do not verify explanations, no OCR.
- Without a key, the app runs keyword rules and labels itself "Demo mode".

## Devpost text
**Problem:** People sign leases, freelance contracts and terms without spotting auto-renewals, non-competes or data sharing.
**Users:** Tenants, freelancers, students.
**Solution:** Paste or upload, get ranked risks with exact quotes, then an email to push back.

## Video script (about 2.5 min)
1. 0:00 The problem, with one real example of a trap.
2. 0:30 Register, paste the sample contract, check it.
3. 1:15 Show the quotes and risk levels; explain quote verification.
4. 1:45 Tick clauses, draft the email.
5. 2:10 Privacy, limits, what comes next.
