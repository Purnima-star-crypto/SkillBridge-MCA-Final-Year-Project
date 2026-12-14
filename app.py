import os
import re
import sqlite3
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "skillbridge.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-development-secret")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

SKILL_CATALOG = [
    "python", "java", "c++", "javascript", "html", "css", "react", "node.js",
    "flask", "django", "php", "mysql", "sqlite", "mongodb", "sql", "git",
    "machine learning", "deep learning", "data analysis", "pandas", "numpy",
    "power bi", "tableau", "excel", "nlp", "computer vision", "cloud computing",
    "aws", "azure", "docker", "linux", "cybersecurity", "networking",
    "communication", "problem solving", "leadership", "teamwork", "testing",
    "rest api", "bootstrap", "android", "kotlin", "c"
]

LEARNING_RESOURCES = {
    "python": "Python for Everybody – https://www.py4e.com/",
    "java": "MOOC.fi Java Programming – https://java-programming.mooc.fi/",
    "javascript": "MDN JavaScript Guide – https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
    "react": "React Learn – https://react.dev/learn",
    "sql": "SQLBolt – https://sqlbolt.com/",
    "mysql": "MySQL Tutorials – https://dev.mysql.com/doc/",
    "machine learning": "Google Machine Learning Crash Course – https://developers.google.com/machine-learning/crash-course",
    "deep learning": "fast.ai Practical Deep Learning – https://course.fast.ai/",
    "data analysis": "Kaggle Learn – https://www.kaggle.com/learn",
    "pandas": "Pandas Getting Started – https://pandas.pydata.org/docs/getting_started/",
    "nlp": "Hugging Face NLP Course – https://huggingface.co/learn/nlp-course",
    "flask": "Flask Documentation – https://flask.palletsprojects.com/",
    "django": "Django Tutorial – https://docs.djangoproject.com/en/stable/intro/tutorial01/",
    "git": "Git Handbook – https://guides.github.com/introduction/git-handbook/",
    "aws": "AWS Skill Builder – https://skillbuilder.aws/",
    "docker": "Docker Get Started – https://docs.docker.com/get-started/",
    "linux": "Linux Journey – https://linuxjourney.com/",
    "cybersecurity": "Cisco Skills for All – https://skillsforall.com/",
    "power bi": "Microsoft Learn Power BI – https://learn.microsoft.com/en-us/training/powerplatform/power-bi",
    "communication": "Toastmasters – https://www.toastmasters.org/"
}

DEFAULT_JOBS = [
    ("Python Developer Intern", "Technology", "Build backend services, write Python code, work with APIs and databases.", "python,flask,sql,git,rest api,problem solving", "Entry level", "Mumbai"),
    ("Junior Data Analyst", "Analytics", "Clean datasets, prepare reports, analyze trends and communicate insights.", "python,sql,excel,pandas,data analysis,power bi,communication", "Fresher", "Mumbai"),
    ("Machine Learning Trainee", "AI & ML", "Prepare data, train basic ML models and evaluate model performance.", "python,machine learning,pandas,numpy,sql,problem solving", "Fresher", "Hybrid"),
    ("Frontend Developer", "Technology", "Create responsive user interfaces and collaborate with backend developers.", "html,css,javascript,react,git,communication", "Entry level", "Remote"),
    ("Cybersecurity Analyst Trainee", "Security", "Assist with security monitoring, networking basics and vulnerability analysis.", "linux,networking,cybersecurity,python,problem solving", "Fresher", "Mumbai"),
    ("Java Software Engineer", "Technology", "Develop and test Java applications with database integration.", "java,sql,git,rest api,testing,problem solving", "Entry level", "Pune"),
    ("Business Intelligence Intern", "Analytics", "Build dashboards and turn business data into actionable reports.", "sql,excel,power bi,tableau,data analysis,communication", "Fresher", "Remote"),
]

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS profiles (
        user_id INTEGER PRIMARY KEY,
        course TEXT DEFAULT '',
        college TEXT DEFAULT '',
        target_role TEXT DEFAULT '',
        skills TEXT DEFAULT '',
        resume_text TEXT DEFAULT '',
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        skills TEXT NOT NULL,
        level TEXT NOT NULL,
        location TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        job_id INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'Saved',
        created_at TEXT NOT NULL,
        UNIQUE(user_id, job_id),
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(job_id) REFERENCES jobs(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        score INTEGER NOT NULL,
        matched TEXT NOT NULL,
        missing TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    count = db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    if count == 0:
        db.executemany(
            "INSERT INTO jobs(title,category,description,skills,level,location,created_at) VALUES(?,?,?,?,?,?,?)",
            [(a,b,c,d,e,f,datetime.now().isoformat(timespec="seconds")) for a,b,c,d,e,f in DEFAULT_JOBS]
        )
    admin = db.execute("SELECT id FROM users WHERE email=?", ("admin@skillbridge.local",)).fetchone()
    if not admin:
        db.execute(
            "INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
            ("SkillBridge Admin", "admin@skillbridge.local", generate_password_hash("Admin@123"), "admin", datetime.now().isoformat(timespec="seconds"))
        )
    db.commit()
    db.close()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Admin access is required.", "danger")
            return redirect(url_for("dashboard"))
        return fn(*args, **kwargs)
    return wrapper

def extract_skills(text):
    text = (text or "").lower()
    found = []
    for skill in SKILL_CATALOG:
        pattern = r"(?<![a-z0-9+#.])" + re.escape(skill) + r"(?![a-z0-9+#.])"
        if re.search(pattern, text):
            found.append(skill)
    return sorted(set(found))

def parse_skills(value):
    return extract_skills((value or "").replace(",", " ").replace("|", " "))

def match_job(user_skills, job_skills):
    required = parse_skills(job_skills)
    matched = sorted(set(user_skills).intersection(required))
    missing = sorted(set(required) - set(matched))
    score = round((len(matched) / len(required)) * 100) if required else 0
    return score, matched, missing

def current_user():
    if not session.get("user_id"):
        return None
    return get_db().execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()

@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password of at least 8 characters.", "danger")
            return render_template("register.html")
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                (name, email, generate_password_hash(password), "student", datetime.now().isoformat(timespec="seconds"))
            )
            db.execute("INSERT INTO profiles(user_id) VALUES(?)", (cur.lastrowid,))
            db.commit()
            flash("Account created. You can now log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("An account with this email already exists.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "dashboard"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    profile = db.execute("SELECT * FROM profiles WHERE user_id=?", (session["user_id"],)).fetchone()
    jobs = db.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    skills = parse_skills((profile["skills"] if profile else "") + " " + (profile["resume_text"] if profile else ""))
    recommendations = []
    for job in jobs:
        score, matched, missing = match_job(skills, job["skills"])
        recommendations.append({"job": job, "score": score, "matched": matched, "missing": missing})
    recommendations.sort(key=lambda x: x["score"], reverse=True)
    application_count = db.execute("SELECT COUNT(*) FROM applications WHERE user_id=?", (session["user_id"],)).fetchone()[0]
    latest = db.execute("SELECT * FROM analyses WHERE user_id=? ORDER BY id DESC LIMIT 1", (session["user_id"],)).fetchone()
    return render_template("dashboard.html", profile=profile, skills=skills, recommendations=recommendations[:4],
                           application_count=application_count, latest=latest)

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()
    if request.method == "POST":
        db.execute("""UPDATE profiles SET course=?,college=?,target_role=?,skills=?,resume_text=? WHERE user_id=?""",
                   (request.form.get("course","").strip(), request.form.get("college","").strip(),
                    request.form.get("target_role","").strip(), request.form.get("skills","").strip(),
                    request.form.get("resume_text","").strip(), session["user_id"]))
        db.commit()
        flash("Your profile has been updated.", "success")
        return redirect(url_for("profile"))
    profile = db.execute("SELECT * FROM profiles WHERE user_id=?", (session["user_id"],)).fetchone()
    return render_template("profile.html", profile=profile)

@app.route("/analyze", methods=["GET", "POST"])
@login_required
def analyze():
    db = get_db()
    profile = db.execute("SELECT * FROM profiles WHERE user_id=?", (session["user_id"],)).fetchone()
    result = None
    if request.method == "POST":
        resume = request.form.get("resume_text", "").strip()
        if len(resume) < 30:
            flash("Paste at least a few sentences from your resume for a meaningful analysis.", "warning")
        else:
            skills = extract_skills(resume)
            target = request.form.get("target_role", "").strip().lower()
            jobs = db.execute("SELECT * FROM jobs").fetchall()
            candidates = []
            for job in jobs:
                score, matched, missing = match_job(skills, job["skills"])
                if target and target not in job["title"].lower() and target not in job["category"].lower():
                    score = max(0, score - 10)
                candidates.append((score, job, matched, missing))
            candidates.sort(key=lambda x: x[0], reverse=True)
            top = candidates[0] if candidates else (0, None, [], [])
            overall = min(100, round((len(skills) / 10) * 100))
            db.execute("UPDATE profiles SET resume_text=? WHERE user_id=?", (resume, session["user_id"]))
            db.execute("INSERT INTO analyses(user_id,score,matched,missing,created_at) VALUES(?,?,?,?,?)",
                       (session["user_id"], overall, ", ".join(skills), ", ".join(top[3]),
                        datetime.now().isoformat(timespec="seconds")))
            db.commit()
            result = {"skills": skills, "score": overall, "top": top, "skill_count": len(skills)}
    return render_template("analyze.html", profile=profile, result=result)

@app.route("/jobs")
@login_required
def jobs():
    db = get_db()
    profile = db.execute("SELECT * FROM profiles WHERE user_id=?", (session["user_id"],)).fetchone()
    skills = parse_skills((profile["skills"] if profile else "") + " " + (profile["resume_text"] if profile else ""))
    q = request.args.get("q", "").strip().lower()
    rows = db.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    results = []
    for job in rows:
        if q and q not in (job["title"] + " " + job["category"] + " " + job["location"]).lower():
            continue
        score, matched, missing = match_job(skills, job["skills"])
        results.append({"job": job, "score": score, "matched": matched, "missing": missing})
    results.sort(key=lambda x: x["score"], reverse=True)
    return render_template("jobs.html", results=results, q=q)

@app.route("/save-job/<int:job_id>", methods=["POST"])
@login_required
def save_job(job_id):
    db = get_db()
    try:
        db.execute("INSERT INTO applications(user_id,job_id,status,created_at) VALUES(?,?,?,?)",
                   (session["user_id"], job_id, "Saved", datetime.now().isoformat(timespec="seconds")))
        db.commit()
        flash("Job saved to your tracker.", "success")
    except sqlite3.IntegrityError:
        flash("You have already saved this job.", "info")
    return redirect(request.referrer or url_for("jobs"))

@app.route("/tracker")
@login_required
def tracker():
    rows = get_db().execute("""SELECT applications.*, jobs.title, jobs.category, jobs.location
        FROM applications JOIN jobs ON jobs.id=applications.job_id
        WHERE applications.user_id=? ORDER BY applications.id DESC""", (session["user_id"],)).fetchall()
    return render_template("tracker.html", applications=rows)

@app.route("/tracker/<int:application_id>", methods=["POST"])
@login_required
def update_application(application_id):
    status = request.form.get("status", "Saved")
    if status not in ["Saved", "Applied", "Interview", "Rejected", "Offer"]:
        status = "Saved"
    get_db().execute("UPDATE applications SET status=? WHERE id=? AND user_id=?",
                     (status, application_id, session["user_id"]))
    get_db().commit()
    flash("Application status updated.", "success")
    return redirect(url_for("tracker"))

@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    db = get_db()
    stats = {
        "students": db.execute("SELECT COUNT(*) FROM users WHERE role='student'").fetchone()[0],
        "jobs": db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0],
        "applications": db.execute("SELECT COUNT(*) FROM applications").fetchone()[0],
        "analyses": db.execute("SELECT COUNT(*) FROM analyses").fetchone()[0],
    }
    job_rows = db.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    return render_template("admin.html", stats=stats, jobs=job_rows)

@app.route("/admin/jobs", methods=["POST"])
@login_required
@admin_required
def add_job():
    fields = [request.form.get(k, "").strip() for k in ["title","category","description","skills","level","location"]]
    if not all(fields):
        flash("Please complete every job field.", "danger")
    else:
        get_db().execute("INSERT INTO jobs(title,category,description,skills,level,location,created_at) VALUES(?,?,?,?,?,?,?)",
                         (*fields, datetime.now().isoformat(timespec="seconds")))
        get_db().commit()
        flash("Job opportunity added.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/jobs/<int:job_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_job(job_id):
    get_db().execute("DELETE FROM jobs WHERE id=?", (job_id,))
    get_db().commit()
    flash("Job opportunity deleted.", "success")
    return redirect(url_for("admin_dashboard"))

@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
