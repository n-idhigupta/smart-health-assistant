from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models.models import db, User, Patient, Doctor
from app import bcrypt
import random, string

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET','POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('dashboard.index'))
    if request.method == 'POST':
        email     = request.form.get('email','').strip().lower()
        password  = request.form.get('password','')
        full_name = request.form.get('full_name','').strip()
        role      = request.form.get('role','patient')
        phone     = request.form.get('phone','')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.','danger'); return redirect(url_for('auth.register'))
        pw = bcrypt.generate_password_hash(password).decode()
        user = User(email=email, password=pw, full_name=full_name, role=role, phone=phone, is_verified=True)
        db.session.add(user); db.session.flush()
        if role=='patient':
            db.session.add(Patient(user_id=user.id))
        elif role=='doctor':
            db.session.add(Doctor(user_id=user.id,
                specialization=request.form.get('specialization','General'),
                license_number=request.form.get('license_number',f'LIC-{user.id}')))
        db.session.commit()
        flash('Account created! Please login.','success'); return redirect(url_for('auth.login'))
    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('dashboard.index'))
    if request.method == 'POST':
        email    = request.form.get('email','').strip().lower()
        password = request.form.get('password','')
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=True)
            flash(f'Welcome back, {user.full_name}!','success')
            return redirect(url_for('dashboard.index'))
        flash('Invalid email or password.','danger')
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user(); flash('Logged out.','info'); return redirect(url_for('auth.login'))
