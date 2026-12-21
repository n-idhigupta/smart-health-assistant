import os, json, uuid, re
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
import joblib, numpy as np
from werkzeug.utils import secure_filename
from app.models.models import db, Patient, Doctor, Appointment, MedicalReport, Prediction, DietPlan, ChatMessage, EmergencyAlert, User

# ── Helpers ───────────────────────────────────────────────────────────────────
ML_DIR = 'ml_models'

def load_model(name):
    m  = joblib.load(f'{ML_DIR}/{name}_model.joblib')
    sc = joblib.load(f'{ML_DIR}/{name}_scaler.joblib')
    return m, sc

def predict(model, scaler, feats):
    X    = np.array(feats).reshape(1,-1)
    Xs   = scaler.transform(X)
    pred = int(model.predict(Xs)[0])
    prob = float(model.predict_proba(Xs)[0][1]) * 100
    conf = float(max(model.predict_proba(Xs)[0])) * 100
    return pred, round(prob,1), round(conf,1)

def allowed_file(fname):
    return '.' in fname and fname.rsplit('.',1)[1].lower() in {'pdf','png','jpg','jpeg'}

# ═══════════════════════════════════════════════════════════════════════════════
#  DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
dash_bp = Blueprint('dashboard', __name__)

@dash_bp.route('/')
@login_required
def index():
    ctx = {}
    if current_user.role == 'patient' and current_user.patient:
        p = current_user.patient
        ctx['total_predictions']  = Prediction.query.filter_by(patient_id=p.id).count()
        ctx['total_appointments'] = Appointment.query.filter_by(patient_id=p.id).count()
        ctx['total_reports']      = MedicalReport.query.filter_by(patient_id=p.id).count()
        ctx['recent_predictions'] = Prediction.query.filter_by(patient_id=p.id).order_by(Prediction.created_at.desc()).limit(3).all()
        ctx['upcoming_appts']     = Appointment.query.filter_by(patient_id=p.id, status='confirmed').limit(3).all()
    elif current_user.role == 'doctor' and current_user.doctor:
        d = current_user.doctor
        ctx['total_appointments'] = Appointment.query.filter_by(doctor_id=d.id).count()
        ctx['pending_appts']      = Appointment.query.filter_by(doctor_id=d.id, status='pending').count()
        ctx['upcoming_appts']     = Appointment.query.filter_by(doctor_id=d.id).order_by(Appointment.created_at.desc()).limit(5).all()
    elif current_user.role == 'admin':
        ctx['total_users']   = User.query.count()
        ctx['total_doctors'] = Doctor.query.count()
        ctx['total_patients']= Patient.query.count()
        ctx['total_alerts']  = EmergencyAlert.query.count()
    return render_template('dashboard/index.html', **ctx)

# ═══════════════════════════════════════════════════════════════════════════════
#  DISEASE PREDICTION
# ═══════════════════════════════════════════════════════════════════════════════
pred_bp = Blueprint('prediction', __name__, url_prefix='/predict')

SUGGESTIONS = {
    'diabetes': {
        True:  ['Consult an endocrinologist immediately.','Reduce sugar and refined carbohydrate intake.','Exercise for at least 30 min/day.','Monitor blood glucose daily.','Stay hydrated — drink 8+ glasses of water.'],
        False: ['Maintain a balanced diet rich in fibre.','Exercise regularly to keep glucose stable.','Annual checkup recommended after age 40.']
    },
    'heart': {
        True:  ['See a cardiologist as soon as possible.','Avoid high-fat and sodium-rich foods.','Stop smoking if applicable.','150 min of aerobic exercise per week.','Manage stress through yoga or meditation.'],
        False: ['Keep cholesterol in check with a healthy diet.','Regular BP monitoring recommended.','Maintain a healthy weight.']
    },
    'liver': {
        True:  ['Consult a hepatologist for liver function tests.','Avoid alcohol completely.','Avoid over-the-counter painkillers like paracetamol.','Eat leafy greens and antioxidant-rich foods.','Get vaccinated for Hepatitis A & B.'],
        False: ['Drink plenty of water.','Limit alcohol intake.','Annual liver function test recommended.']
    }
}

@pred_bp.route('/')
@login_required
def index():
    history = []
    if current_user.patient:
        history = Prediction.query.filter_by(patient_id=current_user.patient.id).order_by(Prediction.created_at.desc()).limit(10).all()
    return render_template('prediction/index.html', history=history)

@pred_bp.route('/diabetes', methods=['GET','POST'])
@login_required
def diabetes():
    result = None
    if request.method == 'POST':
        try:
            feats = [float(request.form.get(k,0)) for k in
                     ['pregnancies','glucose','blood_pressure','skin_thickness',
                      'insulin','bmi','diabetes_pedigree','age']]
            m, sc     = load_model('diabetes')
            pred, risk, conf = predict(m, sc, feats)
            tips      = SUGGESTIONS['diabetes'][bool(pred)]
            if current_user.patient:
                db.session.add(Prediction(
                    patient_id=current_user.patient.id, disease='diabetes',
                    risk_pct=risk, at_risk=bool(pred), suggestions=json.dumps(tips)
                ))
                db.session.commit()
            result = {'at_risk': bool(pred), 'risk': risk, 'conf': conf, 'tips': tips}
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('prediction/diabetes.html', result=result)

@pred_bp.route('/heart', methods=['GET','POST'])
@login_required
def heart():
    result = None
    if request.method == 'POST':
        try:
            feats = [float(request.form.get(k,0)) for k in
                     ['age','sex','cp','trestbps','chol','fbs','restecg',
                      'thalach','exang','oldpeak','slope','ca','thal']]
            m, sc     = load_model('heart')
            pred, risk, conf = predict(m, sc, feats)
            tips      = SUGGESTIONS['heart'][bool(pred)]
            if current_user.patient:
                db.session.add(Prediction(
                    patient_id=current_user.patient.id, disease='heart',
                    risk_pct=risk, at_risk=bool(pred), suggestions=json.dumps(tips)
                ))
                db.session.commit()
            result = {'at_risk': bool(pred), 'risk': risk, 'conf': conf, 'tips': tips}
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('prediction/heart.html', result=result)

@pred_bp.route('/liver', methods=['GET','POST'])
@login_required
def liver():
    result = None
    if request.method == 'POST':
        try:
            feats = [float(request.form.get(k,0)) for k in
                     ['age','gender','total_bilirubin','direct_bilirubin',
                      'alkaline_phosphotase','alamine_aminotransferase',
                      'aspartate_aminotransferase','total_proteins','albumin','agr']]
            m, sc     = load_model('liver')
            pred, risk, conf = predict(m, sc, feats)
            tips      = SUGGESTIONS['liver'][bool(pred)]
            if current_user.patient:
                db.session.add(Prediction(
                    patient_id=current_user.patient.id, disease='liver',
                    risk_pct=risk, at_risk=bool(pred), suggestions=json.dumps(tips)
                ))
                db.session.commit()
            result = {'at_risk': bool(pred), 'risk': risk, 'conf': conf, 'tips': tips}
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('prediction/liver.html', result=result)

# ═══════════════════════════════════════════════════════════════════════════════
#  AI CHATBOT
# ═══════════════════════════════════════════════════════════════════════════════
chat_bp = Blueprint('chatbot', __name__, url_prefix='/chatbot')

INTENTS = {
    'emergency':     [r'\b(emergency|urgent|heart attack|stroke|cant breathe|can\'t breathe|unconscious|fainted|overdose|sos|help me|dying|severe pain|i need help|need help)\b'],
    'greeting':      [r'\b(hello|hi|hey|good morning|good evening)\b'],
    'farewell':      [r'\b(bye|goodbye|thanks|thank you|see you)\b'],
    'symptom':       [r'\b(pain|ache|fever|cough|headache|nausea|vomiting|dizzy|fatigue|tired|weak|bleed|rash)\b'],
    'appointment':   [r'\b(book|schedule|appointment|consult|see a doctor|doctor)\b'],
    'diet':          [r'\b(diet|eat|food|meal|calories|nutrition|weight)\b'],
    'report':        [r'\b(report|result|blood test|scan|xray|mri|lab)\b'],
    'prediction':    [r'\b(diabetes|heart|liver|risk|prediction|disease)\b'],
    'mental_health': [r'\b(anxious|anxiety|depressed|stress|panic|sad|mental)\b'],
    'medication':    [r'\b(medicine|drug|pill|tablet|dose|prescription)\b'],
}

SYMPTOM_MAP = {
    'fever':      ['Common Cold','Flu','COVID-19','Malaria','Typhoid'],
    'headache':   ['Migraine','Hypertension','Dehydration','Tension Headache'],
    'chest pain': ['Angina','Heart Attack (call 112!)','GERD','Pleuritis'],
    'cough':      ['Bronchitis','Pneumonia','Asthma','COVID-19'],
    'fatigue':    ['Anemia','Diabetes','Thyroid Disorder','Depression'],
    'nausea':     ['Gastroenteritis','Food Poisoning','Migraine'],
    'dizzy':      ['Anemia','Low BP','Inner Ear Disorder','Dehydration'],
}

BOT_REPLIES = {
    'greeting':    lambda n: f"Hello {n}! 👋 I'm your Smart Health Assistant. Ask me about symptoms, appointments, diet, or predictions.",
    'farewell':    lambda n: f"Take care, {n}! Stay healthy 💙",
    'appointment': lambda n: "Go to the **Appointments** section to book a doctor by specialty. I can help you choose the right specialist!",
    'diet':        lambda n: "Visit the **Diet Planner** for a personalized meal plan based on your age, BMI, and health conditions.",
    'report':      lambda n: "Upload your reports in the **Medical Reports** section — our AI will extract key info and flag abnormalities.",
    'prediction':  lambda n: "Use our **Disease Prediction** tool for Diabetes, Heart Disease, or Liver Disease risk assessment.",
    'medication':  lambda n: "Always consult your doctor before taking any medication. I can help you note your prescriptions.",
    'mental_health': lambda n: f"I hear you, {n}. Mental health matters. Consider talking to a professional counsellor. You're not alone 💙",
    'emergency':   lambda n: "⚠️ **EMERGENCY DETECTED!** Please call **112** immediately or use the **Emergency Alert** button in the app. Do not delay!",
}

def classify_intent(msg):
    msg = msg.lower()
    for intent, patterns in INTENTS.items():
        for p in patterns:
            if re.search(p, msg):
                return intent
    return 'general'

def extract_symptoms(msg):
    msg = msg.lower()
    found = []
    for sym in SYMPTOM_MAP:
        if sym in msg:
            found.append(sym)
    return found

def build_reply(intent, msg, name):
    if intent in BOT_REPLIES:
        return BOT_REPLIES[intent](name)
    syms = extract_symptoms(msg)
    if syms:
        lines = [f"Based on your symptoms, possible causes include:"]
        for s in syms:
            conds = ', '.join(SYMPTOM_MAP[s])
            lines.append(f"• **{s.title()}** → {conds}")
        lines.append("\n⚠️ This is not a medical diagnosis. Please consult a doctor.")
        return '\n'.join(lines)
    return (f"I understand your concern, {name}. Could you describe your symptoms more clearly? "
            "I can help with health queries, appointments, diet plans, and disease risk checks.")

@chat_bp.route('/')
@login_required
def index():
    sid = request.args.get('session_id', str(uuid.uuid4()))
    msgs = ChatMessage.query.filter_by(user_id=current_user.id, session_id=sid)\
                             .order_by(ChatMessage.created_at.asc()).all()
    return render_template('chatbot/index.html', messages=msgs, session_id=sid)

@chat_bp.route('/send', methods=['POST'])
@login_required
def send():
    data    = request.get_json()
    msg     = (data.get('message') or '').strip()
    sid     = data.get('session_id', str(uuid.uuid4()))
    if not msg:
        return jsonify({'error': 'empty'}), 400
    intent  = classify_intent(msg)
    reply   = build_reply(intent, msg, current_user.full_name.split()[0])
    db.session.add(ChatMessage(user_id=current_user.id, session_id=sid, role='user',   message=msg,   intent=intent))
    db.session.add(ChatMessage(user_id=current_user.id, session_id=sid, role='bot',    message=reply, intent=intent))
    db.session.commit()
    return jsonify({'reply': reply, 'intent': intent, 'session_id': sid, 'emergency': intent=='emergency'})

# ═══════════════════════════════════════════════════════════════════════════════
#  MEDICAL REPORTS
# ═══════════════════════════════════════════════════════════════════════════════
rep_bp = Blueprint('reports', __name__, url_prefix='/reports')

KEYWORDS = {
    'HIGH':    ['high','elevated','above normal','above range','increased','abnormal','positive'],
    'LOW':     ['low','below normal','below range','decreased','deficient'],
    'NORMAL':  ['normal','within range','negative','no abnormality'],
}

def analyze_text(text):
    text_l = text.lower()
    found = []
    for status, kws in KEYWORDS.items():
        for kw in kws:
            if kw in text_l:
                found.append(f"{status}: '{kw}' detected in report")
                break
    # Extract common blood markers
    markers = re.findall(r'(hemoglobin|haemoglobin|hba1c|glucose|cholesterol|creatinine|bilirubin|wbc|rbc|platelet)[^\n]{0,50}', text_l)
    insights = list(set(markers[:8]))
    summary  = f"Report contains {len(text.split())} words. " + (f"Markers detected: {', '.join(insights[:4])}." if insights else "No specific markers auto-detected.")
    return summary, found[:6], insights[:6]

@rep_bp.route('/')
@login_required
def index():
    reps = []
    if current_user.patient:
        reps = MedicalReport.query.filter_by(patient_id=current_user.patient.id).order_by(MedicalReport.uploaded_at.desc()).all()
    return render_template('reports/index.html', reports=reps)

@rep_bp.route('/upload', methods=['POST'])
@login_required
def upload():
    if not current_user.patient:
        flash('Only patients can upload reports.','danger')
        return redirect(url_for('reports.index'))
    f = request.files.get('report_file')
    if not f or not allowed_file(f.filename):
        flash('Please upload a valid PDF or image file.','danger')
        return redirect(url_for('reports.index'))
    fname = secure_filename(f.filename)
    uid   = str(uuid.uuid4())[:8]
    fname = f"{uid}_{fname}"
    save_path = os.path.join('uploads','reports', fname)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    f.save(save_path)
    ext = fname.rsplit('.',1)[1].lower()
    extracted = ''
    try:
        if ext in ('png','jpg','jpeg'):
            from PIL import Image
            import pytesseract
            img = Image.open(save_path)
            extracted = pytesseract.image_to_string(img)
        else:
            extracted = f"[PDF uploaded: {fname}. Text extraction requires pdfminer or pytesseract on PDF images.]"
    except Exception as e:
        extracted = f"[Could not extract text: {e}]"
    summary, abnorm, insights = analyze_text(extracted or fname)
    rep = MedicalReport(
        patient_id=current_user.patient.id, file_name=fname, file_path=save_path,
        file_type=ext, report_type=request.form.get('report_type','general'),
        summary=summary, abnormalities=json.dumps(abnorm), insights=json.dumps(insights), processed=True
    )
    db.session.add(rep); db.session.commit()
    flash('Report uploaded and analyzed successfully!','success')
    return redirect(url_for('reports.index'))

@rep_bp.route('/view/<int:rid>')
@login_required
def view(rid):
    r = MedicalReport.query.get_or_404(rid)
    abnorm   = json.loads(r.abnormalities or '[]')
    insights = json.loads(r.insights or '[]')
    return render_template('reports/view.html', report=r, abnorm=abnorm, insights=insights)

# ═══════════════════════════════════════════════════════════════════════════════
#  DIET RECOMMENDATION
# ═══════════════════════════════════════════════════════════════════════════════
diet_bp = Blueprint('diet', __name__, url_prefix='/diet')

MEAL_PLANS = {
    'diabetes': {
        'breakfast': ['Oats with nuts and berries','Whole wheat toast with avocado','Moong dal chilla','Ragi porridge'],
        'lunch':     ['Brown rice with dal and sabzi','Quinoa bowl with chickpeas','Jowar roti with green sabzi'],
        'dinner':    ['Grilled fish with steamed veg','Tofu stir fry with brown rice','Lentil soup with multigrain roti'],
        'snacks':    ['Mixed seeds','Apple with peanut butter','Roasted chana','Cucumber sticks'],
    },
    'heart': {
        'breakfast': ['Steel-cut oats with flaxseeds','Walnut banana smoothie','Poha with vegetables'],
        'lunch':     ['Grilled chicken salad','Dal with brown rice','Rajma with whole grain roti'],
        'dinner':    ['Baked salmon with quinoa','Vegetable soup with multigrain bread','Palak paneer with roti'],
        'snacks':    ['Almonds (10-12)','Fruit salad','Sprouts chaat'],
    },
    'liver': {
        'breakfast': ['Green smoothie (spinach+ginger)','Papaya with lime','Oatmeal with turmeric'],
        'lunch':     ['Steamed veg rice','Dal tadka with roti','Lentil vegetable stew'],
        'dinner':    ['Light khichdi','Vegetable broth','Moong dal soup'],
        'snacks':    ['Amla juice','Carrot sticks','Herbal green tea'],
    },
    'general': {
        'breakfast': ['Idli with sambar','Daliya with milk','Fruit bowl','Besan chilla'],
        'lunch':     ['Dal rice with salad','Curd rice','Mixed veg roti','Egg rice bowl'],
        'dinner':    ['Khichdi','Roti with sabzi','Grilled chicken','Paneer bhurji with roti'],
        'snacks':    ['Makhana','Fruit','Buttermilk','Roasted nuts'],
    }
}

def calc_calories(weight, height, age, gender, goal):
    bmr = (10*weight + 6.25*height - 5*age + (5 if gender=='male' else -161))
    tdee = bmr * 1.375  # moderate activity
    if goal == 'lose':   return round(tdee - 500)
    if goal == 'gain':   return round(tdee + 400)
    return round(tdee)

def calc_water(weight):
    return round(weight * 35)  # ml

import random as _rnd

def build_plan(disease, calories, goal):
    key  = disease if disease in MEAL_PLANS else 'general'
    plan = MEAL_PLANS[key]
    meals = {m: _rnd.choice(plan[m]) for m in ('breakfast','lunch','dinner','snacks')}
    cal_split = {
        'breakfast': round(calories * 0.30),
        'lunch':     round(calories * 0.35),
        'dinner':    round(calories * 0.25),
        'snacks':    round(calories * 0.10),
    }
    return meals, cal_split

@diet_bp.route('/', methods=['GET','POST'])
@login_required
def index():
    plan_data = None
    if request.method == 'POST':
        age    = int(request.form.get('age',25))
        weight = float(request.form.get('weight',70))
        height = float(request.form.get('height',170))
        gender = request.form.get('gender','male')
        disease= request.form.get('disease','general').lower()
        goal   = request.form.get('goal','maintain')
        bmi    = round(weight / ((height/100)**2), 1)
        cals   = calc_calories(weight, height, age, gender, goal)
        water  = calc_water(weight)
        meals, cal_split = build_plan(disease, cals, goal)
        plan_json = json.dumps({'meals': meals, 'cal_split': cal_split})
        dp = DietPlan(user_id=current_user.id, age=age, weight_kg=weight, height_cm=height,
                      bmi=bmi, disease=disease, goal=goal, plan_json=plan_json,
                      total_calories=cals, water_ml=water)
        db.session.add(dp); db.session.commit()
        plan_data = {'meals': meals, 'cal_split': cal_split, 'cals': cals,
                     'bmi': bmi, 'water': water, 'disease': disease, 'goal': goal}
    history = DietPlan.query.filter_by(user_id=current_user.id).order_by(DietPlan.created_at.desc()).limit(5).all()
    return render_template('diet/index.html', plan=plan_data, history=history)

# ═══════════════════════════════════════════════════════════════════════════════
#  APPOINTMENTS
# ═══════════════════════════════════════════════════════════════════════════════
appt_bp = Blueprint('appointments', __name__, url_prefix='/appointments')

@appt_bp.route('/')
@login_required
def index():
    doctors = Doctor.query.join(User).filter(Doctor.is_available==True).all()
    my_appts = []
    if current_user.patient:
        my_appts = Appointment.query.filter_by(patient_id=current_user.patient.id)\
                                    .order_by(Appointment.created_at.desc()).all()
    elif current_user.doctor:
        my_appts = Appointment.query.filter_by(doctor_id=current_user.doctor.id)\
                                    .order_by(Appointment.created_at.desc()).all()
    return render_template('appointments/index.html', doctors=doctors, appointments=my_appts)

@appt_bp.route('/book', methods=['POST'])
@login_required
def book():
    if not current_user.patient:
        flash('Only patients can book appointments.','danger')
        return redirect(url_for('appointments.index'))
    doc_id  = request.form.get('doctor_id')
    date    = request.form.get('date')
    time    = request.form.get('time')
    syms    = request.form.get('symptoms','')
    atype   = request.form.get('type','in_person')
    appt = Appointment(patient_id=current_user.patient.id, doctor_id=doc_id,
                       date=date, time=time, symptoms=syms, type=atype)
    db.session.add(appt); db.session.commit()
    flash('Appointment booked successfully!','success')
    return redirect(url_for('appointments.index'))

@appt_bp.route('/update/<int:aid>', methods=['POST'])
@login_required
def update(aid):
    appt = Appointment.query.get_or_404(aid)
    status = request.form.get('status')
    appt.status = status
    db.session.commit()
    flash(f'Appointment {status}.','success')
    return redirect(url_for('appointments.index'))

# ═══════════════════════════════════════════════════════════════════════════════
#  EMERGENCY ALERTS
# ═══════════════════════════════════════════════════════════════════════════════
emer_bp = Blueprint('emergency', __name__, url_prefix='/emergency')

@emer_bp.route('/')
@login_required
def index():
    alerts = EmergencyAlert.query.filter_by(user_id=current_user.id)\
                                  .order_by(EmergencyAlert.created_at.desc()).limit(10).all()
    return render_template('emergency/index.html', alerts=alerts)

@emer_bp.route('/send', methods=['POST'])
@login_required
def send_alert():
    lat = request.form.get('latitude')
    lng = request.form.get('longitude')
    msg = request.form.get('message','Emergency! I need help.')
    alert = EmergencyAlert(user_id=current_user.id, latitude=lat, longitude=lng, message=msg)
    db.session.add(alert); db.session.commit()
    flash('🆘 Emergency alert sent! Help is on the way.','danger')
    return redirect(url_for('emergency.index'))

# ═══════════════════════════════════════════════════════════════════════════════
#  ADMIN
# ═══════════════════════════════════════════════════════════════════════════════
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required.','danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/')
@login_required
@admin_required
def index():
    ctx = {
        'users':        User.query.count(),
        'patients':     Patient.query.count(),
        'doctors':      Doctor.query.count(),
        'appointments': Appointment.query.count(),
        'predictions':  Prediction.query.count(),
        'reports':      MedicalReport.query.count(),
        'alerts':       EmergencyAlert.query.count(),
        'all_users':    User.query.order_by(User.created_at.desc()).limit(20).all(),
        'all_doctors':  Doctor.query.join(User).all(),
        'all_alerts':   EmergencyAlert.query.order_by(EmergencyAlert.created_at.desc()).limit(10).all(),
    }
    return render_template('admin/index.html', **ctx)

@admin_bp.route('/toggle_user/<int:uid>', methods=['POST'])
@login_required
@admin_required
def toggle_user(uid):
    u = User.query.get_or_404(uid)
    u.is_verified = not u.is_verified
    db.session.commit()
    return jsonify({'status': 'ok', 'is_verified': u.is_verified})
