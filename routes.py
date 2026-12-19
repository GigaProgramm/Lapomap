from flask import redirect, render_template, request, url_for,flash
from flask_login import (current_user, login_required,
                         login_user, logout_user)
from sqlalchemy.exc import IntegrityError
from config import app, db
from models import User,Listing

@app.route("/")
@login_required
def index():
    listings = db.session.scalars(db.select(Listing)).all()
    return render_template("index.html", listings=listings,
                           user_name=current_user.username)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or len(password) < 6:
            flash("Введите имя и пароль не короче 6 символов.")
        else:
            user = User(username=username)
            user.set_password(password)
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash("Это имя уже занято.")
            else:
                login_user(user)
                return redirect(url_for("index"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        user = db.session.scalar(db.select(User).where(User.username == username))
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(url_for("index"))
        flash("Неверное имя или пароль.")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/add_listing", methods=["POST"])
@login_required
def add_listing():
    return render_template("add_listing.html")