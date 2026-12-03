# EcoTrack – Smart Waste Management System

A mini-project built with Python Flask, SQLite, HTML and CSS.

## Features
- Citizen registration and login
- Submit waste complaints with location, category, priority and optional photo
- Unique complaint tracking ID
- Citizen complaint history
- Public tracking page
- Admin dashboard with status counts
- Admin can assign a worker, add an internal note and update status
- SQLite database created automatically

## Requirements
- Python 3.9 or newer
- pip

## Setup (Windows)
1. Extract the ZIP.
2. Open Command Prompt in the `ecotrack_smart_waste` folder.
3. Create a virtual environment:
   `py -m venv venv`
4. Activate it:
   `venv\Scripts\activate`
5. Install packages:
   `pip install -r requirements.txt`
6. Run:
   `py app.py`
7. Open `http://127.0.0.1:5000` in your browser.

## Demo administrator
- Email: `admin@ecotrack.local`
- Password: `Admin@123`

Change the demo password and `SECRET_KEY` before any real deployment. This project is for local academic demonstration, not production use.

## Suggested demonstration
1. Register a citizen account.
2. Log in and submit a complaint, e.g. “Overflowing garbage near bus stop”.
3. Note the generated ECO tracking ID.
4. Open a separate browser/private window and log in as admin.
5. Open Admin Dashboard, assign a worker and change status to Assigned or In Progress.
6. Mark the complaint Resolved.
7. Use the tracking ID to show the updated status.

## Project structure
```
ecotrack_smart_waste/
├── app.py
├── requirements.txt
├── README.md
├── PROJECT_REPORT.md
├── database_schema.sql
├── diagrams/
│   ├── system_flow.mmd
│   └── er_diagram.mmd
├── templates/
└── static/
    ├── style.css
    └── uploads/
```
