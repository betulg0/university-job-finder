import secrets
import pyotp
import qrcode
import base64
from io import BytesIO
from flask_login import login_user


from flask import render_template, request, redirect, url_for, session
from sqlalchemy.exc import IntegrityError

from models import db, User


def register_user():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    error = None

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "")

        token = request.form.get("csrf_token", "")

        if not secrets.compare_digest(token, session["csrf_token"]):
            error = "Invalid request. Please try again."

        elif not name or not email:
            error = "Please complete all required fields."

        elif len(name) > 100 or len(email) > 150 or "@" not in email:
            error = "Please enter a valid name and email."

        elif role not in ["student", "employer"]:
            error = "Invalid account type."

        elif len(password) < 8 or len(password) > 128:
            error = "Password must be between 8 and 128 characters."

        elif password != confirm_password:
            error = "Passwords do not match."

        elif User.query.filter_by(email=email).first():
            error = "An account with this email already exists."

        else:

            user = User(
                name=name,
                email=email,
                role=role,
                otp_secret=pyotp.random_base32(),
                otp_enabled=False,
                is_approved=(role == "student")
            )

            user.set_password(password)

            db.session.add(user)

            try:
                db.session.commit()

            except IntegrityError:
                db.session.rollback()
                error = "Unable to create account. Email may already exist."

            else:
                session.clear()
                session["pending_user_id"] = user.id

                return redirect(url_for("setup_2fa"))

    return render_template(
        "register.html",
        error=error,
        csrf_token=session["csrf_token"]
    )

def login_user_account():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    error = None

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        token = request.form.get("csrf_token", "")

        if not secrets.compare_digest(token, session["csrf_token"]):
            error = "Invalid request. Please try again."

        else:

            user = User.query.filter_by(email=email).first()

            if not user or not user.check_password(password):
                error = "Incorrect email or password."

            elif not user.is_approved:
                error = "Your account is pending approval."

            else:

                session.clear()
                session["pending_user_id"] = user.id

                if not user.otp_enabled:
                    return redirect(url_for("setup_2fa"))

                return redirect(url_for("verify_2fa"))

    return render_template(
        "login.html",
        error=error,
        csrf_token=session["csrf_token"]
    )

def setup_authenticator():

    user_id = session.get("pending_user_id")

    if not user_id:
        return redirect(url_for("login"))

    user = db.session.get(User, user_id)

    if not user:
        return redirect(url_for("login"))

    if user.otp_enabled:
        return redirect(url_for("verify_2fa"))

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    error = None

    totp = pyotp.TOTP(user.otp_secret)

    if request.method == "POST":

        code = request.form.get("code", "").strip()
        token = request.form.get("csrf_token", "")

        if not secrets.compare_digest(token, session["csrf_token"]):
            error = "Invalid request. Please try again."

        elif totp.verify(code):

            user.otp_enabled = True
            db.session.commit()

            session.clear()

            if user.is_approved:
                login_user(user)
                return redirect(url_for("profile"))

            return redirect(url_for("login"))

        else:
            error = "Incorrect verification code. Please try again."

    uri = totp.provisioning_uri(
        name=user.email,
        issuer_name="University Job Finder"
    )

    qr = qrcode.make(uri)

    buffer = BytesIO()
    qr.save(buffer, format="PNG")

    qr_code = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return render_template(
        "setup_2fa.html",
        qr_code=qr_code,
        error=error,
        csrf_token=session["csrf_token"]
    )


def verify_authenticator():

    user_id = session.get("pending_user_id")

    if not user_id:
        return redirect(url_for("login"))

    user = db.session.get(User, user_id)

    if not user or not user.is_approved:
        session.clear()
        return redirect(url_for("login"))

    if not user.otp_enabled:
        return redirect(url_for("setup_2fa"))

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    error = None

    if request.method == "POST":

        code = request.form.get("code", "").strip()
        token = request.form.get("csrf_token", "")

        totp = pyotp.TOTP(user.otp_secret)

        if not secrets.compare_digest(token, session["csrf_token"]):
            error = "Invalid request. Please try again."

        elif totp.verify(code):

            session.clear()
            login_user(user)

            return redirect(url_for("profile"))

        else:
            error = "Incorrect verification code. Please try again."

    return render_template(
        "verify_2fa.html",
        error=error,
        csrf_token=session["csrf_token"]
    )