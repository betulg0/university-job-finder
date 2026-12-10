from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    role = db.Column(db.String(20), default="student", nullable=False)

    otp_secret = db.Column(db.String(64))
    otp_enabled = db.Column(db.Boolean, default=False, nullable=False)

    is_approved = db.Column(db.Boolean, default=False, nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class StudentProfile(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        unique=True,
        nullable=False
    )

    university = db.Column(db.String(150), default="Baruch College")
    major = db.Column(db.String(150), default="")
    graduation_year = db.Column(db.String(10), default="")
    linkedin = db.Column(db.String(500), default="")
    portfolio = db.Column(db.String(500), default="")
    bio = db.Column(db.Text, default="") 