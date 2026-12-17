# Job Application Tracker

A web app to track job applications, built with Python and Flask. Add applications, update their status as you progress, and see a summary of where you stand.
**Live demo:** https://job-tracker-lq0l.onrender.com
## Features

- Add, edit, and delete job applications
- Track status: Applied, Interview, Offer, Rejected
- Dashboard with live counts for each status
- Search by company or role
- Filter by status
- User registration and login (passwords stored as hashes)
- Each user sees only their own applications
## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, Jinja2 templates
- **Version control:** Git and GitHub

## Screenshots

![Home page](screenshots/home.png)

![Edit page](screenshots/edit.png)

## How to Run Locally

1. Clone the repository:
   ```
   git clone https://github.com/DivyaSree007/job-tracker.git
   cd job-tracker
   ```
2. Create and activate a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install dependencies:
   ```
   python -m pip install -r requirements.txt
   ```
4. Run the app:
   ```
   python app.py
   ```
5. Open http://127.0.0.1:5000 in your browser.

## What I Learned

- Building a CRUD application with Flask routes
- Using SQLite with parameterized queries to prevent SQL injection
- Rendering dynamic pages with Jinja2 templates
- Filtering and searching data with SQL
- Using Git and GitHub with a clean commit history

## Future Improvements

- User login and authentication
- Charts for application trends
- Email reminders for follow-ups
## NOTE:
- Demo on a free tier, data resets on restart. Register a new account to try it."
