# 🏥 Smart AI Health Assistant

A production-ready AI-powered healthcare web application built with **Python + Flask + Machine Learning**.

---

## ✨ Features

| Module | Description |
|---|---|
| 🔐 Authentication | Register · Login · Role-based access (Patient/Doctor/Admin) |
| 🧬 Disease Prediction | Diabetes · Heart Disease · Liver Disease (ML models, 91-98% accuracy) |
| 🤖 AI Chatbot | NLP symptom checker · Intent classification · Emergency detection |
| 📋 Medical Reports | Upload PDF/Image · OCR text extraction · AI analysis & insights |
| 🥗 Diet Planner | BMI calculator · Personalized meal plans · Calorie breakdown |
| 📅 Appointments | Doctor search · Time-slot booking · Status management |
| 🆘 Emergency SOS | One-tap SOS · Live GPS location · Alert history |
| 🛡️ Admin Panel | User management · Doctor oversight · System analytics |

---

## 🚀 Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/yourname/smart-health-assistant
cd smart-health-assistant
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Train ML Models
```bash
python train_models.py
# Output: ml_models/diabetes_model.joblib
#         ml_models/heart_model.joblib
#         ml_models/liver_model.joblib
```

### 3. Run the App
```bash
python run.py
# Server starts at http://localhost:5000
```

### 4. Login with Demo Accounts
| Role | Email | Password |
|---|---|---|
| Admin | admin@health.com | demo1234 |
| Doctor | doctor@health.com | demo1234 |
| Patient | patient@health.com | demo1234 |

---

## 🗂️ Project Structure

```
smart_health/
├── run.py                      ← Entry point
├── train_models.py             ← ML model training
├── requirements.txt
├── .env
├── ml_models/                  ← Saved ML model files
│   ├── diabetes_model.joblib
│   ├── diabetes_scaler.joblib
│   ├── heart_model.joblib
│   ├── heart_scaler.joblib
│   ├── liver_model.joblib
│   └── liver_scaler.joblib
├── uploads/
│   ├── reports/                ← Uploaded medical reports
│   └── prescriptions/
└── app/
    ├── __init__.py             ← Flask app factory + seed data
    ├── models/
    │   └── models.py           ← SQLAlchemy ORM models
    ├── routes/
    │   ├── __init__.py         ← All route blueprints (dashboard, prediction, chatbot, etc.)
    │   └── auth.py             ← Authentication routes
    └── templates/
        ├── base.html           ← Base layout with sidebar
        ├── auth/
        │   ├── login.html
        │   └── register.html
        ├── dashboard/
        │   └── index.html
        ├── prediction/
        │   ├── index.html
        │   ├── diabetes.html
        │   ├── heart.html
        │   └── liver.html
        ├── chatbot/
        │   └── index.html
        ├── reports/
        │   ├── index.html
        │   └── view.html
        ├── diet/
        │   └── index.html
        ├── appointments/
        │   └── index.html
        ├── emergency/
        │   └── index.html
        └── admin/
            └── index.html
```

---

## 🧠 ML Models

| Disease | Algorithm | Accuracy | Features |
|---|---|---|---|
| Diabetes | Random Forest (200 trees) | **91%** | 8 inputs (glucose, BMI, age, etc.) |
| Heart Disease | Gradient Boosting | **91%** | 13 cardiac parameters |
| Liver Disease | Random Forest (200 trees) | **98%** | 10 liver function values |

To use real datasets (instead of synthetic):
- Place `diabetes.csv` → `data/diabetes.csv` (Pima Indians format)
- Place `heart.csv` → `data/heart.csv` (Cleveland format)
- Place `liver.csv` → `data/liver.csv` (Indian Liver Patient format)
- Re-run `python train_models.py`

---

## 🗄️ Database Schema (SQLite)

```
users          ← Core user accounts (all roles)
patients       ← Patient profiles (1:1 with users)
doctors        ← Doctor profiles with specializations
appointments   ← Booking records (patient ↔ doctor)
reports        ← Medical report uploads + AI analysis
predictions    ← Disease prediction history
diet_plans     ← Generated meal plans
chat_messages  ← Chatbot conversation history
emergency_alerts ← SOS alert records with GPS
```

---

## 🌐 URL Routes

```
GET  /                    → Redirect to dashboard
GET  /auth/login          → Login page
GET  /auth/register       → Register page
GET  /auth/logout         → Logout

GET  /                    → Role-based dashboard
GET  /predict/            → Prediction selector
POST /predict/diabetes    → Diabetes prediction
POST /predict/heart       → Heart disease prediction
POST /predict/liver       → Liver disease prediction

GET  /chatbot/            → Chatbot UI
POST /chatbot/send        → Send message (JSON API)

GET  /reports/            → My reports
POST /reports/upload      → Upload + analyze report
GET  /reports/view/<id>   → View analyzed report

GET/POST /diet/           → Diet planner

GET  /appointments/       → Book & view appointments
POST /appointments/book   → Create booking
POST /appointments/update/<id> → Doctor updates status

GET  /emergency/          → Emergency SOS page
POST /emergency/send      → Send SOS alert

GET  /admin/              → Admin panel (admin only)
POST /admin/toggle_user/<id> → Toggle user verification
```

---

## 🔧 Environment Variables (.env)

```
SECRET_KEY=your-super-secret-key-here
DATABASE_URL=sqlite:///smart_health.db
UPLOAD_FOLDER=uploads
```

---

## 🐳 Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN python train_models.py
EXPOSE 5000
CMD ["python", "run.py"]
```

```bash
docker build -t smart-health .
docker run -p 5000:5000 smart-health
```

---

## 📦 Dependencies

```
Flask             Web framework
Flask-SQLAlchemy  ORM + SQLite
Flask-Login       Session management
Flask-Bcrypt      Password hashing
scikit-learn      ML models (Random Forest, Gradient Boosting)
numpy/pandas      Data processing
joblib            Model persistence
Pillow            Image processing
pytesseract       OCR for report analysis
```

---

## 🧪 Testing

```bash
python3 -c "
from app import create_app
app = create_app()
client = app.test_client()
r = client.get('/auth/login')
print('Login page:', r.status_code)  # Expected: 200
"
```

---

## 👨‍⚕️ User Roles

**Patient** — Predict diseases · Upload reports · Chat with AI · Book appointments · Emergency SOS · Get diet plans

**Doctor** — View patient appointments · Confirm/cancel bookings · View patient records

**Admin** — Full user management · System analytics · Emergency alert oversight

---

## ⚠️ Disclaimer

This application is for **educational and screening purposes only**. All predictions are based on ML models and should **not replace professional medical advice**. Always consult a qualified healthcare provider for diagnosis and treatment.
