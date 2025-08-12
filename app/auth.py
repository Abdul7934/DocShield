from __future__ import annotations

import os
from functools import wraps
from flask import Blueprint, request, redirect, url_for, session, render_template, flash, current_app
from werkzeug.security import generate_password_hash

from app.db import SessionLocal
from app.repositories.user_repo import UserRepository
from app.utils.logger import log_user_action, log_security_event
from app.utils.validation import validate_email, validate_password, validate_username

auth = Blueprint("auth", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            log_security_event("Unauthorized access attempt", ip_address=request.remote_addr, path=request.path)
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            log_security_event("Unauthorized access attempt", ip_address=request.remote_addr, path=request.path)
            return redirect(url_for("auth.login", next=request.path))
        
        db = SessionLocal()
        try:
            user_repo = UserRepository(db)
            user = user_repo.get_by_id(session["user_id"])
            if not user or not user.is_admin:
                log_security_event("Admin access denied", ip_address=request.remote_addr, user_id=session.get("user_id"))
                flash("Admin access required", "danger")
                return redirect(url_for("web.index"))
        finally:
            db.close()
        
        return view(*args, **kwargs)
    return wrapped


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        
        if not username or not password:
            flash("Username and password are required", "danger")
            return render_template("login.html")
        
        db = SessionLocal()
        try:
            user_repo = UserRepository(db)
            user = user_repo.authenticate(username, password)
            
            if user:
                session["user_id"] = user.id
                session["username"] = user.username
                session["is_admin"] = user.is_admin
                
                log_user_action("User logged in", user_id=user.id, username=user.username, ip_address=request.remote_addr)
                flash(f"Welcome back, {user.username}!", "success")
                
                next_page = request.args.get("next") or url_for("web.index")
                return redirect(next_page)
            else:
                log_security_event("Failed login attempt", ip_address=request.remote_addr, username=username)
                flash("Invalid username or password", "danger")
        finally:
            db.close()
    
    return render_template("login.html")


@auth.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        
        # Validation
        username_valid, username_msg = validate_username(username)
        email_valid, email_msg = validate_email(email)
        password_valid, password_msg = validate_password(password)
        
        if not username_valid:
            flash(username_msg, "danger")
            return render_template("signup.html")
        
        if not email_valid:
            flash(email_msg, "danger")
            return render_template("signup.html")
        
        if not password_valid:
            flash(password_msg, "danger")
            return render_template("signup.html")
        
        if password != confirm_password:
            flash("Passwords do not match", "danger")
            return render_template("signup.html")
        
        db = SessionLocal()
        try:
            user_repo = UserRepository(db)
            
            # Check if username or email already exists
            if user_repo.username_exists(username):
                flash("Username already exists", "danger")
                return render_template("signup.html")
            
            if user_repo.email_exists(email):
                flash("Email already exists", "danger")
                return render_template("signup.html")
            
            # Create user
            user = user_repo.create_user(
                username=username,
                email=email,
                password=password,
                is_admin=False
            )
            
            if user:
                log_user_action("New user registered", user_id=user.id, username=user.username, ip_address=request.remote_addr)
                flash("Account created successfully! Please log in.", "success")
                return redirect(url_for("auth.login"))
            else:
                flash("Failed to create account. Please try again.", "danger")
        finally:
            db.close()
    
    return render_template("signup.html")


@auth.route("/logout")
def logout():
    user_id = session.get("user_id")
    username = session.get("username")
    
    session.clear()
    
    if user_id and username:
        log_user_action("User logged out", user_id=user_id, username=username, ip_address=request.remote_addr)
    
    flash("You have been logged out", "success")
    return redirect(url_for("auth.login"))


@auth.route("/profile")
@login_required
def profile():
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        user = user_repo.get_by_id(session["user_id"])
        
        if not user:
            session.clear()
            flash("User not found", "danger")
            return redirect(url_for("auth.login"))
        
        return render_template("profile.html", user=user)
    finally:
        db.close()


@auth.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")
        
        if not current_password or not new_password or not confirm_password:
            flash("All fields are required", "danger")
            return render_template("change_password.html")
        
        password_valid, password_msg = validate_password(new_password)
        if not password_valid:
            flash(password_msg, "danger")
            return render_template("change_password.html")
        
        if new_password != confirm_password:
            flash("New passwords do not match", "danger")
            return render_template("change_password.html")
        
        db = SessionLocal()
        try:
            user_repo = UserRepository(db)
            user = user_repo.get_by_id(session["user_id"])
            
            if not user or not user.check_password(current_password):
                flash("Current password is incorrect", "danger")
                return render_template("change_password.html")
            
            user.set_password(new_password)
            db.commit()
            
            log_user_action("Password changed", user_id=user.id, username=user.username, ip_address=request.remote_addr)
            flash("Password changed successfully", "success")
            return redirect(url_for("auth.profile"))
        finally:
            db.close()
    
    return render_template("change_password.html") 