from pathlib import Path
from datetime import datetime
import json, sqlite3, time
import numpy as np
import pandas as pd
import streamlit as st
import joblib
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, VotingClassifier

APP_DIR = Path(__file__).parent
MODEL_PATH = APP_DIR / 'trained_model.joblib'
META_PATH = APP_DIR / 'model_metadata.json'
DB_PATH = APP_DIR / 'experiments.db'

SYMPTOMS = {
    'low_mood': 'Feeling sad, low, or empty',
    'loss_interest': 'Less interest or pleasure in usual activities',
    'worry': 'Excessive worry or feeling on edge',
    'sleep': 'Sleep difficulties or changes in sleep',
    'energy': 'Low energy or unusual tiredness',
    'concentration': 'Difficulty concentrating or making decisions',
    'appetite': 'Changes in appetite',
    'worthlessness': 'Feeling worthless or excessive guilt',
    'panic': 'Sudden intense fear or panic-like episodes',
    'social_withdrawal': 'Withdrawing from friends, family, or activities',
}
FEATURES = list(SYMPTOMS.keys())
SCALE = {'Not at all': 0, 'A few days': 1, 'More than half the days': 2, 'Nearly every day': 3}

st.set_page_config(page_title='Mental Health Symptom Checker', page_icon='🧠', layout='wide')
st.markdown('''<style>
.block-container{padding-top:1.8rem;max-width:1200px}.hero{padding:1.4rem 1.6rem;border-radius:16px;background:linear-gradient(120deg,#12345a,#246b86);color:white;margin-bottom:1rem}
.small-muted{color:#64748b;font-size:.9rem}.stButton>button{border-radius:9px;font-weight:600}
</style>''', unsafe_allow_html=True)


def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute('''CREATE TABLE IF NOT EXISTS experiments(id INTEGER PRIMARY KEY, created_at TEXT, dataset TEXT, target TEXT, model TEXT, accuracy REAL, precision REAL, recall REAL, f1 REAL, rows INTEGER)''')


def save_experiment(dataset, target, model, metrics, rows):
    with sqlite3.connect(DB_PATH) as con:
        con.execute('INSERT INTO experiments(created_at,dataset,target,model,accuracy,precision,recall,f1,rows) VALUES(?,?,?,?,?,?,?,?,?)',
                    (datetime.now().isoformat(timespec='seconds'), dataset, target, model, metrics['Accuracy'], metrics['Precision'], metrics['Recall'], metrics['F1-score'], rows))


def load_model():
    if MODEL_PATH.exists() and META_PATH.exists():
        try:
            return joblib.load(MODEL_PATH), json.loads(META_PATH.read_text())
        except Exception:
            return None, None
    return None, None


def safety_box():
    st.error('**If you may act on thoughts of suicide or self-harm, or cannot keep yourself safe:** please seek immediate in-person help now. Contact your local emergency number or go to the nearest emergency department. If possible, tell someone you trust and stay with them. This tool cannot provide crisis support.')

init_db()
st.sidebar.title('🧠 MindCheck')
st.sidebar.caption('Mental health research prototype')
page = st.sidebar.radio('Navigation', ['Symptom Checker', 'Research Dashboard', 'Train & Evaluate', 'Experiment History', 'About & Safety'])
st.sidebar.divider()
st.sidebar.caption('Research prototype • Not a medical device')

model, metadata = load_model()

if page == 'Symptom Checker':
    st.markdown('<div class="hero"><h1>How have you been feeling?</h1><p>Answer a few questions about recent experiences. Your answers are used only to generate a research-model estimate in this session.</p></div>', unsafe_allow_html=True)
    st.warning('This is **not a diagnostic test**. It cannot determine whether you have a mental health condition. It does not replace assessment by a qualified professional.')
    st.write('For each item, choose how often you experienced it during the **past two weeks**. You may skip any question.')
    with st.form('symptom_form'):
        answers = {}
        cols = st.columns(2)
        for i, (key, label) in enumerate(SYMPTOMS.items()):
            with cols[i % 2]:
                choice = st.selectbox(label, ['Choose an answer'] + list(SCALE.keys()), key=f'q_{key}')
                if choice != 'Choose an answer': answers[key] = SCALE[choice]
        st.divider()
        st.markdown('**Safety check**')
        risk = st.radio('Are you having thoughts of suicide or hurting yourself right now?', ['Prefer not to answer', 'No', 'Yes'], index=0)
        submitted = st.form_submit_button('Review my responses', type='primary', use_container_width=True)
    if submitted:
        if risk == 'Yes':
            safety_box()
            st.info('We will not run a model prediction for this response. Please prioritize immediate human support.')
        elif risk == 'Prefer not to answer':
            st.info('The safety question was not answered. No prediction was generated. You can still seek support from a trusted person or qualified professional.')
        elif len(answers) < len(FEATURES):
            st.warning(f'Please answer all {len(FEATURES)} symptom questions to use the research model. You answered {len(answers)}.')
        elif model is None:
            st.warning('No trained research model is available yet. A researcher must first train and validate a model using a suitable symptom dataset in **Train & Evaluate**.')
        else:
            x = pd.DataFrame([[answers[f] for f in metadata['features']]], columns=metadata['features'])
            try:
                prediction = model.predict(x)[0]
                st.subheader('Research model output')
                st.success(f'Predicted dataset category: **{prediction}**')
                st.caption(f"Model: {metadata['model_name']} • Trained: {metadata['trained_at']}")
                st.warning('This is a statistical classification from the training dataset, not a diagnosis, risk assessment, or probability that you have a condition. The model may be inaccurate or biased. Please discuss concerns with a qualified mental health professional.')
                st.write('Your answers are not saved to the experiment history by this app.')
            except Exception as e:
                st.error(f'Could not generate an estimate: {e}')

elif page == 'Research Dashboard':
    st.title('Research Dashboard')
    st.caption('Overview of model availability and locally recorded experiments.')
    with sqlite3.connect(DB_PATH) as con: hist = pd.read_sql_query('SELECT * FROM experiments ORDER BY id DESC', con)
    a,b,c = st.columns(3)
    a.metric('Trained model', 'Available' if model is not None else 'Not trained')
    b.metric('Experiments recorded', len(hist))
    c.metric('Current model', metadata['model_name'] if metadata else '—')
    if model is not None:
        st.info(f"Current model was trained on **{metadata.get('dataset','dataset')}** with target **{metadata.get('target','—')}**. Training date: {metadata.get('trained_at','—')}.")
    else:
        st.info('Upload a suitable labeled symptom dataset and train a model to enable the symptom checker.')
    if not hist.empty:
        st.subheader('Recent model evaluations')
        st.dataframe(hist.drop(columns=['id']), use_container_width=True, hide_index=True)
        st.subheader('F1-score by experiment')
        chart = hist.head(15).copy(); chart['Experiment'] = chart['model'] + ' • ' + chart['created_at'].str.slice(0,10)
        st.bar_chart(chart.set_index('Experiment')['f1'])

elif page == 'Train & Evaluate':
    st.title('Train and evaluate models')
    st.warning('Only use datasets you are authorized to use, with documented provenance and appropriate consent/ethics approval. Do not upload identifiable personal health information.')
    st.markdown('The training dataset must contain the ten symptom feature columns listed below, encoded as integers **0–3**, plus a target column containing the dataset categories. The questionnaire and dataset must measure the same concepts.')
    with st.expander('Required feature columns'):
        st.code(', '.join(FEATURES))
        st.write('0 = Not at all, 1 = A few days, 2 = More than half the days, 3 = Nearly every day.')
    uploaded = st.file_uploader('Upload a labeled symptom CSV', type=['csv'])
    if uploaded:
        try:
            df = pd.read_csv(uploaded)
            st.write(f'Dataset shape: {df.shape[0]} rows × {df.shape[1]} columns')
            st.dataframe(df.head(10), use_container_width=True)
            missing = [f for f in FEATURES if f not in df.columns]
            if missing: st.error('Missing required symptom columns: ' + ', '.join(missing))
            else:
                target = st.selectbox('Select target label column', [c for c in df.columns if c not in FEATURES])
                st.caption('Choose a target label supported by the dataset documentation. Avoid using labels that imply a clinical diagnosis unless the dataset and intended use have been properly validated.')
                selected = st.multiselect('Algorithms', ['Logistic Regression', 'Random Forest', 'XGBoost', 'Ensemble Learning'], default=['Logistic Regression','Random Forest'])
                test_size = st.slider('Test data proportion', 0.1, 0.4, 0.2, 0.05)
                optimize = st.checkbox('Optimize Random Forest using randomized search (may take longer)')
                if st.button('Train and evaluate', type='primary', disabled=(not selected)):
                    work = df[FEATURES + [target]].copy()
                    for f in FEATURES:
                        work[f] = pd.to_numeric(work[f], errors='coerce')
                    work[target] = work[target].astype('string').str.strip()
                    work = work.dropna(subset=[target])
                    work = work[work[target] != '']
                    invalid = {f: sorted(set(work[f].dropna().unique()) - {0,1,2,3}) for f in FEATURES}
                    invalid = {k:v for k,v in invalid.items() if v}
                    if invalid:
                        st.error(f'Features must use 0–3 encoding. Invalid values: {invalid}')
                    elif work[target].nunique() < 2:
                        st.error('The target must contain at least two categories.')
                    elif work[target].value_counts().min() < 2:
                        st.error('Each target category needs at least two records for a stratified train/test split.')
                    else:
                        X, y = work[FEATURES], work[target].astype(str)
                        Xtr, Xte, ytr, yte = train_test_split(X,y,test_size=test_size,random_state=42,stratify=y)
                        base = {
                            'Logistic Regression': Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler()),('model',LogisticRegression(max_iter=2000,class_weight='balanced'))]),
                            'Random Forest': Pipeline([('imputer',SimpleImputer(strategy='median')),('model',RandomForestClassifier(n_estimators=300,random_state=42,class_weight='balanced'))])
                        }
                        try:
                            from xgboost import XGBClassifier
                            if y.nunique() == 2:
                                xgb = XGBClassifier(n_estimators=250,max_depth=4,learning_rate=0.05,subsample=0.9,colsample_bytree=0.9,eval_metric='logloss',random_state=42)
                            else:
                                xgb = XGBClassifier(n_estimators=250,max_depth=4,learning_rate=0.05,subsample=0.9,colsample_bytree=0.9,objective='multi:softprob',num_class=y.nunique(),eval_metric='mlogloss',random_state=42)
                            base['XGBoost'] = Pipeline([('imputer',SimpleImputer(strategy='median')),('model',xgb)])
                        except Exception:
                            st.info('XGBoost is not installed or unavailable; that option will be skipped.')
                        fitted, records = {}, []
                        for name in selected:
                            if name == 'Ensemble Learning': continue
                            if name not in base:
                                st.warning(f'{name} unavailable; skipped.'); continue
                            estimator = base[name]
                            if name == 'Random Forest' and optimize:
                                search = RandomizedSearchCV(estimator, {'model__n_estimators':[150,250,400], 'model__max_depth':[None,5,10,20], 'model__min_samples_split':[2,5,10], 'model__min_samples_leaf':[1,2,4]}, n_iter=10, scoring='f1_weighted', cv=3, random_state=42, n_jobs=-1)
                                estimator = search
                            start = time.perf_counter(); estimator.fit(Xtr,ytr); elapsed = time.perf_counter()-start
                            pred = estimator.predict(Xte)
                            metrics = {'Accuracy':accuracy_score(yte,pred),'Precision':precision_score(yte,pred,average='weighted',zero_division=0),'Recall':recall_score(yte,pred,average='weighted',zero_division=0),'F1-score':f1_score(yte,pred,average='weighted',zero_division=0),'Execution time (s)':elapsed}
                            fitted[name] = estimator
                            records.append({'Algorithm':name,**metrics})
                            st.write(f'**{name}**'); st.write(metrics)
                            save_experiment(uploaded.name,target,name,metrics,len(work))
                        if 'Ensemble Learning' in selected:
                            available = [n for n in ['Logistic Regression','Random Forest','XGBoost'] if n in fitted]
                            if len(available) >= 2:
                                voting = VotingClassifier(estimators=[(f'm{i}',fitted[n].best_estimator_ if hasattr(fitted[n],'best_estimator_') else fitted[n]) for i,n in enumerate(available)], voting='hard')
                                start=time.perf_counter(); voting.fit(Xtr,ytr); elapsed=time.perf_counter()-start
                                pred=voting.predict(Xte)
                                metrics={'Accuracy':accuracy_score(yte,pred),'Precision':precision_score(yte,pred,average='weighted',zero_division=0),'Recall':recall_score(yte,pred,average='weighted',zero_division=0),'F1-score':f1_score(yte,pred,average='weighted',zero_division=0),'Execution time (s)':elapsed}
                                fitted['Ensemble Learning']=voting; records.append({'Algorithm':'Ensemble Learning',**metrics}); save_experiment(uploaded.name,target,'Ensemble Learning',metrics,len(work))
                            else: st.warning('Ensemble requires at least two successfully trained base models.')
                        if records:
                            results=pd.DataFrame(records).sort_values('F1-score',ascending=False)
                            st.subheader('Evaluation results'); st.dataframe(results,use_container_width=True,hide_index=True)
                            st.bar_chart(results.set_index('Algorithm')[['Accuracy','Precision','Recall','F1-score']])
                            best=results.iloc[0]['Algorithm']; final_model=fitted[best]
                            joblib.dump(final_model,MODEL_PATH)
                            META_PATH.write_text(json.dumps({'model_name':best,'features':FEATURES,'target':target,'dataset':uploaded.name,'trained_at':datetime.now().isoformat(timespec='minutes'),'label_classes':[str(x) for x in sorted(y.unique())]},indent=2))
                            st.success(f'{best} saved as the active model for the symptom checker.')
                            st.download_button('Download evaluation results CSV',results.to_csv(index=False).encode(), 'model_evaluation_results.csv','text/csv')
                            st.subheader('Confusion matrix for best model')
                            ypred=final_model.predict(Xte); labels=sorted(y.unique()); cm=confusion_matrix(yte,ypred,labels=labels)
                            st.dataframe(pd.DataFrame(cm,index=labels,columns=labels),use_container_width=True)
                            st.caption('Metrics are estimates from this particular train/test split. They do not establish clinical validity or real-world safety.')
        except Exception as e: st.error(f'Unable to read or process the CSV: {e}')

elif page == 'Experiment History':
    st.title('Experiment History')
    with sqlite3.connect(DB_PATH) as con: hist=pd.read_sql_query('SELECT * FROM experiments ORDER BY id DESC',con)
    if hist.empty: st.info('No experiments have been recorded yet.')
    else:
        st.dataframe(hist.drop(columns=['id']),use_container_width=True,hide_index=True)
        st.download_button('Download history CSV',hist.to_csv(index=False).encode(),'experiment_history.csv','text/csv')

else:
    st.title('About & Safety')
    st.markdown('''### Purpose
This application is an academic research prototype for exploring how selected machine-learning classifiers perform on symptom-related datasets. It is not a medical device and has not been clinically validated.

### Important limitations
- A model output is a dataset category, not a diagnosis or a probability of having a disorder.
- Accuracy depends on the dataset, labels, population, collection method, and validation design.
- The questionnaire is an illustrative interface, not a validated screening instrument.
- Do not use this application to make treatment, medication, employment, insurance, or other high-impact decisions.
- Do not enter names, contact details, or other identifying information.
- The local experiment database stores model evaluation metadata, not questionnaire answers.

### Getting help
If symptoms are distressing, persistent, or affecting daily life, consider speaking with a licensed mental health professional. If you are in immediate danger or may harm yourself, contact local emergency services or go to the nearest emergency department now.

### Data handling
The app runs locally on the computer where it is started. Uploaded datasets are processed in the running session; trained model and experiment metadata are saved in this project folder. Protect this folder and delete it securely when no longer needed.''')
