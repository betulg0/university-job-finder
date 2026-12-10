# University Job Finder

**CIS 5800 – Project Management | Team Aces**

## Project Overview

University Job Finder is a web-based application designed to help university students discover campus jobs, external job opportunities, internships, and career resources. The platform aims to connect students, employers, and Career Services through a centralized system.

## Current Features

- Job search and filtering
- Live external job listings through the USAJOBS API
- Student account registration and login
- Two-factor authentication using Google Authenticator
- User profiles
- Career resources and upcoming events

## Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **Database:** SQLite, SQLAlchemy
- **Authentication:** Flask-Login, PyOTP, Google Authenticator
- **External API:** USAJOBS
- **Version Control:** Git and GitHub

## Installation and Setup

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install the required dependencies using `pip install -r requirements.txt`.
4. Create a `.env` file with the required API credentials and Flask secret key.
5. Run the application using `python app.py`.
6. Open http://127.0.0.1:5001 in your browser.

## Upcoming Features

- Student profile editing and resume uploads
- Job application tracking
- Employer dashboard
- Career Services dashboard
- Employer and job posting approval system

## Security and Privacy

API credentials, authentication secrets, and local database files are excluded from the repository to protect user information. Each developer must configure their own environment variables and local database.

## Project Status

Currently in development as part of the CIS 5800 course at Baruch College.
