from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password      = db.Column(db.String(200), nullable=False)
    full_name     = db.Column(db.String(150), nullable=False)
    phone         = db.Column(db.String(20))
    role          = db.Column(db.String(20), default='patient')  # patient/doctor/admin
    is_verified   = db.Column(db.Boolean, default=False)
    otp           = db.Column(db.String(10))
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    patient    = db.relationship('Patient', backref='user', uselist=False, cascade='all,delete')
    doctor     = db.relationship('Doctor',  backref='user', uselist=False, cascade='all,delete')
    chat_msgs  = db.relationship('ChatMessage', backref='user', cascade='all,delete')
    alerts     = db.relationship('EmergencyAlert', backref='user', cascade='all,delete')
    diet_plans = db.relationship('DietPlan', backref='user', cascade='all,delete')

class Patient(db.Model):
    __tablename__ = 'patients'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    dob              = db.Column(db.String(20))
    gender           = db.Column(db.String(10))
    blood_group      = db.Column(db.String(5))
    height_cm        = db.Column(db.Float)
    weight_kg        = db.Column(db.Float)
    bmi              = db.Column(db.Float)
    allergies        = db.Column(db.Text)
    chronic_diseases = db.Column(db.Text)
    emergency_name   = db.Column(db.String(150))
    emergency_phone  = db.Column(db.String(20))

    appointments = db.relationship('Appointment', backref='patient', cascade='all,delete')
    reports      = db.relationship('MedicalReport', backref='patient', cascade='all,delete')
    predictions  = db.relationship('Prediction', backref='patient', cascade='all,delete')

class Doctor(db.Model):
    __tablename__ = 'doctors'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    specialization   = db.Column(db.String(100), nullable=False)
    license_number   = db.Column(db.String(100), unique=True)
    experience_years = db.Column(db.Integer, default=0)
    hospital         = db.Column(db.String(200))
    fee              = db.Column(db.Float, default=500.0)
    bio              = db.Column(db.Text)
    rating           = db.Column(db.Float, default=4.5)
    is_available     = db.Column(db.Boolean, default=True)

    appointments = db.relationship('Appointment', backref='doctor', cascade='all,delete')

class Appointment(db.Model):
    __tablename__ = 'appointments'
    id         = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'))
    doctor_id  = db.Column(db.Integer, db.ForeignKey('doctors.id'))
    date       = db.Column(db.String(20), nullable=False)
    time       = db.Column(db.String(10), nullable=False)
    status     = db.Column(db.String(20), default='pending')  # pending/confirmed/cancelled/completed
    type       = db.Column(db.String(20), default='in_person')
    symptoms   = db.Column(db.Text)
    notes      = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MedicalReport(db.Model):
    __tablename__ = 'reports'
    id           = db.Column(db.Integer, primary_key=True)
    patient_id   = db.Column(db.Integer, db.ForeignKey('patients.id'))
    file_name    = db.Column(db.String(255))
    file_path    = db.Column(db.String(512))
    file_type    = db.Column(db.String(20))
    report_type  = db.Column(db.String(100))
    summary      = db.Column(db.Text)
    abnormalities= db.Column(db.Text)
    insights     = db.Column(db.Text)
    processed    = db.Column(db.Boolean, default=False)
    uploaded_at  = db.Column(db.DateTime, default=datetime.utcnow)

class Prediction(db.Model):
    __tablename__ = 'predictions'
    id          = db.Column(db.Integer, primary_key=True)
    patient_id  = db.Column(db.Integer, db.ForeignKey('patients.id'))
    disease     = db.Column(db.String(50))   # diabetes/heart/liver
    risk_pct    = db.Column(db.Float)
    at_risk     = db.Column(db.Boolean)
    suggestions = db.Column(db.Text)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

class DietPlan(db.Model):
    __tablename__ = 'diet_plans'
    id             = db.Column(db.Integer, primary_key=True)
    user_id        = db.Column(db.Integer, db.ForeignKey('users.id'))
    age            = db.Column(db.Integer)
    weight_kg      = db.Column(db.Float)
    height_cm      = db.Column(db.Float)
    bmi            = db.Column(db.Float)
    disease        = db.Column(db.String(100))
    goal           = db.Column(db.String(50))
    plan_json      = db.Column(db.Text)  # JSON string
    total_calories = db.Column(db.Float)
    water_ml       = db.Column(db.Float)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'))
    session_id = db.Column(db.String(100))
    role       = db.Column(db.String(10))   # user/bot
    message    = db.Column(db.Text)
    intent     = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EmergencyAlert(db.Model):
    __tablename__ = 'emergency_alerts'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'))
    latitude   = db.Column(db.Float)
    longitude  = db.Column(db.Float)
    message    = db.Column(db.Text)
    status     = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
