# MCA Major Project Report — SkillBridge

## Title
SkillBridge: AI Career and Skill-Gap Intelligence Platform

## Abstract
SkillBridge is a web-based career planning prototype designed to help students understand how their current skills align with entry-level job requirements. Students can maintain an academic and skill profile, paste resume content for skill extraction, view a skill readiness index, compare their skills against sample job descriptions, identify missing skills, and save opportunities in an application tracker. Administrators can manage job records and view platform-level statistics. The system uses Python Flask for application logic, SQLite for persistent storage, and a curated skill dictionary for explainable keyword-based extraction and matching. The prototype demonstrates how natural-language processing concepts can support career discovery while keeping the matching process transparent.

## Problem statement
Students often find it difficult to translate academic projects and skills into suitable job opportunities. They may not know which skills are relevant to a target role or what to learn next. A simple, explainable platform can help organize this information and make skill gaps visible.

## Objectives
1. Build a responsive web application for student career profiles.
2. Identify known technical and professional skills from resume text.
3. Calculate transparent skill-overlap scores for sample roles.
4. Highlight matched and missing skills.
5. Maintain a saved-job and application-status tracker.
6. Provide an administrator interface for managing opportunities.

## Existing system
Students often use separate documents, spreadsheets and job websites. Skill requirements and personal skill inventories may not be compared in one place.

## Proposed system
SkillBridge centralizes a student profile, resume text analysis, sample job matching, skill-gap information and application tracking in one web application.

## Modules
- Authentication and role management
- Student profile
- Resume skill extraction
- Job matching and recommendation
- Skill-gap display
- Application tracker
- Admin job management and statistics

## Software requirements
- Python 3.10+
- Flask
- SQLite
- HTML5, CSS3, JavaScript
- Bootstrap 5
- Visual Studio Code

## Hardware requirements
- Computer with 4 GB RAM or above
- Modern web browser
- Approximately 200 MB free storage for project and virtual environment

## Methodology
1. Collect resume text entered by the student.
2. Normalize text to lowercase.
3. Search for known skill terms using word-boundary-aware matching.
4. Compare extracted skills with each job's required-skill list.
5. Calculate skill overlap percentage.
6. Display matched skills and missing skills.
7. Allow the student to save opportunities and update their status.

## System architecture
Browser UI → Flask routes and business logic → SQLite database → results rendered in Jinja templates.

## Database design
- User (user_id, name, email, password_hash, role, created_at)
- Profile (user_id, course, college, target_role, skills, resume_text)
- Job (job_id, title, category, description, skills, level, location, created_at)
- Application (application_id, user_id, job_id, status, created_at)
- Analysis (analysis_id, user_id, score, matched, missing, created_at)

## Testing checklist
- Register with valid details
- Reject duplicate email
- Reject password shorter than 8 characters
- Log in with correct and incorrect credentials
- Save and update profile
- Detect skills from sample resume
- Show job matches and gaps
- Prevent duplicate saved job
- Update application status
- Restrict admin routes to admin role
- Add and delete jobs as admin

## Limitations
The current implementation uses a curated keyword dictionary and sample job data. The readiness index is a simple prototype metric and should not be interpreted as a validated employability score. The system does not parse uploaded PDF files or use a trained machine-learning model.

## Future scope
PDF/DOCX parsing, semantic embeddings, trained skill extraction, real job APIs, role-specific learning roadmaps, recruiter portal and notification system.

## Conclusion
SkillBridge demonstrates a practical full-stack application that combines user management, database operations and explainable text analysis to support student career planning.
