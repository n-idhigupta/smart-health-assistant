import os
from flask import Flask
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from app.models.models import db, User

bcrypt   = Bcrypt()
login_mgr = LoginManager()

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config['SECRET_KEY']            = os.getenv('SECRET_KEY', 'smart-health-secret-2024')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///smart_health.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER']         = 'uploads'
    app.config['MAX_CONTENT_LENGTH']    = 16 * 1024 * 1024  # 16 MB

    db.init_app(app)
    bcrypt.init_app(app)
    login_mgr.init_app(app)
    login_mgr.login_view      = 'auth.login'
    login_mgr.login_message   = 'Please login to continue.'
    login_mgr.login_message_category = 'info'

    @login_mgr.user_loader
    def load_user(uid):
        return User.query.get(int(uid))

    with app.app_context():
        db.create_all()
        _seed_demo_data()

    # Register blueprints
    from app.routes.auth        import auth_bp
    from app.routes.dashboard   import dash_bp
    from app.routes.prediction  import pred_bp
    from app.routes.chatbot     import chat_bp
    from app.routes.reports     import rep_bp
    from app.routes.diet        import diet_bp
    from app.routes.appointments import appt_bp
    from app.routes.emergency   import emer_bp
    from app.routes.admin       import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dash_bp)
    app.register_blueprint(pred_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(rep_bp)
    app.register_blueprint(diet_bp)
    app.register_blueprint(appt_bp)
    app.register_blueprint(emer_bp)
    app.register_blueprint(admin_bp)

    return app

def _seed_demo_data():
    """Insert demo users if DB is empty."""
    from app.models.models import User, Patient, Doctor
    from flask_bcrypt import generate_password_hash
    if User.query.count() > 0:
        return
    pw = generate_password_hash('demo1234').decode()
    # Admin
    admin = User(email='admin@health.com', password=pw, full_name='Admin User',
                 role='admin', is_verified=True)
    # Doctor
    doc_user = User(email='doctor@health.com', password=pw, full_name='Dr. Priya Sharma',
                    role='doctor', is_verified=True)
    # Patient
    pat_user = User(email='patient@health.com', password=pw, full_name='Rahul Verma',
                    role='patient', is_verified=True)
    db.session.add_all([admin, doc_user, pat_user])
    db.session.flush()
    db.session.add(Doctor(
        user_id=doc_user.id, specialization='Cardiologist',
        license_number='MCI-2024-001', experience_years=12,
        hospital='Apollo Hospital Delhi', fee=800.0,
        bio='Senior cardiologist with 12 years experience.', rating=4.8
    ))
    db.session.add(Patient(
        user_id=pat_user.id, gender='Male', blood_group='B+',
        height_cm=175, weight_kg=72, bmi=23.5,
        emergency_name='Sunita Verma', emergency_phone='9876543210'
    ))
    db.session.commit()
    print('✅ Demo data seeded  →  admin@health.com / doctor@health.com / patient@health.com  (pass: demo1234)')
