import os
import requests
import secrets
from flask import redirect, url_for, session, abort
from flask_login import logout_user, login_required
from models import StudentProfile
from flask_login import current_user

from auth import (
    register_user,
    login_user_account,
    setup_authenticator,
    verify_authenticator
)
from flask import Flask, render_template, request
from flask_login import LoginManager
from dotenv import load_dotenv

from models import db, User
from usajobs import get_jobs, format_jobs

load_dotenv()

app = Flask(__name__)

# Application configuration
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///jobfinder.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize database
db.init_app(app)

# Initialize login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Create database tables
with app.app_context():
    db.create_all()

job_list = [
    {
        "id": 1,
        "title": "IT Support Assistant",
        "company": "Baruch College",
        "location": "New York, NY",
        "type": "Part-time",
        "category": "campus",
        "description": "Assist students and faculty with technical support."
    },
    {
        "id": 2,
        "title": "Data Analyst Intern",
        "company": "Example Company",
        "location": "New York, NY",
        "type": "Internship",
        "category": "external",
        "description": "Analyze datasets and create reports using Python and SQL."
    },
    {
        "id": 3,
        "title": "Research Assistant",
        "company": "Baruch College",
        "location": "New York, NY",
        "type": "Part-time",
        "category": "campus",
        "description": "Assist faculty with academic research and data collection."
    },
    {
        "id": 4,
        "title": "Software Engineer",
        "company": "Example Technologies",
        "location": "Remote",
        "type": "Full-time",
        "category": "external",
        "description": "Develop and maintain software applications."
    }
]



@app.route('/')
def home():
    return render_template('index.html')



@app.route('/jobs')
def jobs():
    search = request.args.get('search', '').strip().lower()
    category = request.args.get('category', '')
    job_type = request.args.get('type', '')

    # Keep our campus jobs
    filtered_jobs = [
        job for job in job_list
        if job['category'] == 'campus'
    ]

    api_error = False

    # Retrieve external jobs from USAJOBS
    if category != 'campus':
        try:
            external_jobs = format_jobs(get_jobs(keyword=search))
            filtered_jobs += external_jobs

        except (requests.RequestException, KeyError, ValueError):
            api_error = True

    # Search filter
    if search:
        filtered_jobs = [
            job for job in filtered_jobs
            if job['category'] == 'external'
            or search in job['title'].lower()
            or search in job['company'].lower()
            or search in job['description'].lower()
        ]

    # Category filter
    if category:
        filtered_jobs = [
            job for job in filtered_jobs
            if job['category'] == category
        ]

    # Job type filter
    if job_type:
        filtered_jobs = [
            job for job in filtered_jobs
            if job['type'].lower() == job_type.lower()
        ]

    return render_template(
        'jobs.html',
        jobs=filtered_jobs,
        search=search,
        category=category,
        job_type=job_type,
        api_error=api_error
    )

@app.route('/profile', methods=['GET', 'POST'])
def profile():

    if not current_user.is_authenticated:
        return render_template('profile.html')

    if current_user.role != "student":
        return render_template('profile.html')

    student = StudentProfile.query.filter_by(
        user_id=current_user.id
    ).first()

    if not student:
        student = StudentProfile(user_id=current_user.id)
        db.session.add(student)
        db.session.commit()

    if request.method == 'POST':

        token = request.form.get("csrf_token", "")

        if not token or not secrets.compare_digest(
            token, session.get("csrf_token", "")
        ):
            abort(400)

        student.university = request.form.get('university', '').strip()[:150]
        student.major = request.form.get('major', '').strip()[:150]
        student.graduation_year = request.form.get('graduation_year', '').strip()[:10]
        student.linkedin = request.form.get('linkedin', '').strip()[:500]
        student.portfolio = request.form.get('portfolio', '').strip()[:500]
        student.bio = request.form.get('bio', '').strip()[:2000]

        db.session.commit()

        return redirect(url_for('profile', saved=1))

    return render_template(
        'profile.html',
        student=student,
        saved=request.args.get('saved') == '1'
    )


@app.route('/login', methods=['GET', 'POST'])
def login():
    return login_user_account()


@app.route('/register', methods=['GET', 'POST'])
def register():
    return register_user()


@app.route('/resources')
def resources():
    return render_template('resources.html')


@app.route('/events')
def events():
    return render_template('events.html')

@app.route('/setup-2fa', methods=['GET', 'POST'])
def setup_2fa():
    return setup_authenticator()


@app.route('/verify-2fa', methods=['GET', 'POST'])
def verify_2fa():
    return verify_authenticator()

@app.context_processor
def inject_logout_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return {"logout_token": session["csrf_token"]}


@app.route('/logout', methods=['POST'])
@login_required
def logout():

    token = request.form.get("csrf_token", "")

    if not secrets.compare_digest(
        token, session.get("csrf_token", "")
    ) or not token:
        abort(400)

    logout_user()
    session.clear()

    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)