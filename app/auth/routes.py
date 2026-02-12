import time
import secrets
from flask import Blueprint, current_app, render_template, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from .forms import AccessCodeForm
from ..extensions import limiter

auth_bp = Blueprint("auth", __name__)


@auth_bp.get("/")
def index():
    if session.get("authed"):
        return redirect(url_for("tools.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute; 20 per hour")
def login():
    if session.get("authed"):
        return redirect(url_for("tools.dashboard"))

    form = AccessCodeForm()

    if form.validate_on_submit():
        stored_hash = current_app.config.get("ACCESS_CODE_HASH", "")

        # Small jitter to make brute forcing slightly harder (rate limit is the real control)
        time.sleep(0.25 + secrets.randbelow(50) / 100.0)

        if stored_hash and check_password_hash(stored_hash, form.access_code.data):
            session.clear()
            session["authed"] = True
            session.permanent = True
            return redirect(url_for("tools.dashboard"))

        flash("Invalid access code.", "error")

    return render_template("login.html", form=form)


@auth_bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
