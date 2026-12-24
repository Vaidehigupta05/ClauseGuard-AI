import io
import json
import os
import sqlite3
from functools import wraps
from pathlib import Path
from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from pypdf import PdfReader
from werkzeug.security import check_password_hash, generate_password_hash

from core import (
    MAX_CHARS,
    analyze,
    build_highlighted_html,
    email_draft,
    verify,
)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "clauseguard.db"))

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-only-change-in-production")


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            mode TEXT NOT NULL,
            summary TEXT NOT NULL,
            document_text TEXT NOT NULL,
            clauses_json TEXT NOT NULL,
            rejected_count INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth", next=request.path))
        return view(*args, **kwargs)

    return wrapped


@app.context_processor
def inject_user():
    return {
        "current_user_email": session.get("user_email"),
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY")),
    }


def extract_uploaded_text(file_storage) -> str:
    filename = (file_storage.filename or "").lower()
    raw = file_storage.read()
    if filename.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    return raw.decode("utf-8", errors="replace").strip()


def load_sample_contract() -> str:
    sample_path = BASE_DIR / "sample_contract.txt"
    return sample_path.read_text(encoding="utf-8") if sample_path.exists() else ""


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("auth"))


@app.route("/auth", methods=["GET", "POST"])
def auth():
    mode = request.args.get("mode", "login")
    if request.method == "POST":
        mode = request.form.get("mode", "login")
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not email or len(password) < 6:
            flash("Enter a valid email and a password of at least 6 characters.", "error")
            return render_template("auth.html", mode=mode)

        db = get_db()
        if mode == "register":
            existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
            if existing:
                flash("An account with that email already exists.", "error")
                return render_template("auth.html", mode=mode)
            cur = db.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                (email, generate_password_hash(password)),
            )
            db.commit()
            user_id = cur.lastrowid
        else:
            user = db.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
            if not user or not check_password_hash(user["password_hash"], password):
                flash("Invalid email or password.", "error")
                return render_template("auth.html", mode="login")
            user_id = user["id"]

        session["user_id"] = user_id
        session["user_email"] = email
        next_url = request.form.get("next") or url_for("dashboard")
        return redirect(next_url)

    return render_template("auth.html", mode=mode, next_url=request.args.get("next", ""))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth"))


@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    db = get_db()
    reports = db.execute(
        "SELECT id, title, mode, rejected_count, created_at FROM reports WHERE user_id = ? ORDER BY id DESC",
        (session["user_id"],),
    ).fetchall()

    sample_text = load_sample_contract()
    contract_text = ""
    title = "Untitled Agreement"

    if request.method == "POST":
        title = (request.form.get("title") or "Untitled Agreement").strip()[:120]
        contract_text = (request.form.get("contract_text") or "").strip()
        upload = request.files.get("contract_file")

        if upload and upload.filename:
            try:
                extracted = extract_uploaded_text(upload)
                if extracted:
                    contract_text = extracted
                    if title == "Untitled Agreement":
                        title = upload.filename[:120]
                else:
                    flash("Could not extract text from that PDF (scanned PDFs are not supported).", "error")
                    return render_template("dashboard.html", reports=reports, sample_text=sample_text, contract_text=contract_text, title=title)
            except Exception:
                flash("Failed to read the uploaded file. Paste the contract text instead.", "error")
                return render_template("dashboard.html", reports=reports, sample_text=sample_text, contract_text=contract_text, title=title)

        if len(contract_text) < 60:
            flash("Provide at least 60 characters of contract text or load the sample agreement.", "error")
            return render_template("dashboard.html", reports=reports, sample_text=sample_text, contract_text=contract_text, title=title)

        if len(contract_text) > MAX_CHARS:
            flash(f"Contract exceeds {MAX_CHARS:,} characters. Split it into smaller sections.", "error")
            return render_template("dashboard.html", reports=reports, sample_text=sample_text, contract_text=contract_text, title=title)

        try:
            report, mode_used = analyze(contract_text, os.getenv("GEMINI_API_KEY"))
        except Exception as exc:
            flash(f"Analysis failed: {str(exc)[:240]}", "error")
            return render_template("dashboard.html", reports=reports, sample_text=sample_text, contract_text=contract_text, title=title)

        if not report.is_contract:
            flash("This text does not look like a contract or terms of service.", "error")
            return render_template("dashboard.html", reports=reports, sample_text=sample_text, contract_text=contract_text, title=title)

        verified_clauses, rejected_count = verify(contract_text, report.clauses)
        cur = db.execute(
            """
            INSERT INTO reports (user_id, title, mode, summary, document_text, clauses_json, rejected_count)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                title,
                mode_used,
                report.summary,
                contract_text,
                json.dumps(verified_clauses),
                rejected_count,
            ),
        )
        db.commit()
        return redirect(url_for("view_report", report_id=cur.lastrowid))

    return render_template(
        "dashboard.html",
        reports=reports,
        sample_text=sample_text,
        contract_text=contract_text,
        title=title,
    )


@app.route("/reports/<int:report_id>")
@login_required
def view_report(report_id: int):
    db = get_db()
    row = db.execute(
        "SELECT * FROM reports WHERE id = ? AND user_id = ?",
        (report_id, session["user_id"]),
    ).fetchone()
    if not row:
        flash("Report not found.", "error")
        return redirect(url_for("dashboard"))

    clauses = json.loads(row["clauses_json"])
    counts = {
        "High": sum(1 for c in clauses if c["risk"] == "High"),
        "Medium": sum(1 for c in clauses if c["risk"] == "Medium"),
        "Low": sum(1 for c in clauses if c["risk"] == "Low"),
    }
    highlighted_html = build_highlighted_html(row["document_text"], clauses)
    draft = email_draft([c for c in clauses if c["risk"] != "Low"], include_plain=True)

    return render_template(
        "report.html",
        report=row,
        clauses=clauses,
        counts=counts,
        highlighted_html=highlighted_html,
        initial_email=draft,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
