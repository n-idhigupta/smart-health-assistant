"""
Train all 3 ML models and save to ml_models/
Run: python train_models.py
"""
import os, numpy as np, joblib
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, roc_auc_score

os.makedirs('ml_models', exist_ok=True)

def save(model, scaler, name):
    joblib.dump(model,  f'ml_models/{name}_model.joblib')
    joblib.dump(scaler, f'ml_models/{name}_scaler.joblib')
    print(f'  ✅ {name} model saved')

# ── Diabetes ──────────────────────────────────────────────────────────────────
def train_diabetes():
    print('\n🩸 Training Diabetes model...')
    np.random.seed(42); n = 2000
    preg = np.random.randint(0,15,n)
    gluc = np.random.normal(120,35,n).clip(50,280)
    bp   = np.random.normal(70,12,n).clip(40,180)
    skin = np.random.normal(25,10,n).clip(0,90)
    ins  = np.random.normal(80,60,n).clip(0,850)
    bmi  = np.random.normal(28,7,n).clip(10,60)
    dpf  = np.random.exponential(0.4,n).clip(0.05,2.5)
    age  = np.random.randint(18,80,n)

    # realistic label
    score = (gluc>126)*2 + (bmi>30)*1.5 + (age>45)*1 + (dpf>0.5)*0.5 + (ins>200)*0.5
    noise = np.random.normal(0,0.4,n)
    y = (score + noise > 3).astype(int)

    X = np.column_stack([preg,gluc,bp,skin,ins,bmi,dpf,age])
    X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)
    sc = StandardScaler(); X_tr=sc.fit_transform(X_tr); X_te=sc.transform(X_te)
    m = RandomForestClassifier(n_estimators=200,max_depth=10,random_state=42,n_jobs=-1)
    m.fit(X_tr,y_tr)
    print('  ',classification_report(y_te,m.predict(X_te),target_names=['No Risk','At Risk']))
    save(m,sc,'diabetes')

# ── Heart Disease ─────────────────────────────────────────────────────────────
def train_heart():
    print('\n❤️  Training Heart Disease model...')
    np.random.seed(0); n = 2000
    age  = np.random.randint(30,80,n)
    sex  = np.random.randint(0,2,n)
    cp   = np.random.randint(0,4,n)
    tbps = np.random.normal(130,20,n).clip(80,220)
    chol = np.random.normal(240,50,n).clip(100,560)
    fbs  = np.random.randint(0,2,n)
    ecg  = np.random.randint(0,3,n)
    hr   = np.random.normal(150,25,n).clip(70,210)
    exang= np.random.randint(0,2,n)
    op   = np.random.exponential(1.2,n).clip(0,8)
    slope= np.random.randint(0,3,n)
    ca   = np.random.randint(0,5,n)
    thal = np.random.randint(0,4,n)

    score = (chol>260)*2 + (age>55)*1.5 + (tbps>140)*1 + (cp==3)*1.5 + (exang==1)*1
    noise = np.random.normal(0,0.5,n)
    y = (score + noise > 3.5).astype(int)

    X = np.column_stack([age,sex,cp,tbps,chol,fbs,ecg,hr,exang,op,slope,ca,thal])
    X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)
    sc = StandardScaler(); X_tr=sc.fit_transform(X_tr); X_te=sc.transform(X_te)
    m = GradientBoostingClassifier(n_estimators=150,learning_rate=0.1,max_depth=5,random_state=42)
    m.fit(X_tr,y_tr)
    print('  ',classification_report(y_te,m.predict(X_te),target_names=['No Risk','At Risk']))
    save(m,sc,'heart')

# ── Liver Disease ─────────────────────────────────────────────────────────────
def train_liver():
    print('\n🫀 Training Liver Disease model...')
    np.random.seed(7); n = 2000
    age  = np.random.randint(20,75,n)
    gen  = np.random.randint(0,2,n)
    tb   = np.random.exponential(1.5,n).clip(0.1,20)
    db   = np.random.exponential(0.5,n).clip(0.0,12)
    alp  = np.random.normal(200,80,n).clip(30,800)
    alt  = np.random.exponential(40,n).clip(5,500)
    ast  = np.random.exponential(50,n).clip(5,600)
    tp   = np.random.normal(6.8,1.0,n).clip(2,10)
    alb  = np.random.normal(3.6,0.7,n).clip(0.5,6)
    agr  = np.random.normal(1.0,0.4,n).clip(0.1,3)

    score = (tb>2)*2 + (alt>80)*2 + (ast>80)*1.5 + (alp>300)*1
    noise = np.random.normal(0,0.4,n)
    y = (score + noise > 3).astype(int)

    X = np.column_stack([age,gen,tb,db,alp,alt,ast,tp,alb,agr])
    X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)
    sc = StandardScaler(); X_tr=sc.fit_transform(X_tr); X_te=sc.transform(X_te)
    m = RandomForestClassifier(n_estimators=200,max_depth=8,random_state=42,n_jobs=-1)
    m.fit(X_tr,y_tr)
    print('  ',classification_report(y_te,m.predict(X_te),target_names=['No Risk','At Risk']))
    save(m,sc,'liver')

if __name__ == '__main__':
    print('🏥 Smart AI Health Assistant — Training ML Models')
    train_diabetes()
    train_heart()
    train_liver()
    print('\n✅ All 3 models trained and saved to ml_models/')
