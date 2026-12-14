# SkillBridge — AI Career & Skill-Gap Intelligence Platform

A complete MCA major-project prototype built with Python, Flask, SQLite, HTML, CSS and JavaScript.

## What it does
- Student registration, login and profile management
- Resume-text skill extraction using a curated keyword dictionary
- Skill readiness index and job-skill overlap scoring
- Job recommendations ranked by skill match
- Missing-skill identification
- Saved-job/application tracker with status updates
- Admin dashboard with job CRUD and platform statistics
- Preloaded sample opportunities

> **Important academic transparency:** The current version implements a lightweight, explainable NLP-style keyword extraction and matching engine. It does not call a paid AI API, train a predictive ML model, read PDF files directly, or connect to live job portals. Resume content is pasted as text. Describe it accurately in your viva as a rule-based NLP prototype. You can extend it with spaCy, TF-IDF, a PDF parser or a trained model as future scope.

## Requirements
- Python 3.10 or newer
- VS Code
- Internet connection for Google Fonts and Bootstrap CDN (the app logic itself runs locally)

## Run in VS Code (Windows)
1. Extract the ZIP file.
2. Open the `skillbridge_mca` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv venv
   ```

5. Activate it:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in the terminal:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\Activate.ps1
   ```

6. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

7. Start the app:

   ```powershell
   python app.py
   ```

8. Open the address shown in terminal, normally `http://127.0.0.1:5000`.

## First login
Admin account (for demonstration):
- Email: `admin@skillbridge.local`
- Password: `Admin@123`

Create a separate student account using Register to test the student flow.

## Suggested student demo flow
1. Register and log in.
2. Open Profile and add course, college and skills.
3. Open Resume Lab and paste the sample resume below.
4. Review detected skills, readiness score, best sample job match and missing skills.
5. Explore jobs and save a role.
6. Open My Tracker and change its status to Applied or Interview.
7. Log out and log in as admin to add/delete sample job listings.

## Sample resume text for testing
MCA student with knowledge of Python, Java, SQL, HTML, CSS, JavaScript and Flask. Built a college placement management system using Python and Flask with a SQLite database. Familiar with Git, data analysis, pandas, machine learning fundamentals, communication and problem solving. Interested in a Python Developer or AI Engineer trainee role.

## Project structure
```text
skillbridge_mca/
├── app.py
├── requirements.txt
├── README.md
├── skillbridge.db          # created automatically on first run
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── profile.html
│   ├── analyze.html
│   ├── jobs.html
│   ├── tracker.html
│   ├── admin.html
│   └── 404.html
└── static/
    ├── css/style.css
    └── js/app.js
```

## Database tables
- `users`: login credentials and roles
- `profiles`: education, target role, skills and resume text
- `jobs`: job descriptions and required skills
- `applications`: saved jobs and application statuses
- `analyses`: historical resume-analysis summaries

## Matching logic
For each job:
`match percentage = (number of matched required skills / total required skills) × 100`

This score measures overlap with the sample job's listed skills only. It is not a hiring probability.

## Security and production notes
- Passwords are stored as Werkzeug password hashes, not plain text.
- SQL statements use parameterized queries.
- The built-in admin credentials are for local demonstration only.
- Before deployment, set a strong random `SECRET_KEY`, disable Flask debug mode, add CSRF protection and rate limiting, validate uploaded content, and replace demo admin credentials.
- This is a local academic prototype, not a production recruitment platform.

## Future enhancements
1. PDF/DOCX resume parsing.
2. spaCy-based entity extraction and TF-IDF semantic similarity.
3. Real job-feed integration with permitted APIs.
4. Learning-path generation based on role and skill gaps.
5. Email notifications and recruiter accounts.
6. Explainable ML evaluation using a labeled dataset.
