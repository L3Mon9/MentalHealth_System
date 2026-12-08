from pathlib import Path
from datetime import datetime
import json
import sqlite3
import joblib
import pandas as pd
import streamlit as st
from guidance import FEATURES, SYMPTOMS, SOURCES, build_guidance
from training import ALGORITHMS, make_demo_dataset, train_models

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / 'experiments.db'
SCALE = {'Not at all / Hindi': 0, 'A few days / Ilang araw': 1,
         'More than half the days / Madalas': 2, 'Nearly every day / Halos araw-araw': 3}
NAVIGATION = ['Symptom Checker', 'Research Dashboard', 'Train & Evaluate', 'Experiment History', 'About & Safety']
st.set_page_config(page_title='MindCheck | Your next step', page_icon='🌿', layout='wide')
st.markdown('''<style>
.block-container{max-width:1160px;padding-top:2rem;padding-bottom:3rem}
.hero{background:linear-gradient(115deg,#103e42,#17776c);padding:2rem;border-radius:22px;color:#fff;margin-bottom:1.4rem}
.hero h1{color:#fff;font-size:2.5rem;letter-spacing:-.04em;margin:.3rem 0 .7rem}
.hero p{max-width:680px;color:#e4f4ed;font-size:1.05rem}
.eyebrow{font-size:.75rem;letter-spacing:.16em;font-weight:700;color:#bcdfcc}
.stButton>button,.stDownloadButton>button{border-radius:12px;min-height:2.8rem}
div[data-testid="stForm"]{border-radius:18px;padding:1.5rem}
div[data-testid="stMetric"]{border:1px solid #81978d55;padding:1rem;border-radius:14px}
</style>''', unsafe_allow_html=True)


def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute('''CREATE TABLE IF NOT EXISTS experiments(
            id INTEGER PRIMARY KEY, created_at TEXT, dataset TEXT, target TEXT,
            model TEXT, accuracy REAL, precision REAL, recall REAL, f1 REAL, rows INTEGER)''')


def history():
    with sqlite3.connect(DB_PATH) as con:
        return pd.read_sql_query('SELECT * FROM experiments ORDER BY id DESC', con)


def load_metadata(mode):
    path = APP_DIR / f'{mode}_metadata.json'
    try:
        return json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
    except (OSError, ValueError):
        st.warning(f'The {mode} model metadata could not be read. Retrain it from Train & Evaluate.')
        return None


def urgent_help():
    st.error('Please get immediate human support / Humingi agad ng tulong.')
    st.write('If you may hurt yourself or someone else, cannot stay safe, or have a physical emergency, go to the nearest emergency department or contact local emergency services now. Ask someone you trust to stay with you and help you get care. If safe, move away from things you could use to hurt yourself.')
    st.caption('This app cannot assess an emergency. No disorder suggestions or model outputs are generated for this response.')


def report_text(result):
    lines = ['MindCheck — personal discussion summary', 'Educational guidance only; not a diagnosis or treatment plan.',
             f"Duration: {result['duration']}", f"Daily-life impact: {result['impact']}", '',
             'Reported symptoms (past two weeks):']
    lines.extend(f'- {SYMPTOMS[key]}: {value}/3' for key, value in result['answers'].items())
    lines.extend(['', 'Next step:', result['guidance']['next_step'], '', 'Topics to discuss with a clinician:'])
    for card in result['guidance']['cards']:
        lines.extend([card['title'], card['reason'], card['care'], card['source']])
    lines.extend(['', 'General coping ideas:'] + result['guidance']['steps'])
    lines.extend(['', 'No listed topic or low symptom frequency rules out an illness.',
                  'This questionnaire does not cover all mental or physical health conditions.', '', 'Sources:'])
    lines.extend(SOURCES.values())
    return '\n'.join(lines)


init_db()
st.sidebar.title('🌿 MindCheck')
st.sidebar.caption('A little clarity. A practical next step.')
page = st.sidebar.radio('Navigation', NAVIGATION)
st.sidebar.divider()
st.sidebar.caption('Educational mental health prototype. Questionnaire answers are held in this session, not saved to the experiment database.')
if st.sidebar.button('Clear my symptom responses', use_container_width=True):
    for key in list(st.session_state):
        if key.startswith('q_') or key in ['personal_result', 'duration', 'impact', 'risk', 'emergency']:
            del st.session_state[key]
    st.rerun()
if st.sidebar.button('I need urgent help', use_container_width=True):
    st.session_state.pop('personal_result', None)
    urgent_help()
    st.stop()

if page == 'Symptom Checker':
    st.markdown('''<div class="hero"><span class="eyebrow">YOUR WELLBEING, ONE STEP AT A TIME</span>
    <h1>How are you feeling today?</h1><p>Kumusta ang pakiramdam mo? Share what you have noticed,
    learn about symptoms, and find a practical next step.</p></div>''', unsafe_allow_html=True)
    st.info('This tool offers general support and information about possible conditions to discuss with a clinician. It cannot diagnose a disorder, prescribe medicine, or promise a cure. It covers selected mental health symptoms only.')
    st.caption('The questions are illustrative, not a validated screening scale. Guidance is available immediately and does not use a trained research model.')
    with st.form('symptom_form'):
        st.subheader('01 / What have you noticed?')
        st.write('During the **past two weeks**, how often have you experienced each symptom? Select “Not at all” if absent.')
        columns = st.columns(2)
        answers = {}
        for index, (key, label) in enumerate(SYMPTOMS.items()):
            with columns[index % 2]:
                choice = st.selectbox(label, ['Choose an answer'] + list(SCALE), key=f'q_{key}')
                if choice in SCALE:
                    answers[key] = SCALE[choice]
        st.subheader('02 / A little context')
        a, b = st.columns(2)
        duration = a.selectbox('How long have these concerns been present?',
                               ['No current concerns', 'Less than 2 weeks', '2–4 weeks', 'More than a month'], key='duration')
        impact = b.selectbox('Effect on school, work, relationships, or self-care',
                             ['No difficulty', 'Some difficulty', 'A lot of difficulty', 'Unable to manage basic needs'], key='impact')
        st.subheader('03 / Your immediate safety')
        risk = st.radio('Are you thinking about suicide or harming yourself or someone else right now?',
                        ['Prefer not to answer', 'No', 'Yes'], key='risk')
        emergency = st.checkbox('I have an immediate emergency, such as severe chest pain, serious breathing difficulty, or I cannot stay safe.', key='emergency')
        submitted = st.form_submit_button('Show my guidance / Tingnan ang gabay', type='primary', use_container_width=True)
    if submitted:
        st.session_state.pop('personal_result', None)
        if risk == 'Yes' or emergency:
            urgent_help()
        elif risk == 'Prefer not to answer':
            st.info('No personalized interpretation was generated because the safety question was skipped. You can still use the general wellbeing resources in About & Safety or speak with a professional.')
        elif len(answers) != len(FEATURES):
            st.warning(f'Please answer all ten symptom questions. Completed: {len(answers)}/10.')
        else:
            st.session_state.personal_result = {'answers': answers, 'duration': duration, 'impact': impact,
                                                'guidance': build_guidance(answers, duration, impact)}
    if 'personal_result' in st.session_state:
        result = st.session_state.personal_result
        guide = result['guidance']
        st.divider()
        st.header('Your next step')
        st.caption('Based on your last submitted responses. Submit again after changing any answers.')
        st.warning(guide['next_step'])
        topics, actions = st.tabs(['Possible conditions to discuss', 'What you can do today'])
        with topics:
            st.write('These are educational topics triggered by the symptoms you selected. They are not ranked predictions, a diagnosis, or a measure of likelihood. Stress, grief, sleep disruption, physical illness, and medicines can cause overlapping symptoms.')
            for card in guide['cards']:
                with st.container(border=True):
                    st.subheader(card['title'])
                    st.write(card['reason'])
                    st.markdown('**Professional care options**')
                    st.write(card['care'])
                    st.link_button('Read the NIMH information', card['source'])
            if not guide['cards']:
                st.info('No depression or anxiety topic was triggered by these answers. This does not mean that you are healthy or rule out a disorder. Discuss symptoms or concerns with a clinician.')
            st.caption('The app cannot distinguish between disorders or evaluate all health problems. No medicine, dosage, or guaranteed cure is recommended.')
        with actions:
            st.subheader('Small steps for today')
            for step in guide['steps']:
                st.markdown(f'- {step}')
            st.write('These are general coping ideas, not a treatment plan. Professional care may be needed even if self-care helps.')
            st.link_button('Source: NIMH self-care guidance', SOURCES['Self-care and seeking help'])
        st.download_button('Download a summary for your clinician', report_text(result),
                           'mindcheck_personal_summary.txt', 'text/plain', use_container_width=True)
        st.caption('The downloaded file contains sensitive symptom information. Save or share it only where you choose. Use “Clear my symptom responses” to remove the in-app summary.')

elif page == 'Train & Evaluate':
    st.title('Research lab')
    st.caption('Compare classifiers, inspect a holdout evaluation, and export results.')
    st.warning('Research models never generate the personal symptom guidance. Synthetic demonstration metrics do not establish medical accuracy.')
    mode_label = st.radio('Dataset source', ['Synthetic demo (software testing)', 'Upload research CSV'])
    demo = mode_label.startswith('Synthetic')
    mode = 'demo' if demo else 'research'
    df, dataset_name, provenance = None, '', ''
    if demo:
        df = make_demo_dataset()
        dataset_name = 'synthetic_demo.csv'
        provenance = 'Deterministic synthetic generator in training.py; invented pattern labels, no patients or clinical labels.'
        st.info('600 invented examples, three neutral pattern classes. Use this to test the training workflow, not to predict disorders.')
        st.download_button('Download synthetic demo CSV', df.to_csv(index=False), dataset_name, 'text/csv')
    else:
        st.write('Use a licensed, documented dataset whose variables actually match the questionnaire. Do not rename unrelated variables to force compatibility, or upload identifying patient information.')
        st.download_button('Download empty CSV template', (APP_DIR / 'symptom_dataset_template.csv').read_bytes(),
                           'symptom_dataset_template.csv', 'text/csv')
        uploaded = st.file_uploader('Labeled symptom CSV', type=['csv'])
        provenance = st.text_area('Dataset source, license/permission, population, label method, and questionnaire mapping',
                                  help='Required research documentation. Do not enter identifying patient information.')
        acknowledged = st.checkbox('I have permission to use this data and have removed identifying information.')
        if uploaded:
            try:
                df = pd.read_csv(uploaded)
                dataset_name = uploaded.name
            except Exception as exc:
                st.error(f'Cannot read the CSV: {exc}')
    if df is not None:
        st.write(f'{len(df):,} rows · {len(df.columns)} columns')
        with st.expander('Preview and required schema'):
            st.dataframe(df.head(10), hide_index=True, use_container_width=True)
            st.code(', '.join(FEATURES))
            st.write('Every feature must be 0, 1, 2, or 3. No missing values. Add a separate target label column.')
        targets = [name for name in df if name not in FEATURES]
        if not targets:
            st.error('Add a target label column, such as target_label, before training.')
        else:
            target = st.selectbox('Target label', targets)
            selected = st.multiselect('Algorithms', ALGORITHMS, default=ALGORITHMS)
            folds = st.select_slider('Holdout split (approximate test share)', options=[3, 4, 5], value=5,
                                     format_func=lambda value: f'1/{value} (about {100/value:.0f}%)')
            optimize = st.checkbox('Tune Random Forest on training data with grouped cross-validation')
            ready = bool(selected) and (demo or (bool(provenance.strip()) and acknowledged))
            if st.button('Train and compare', type='primary', disabled=not ready):
                st.session_state.pop('training_result', None)
                try:
                    with st.spinner('Training and evaluating on held-out symptom profiles…'):
                        trained = train_models(df, target, selected, folds, optimize)
                    metadata = trained['metadata'] | {'dataset': dataset_name, 'provenance': provenance,
                                                       'mode': mode, 'synthetic': demo}
                    joblib.dump(trained['bundle'], APP_DIR / f'{mode}_model.joblib')
                    (APP_DIR / f'{mode}_metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
                    (APP_DIR / f'{mode}_evaluation.csv').write_text(trained['results'].to_csv(index=False), encoding='utf-8')
                    with sqlite3.connect(DB_PATH) as con:
                        for row in trained['results'].to_dict('records'):
                            con.execute('INSERT INTO experiments(created_at,dataset,target,model,accuracy,precision,recall,f1,rows) VALUES(?,?,?,?,?,?,?,?,?)',
                                        (datetime.now().isoformat(timespec='seconds'), f'[{mode.upper()}] {dataset_name}', target,
                                         row['Algorithm'], row['Accuracy'], row['Precision'], row['Recall'], row['F1-score'], metadata['rows']))
                    st.session_state.training_result = {'results': trained['results'], 'matrix': trained['matrix'], 'metadata': metadata}
                    st.success(f"Saved {mode} model: {metadata['model_name']}. Personal symptom guidance remains independent of this model.")
                except Exception as exc:
                    st.error(f'Training could not finish: {exc}')
    if 'training_result' in st.session_state:
        result = st.session_state.training_result
        meta = result['metadata']
        st.subheader(f"Last completed evaluation · {meta['mode'].upper()}")
        st.caption(f"Dataset: {meta['dataset']} | {meta['training_rows']} training / {meta['test_rows']} test rows | {meta['duplicates_removed']} exact duplicate records removed")
        st.dataframe(result['results'], hide_index=True, use_container_width=True)
        st.bar_chart(result['results'].set_index('Algorithm')[['Accuracy', 'Precision', 'Recall', 'F1-score']])
        st.subheader('Confusion matrix · best holdout F1')
        st.caption('Rows = actual labels; columns = predicted labels.')
        st.dataframe(result['matrix'], use_container_width=True)
        st.download_button('Download evaluation CSV', result['results'].to_csv(index=False), 'evaluation.csv', 'text/csv')
        st.caption('Identical symptom profiles remain in one split. Model selection uses this holdout, so the winning metric is exploratory and may be optimistic. Use an independent external test set for further research; these results do not establish clinical validity.')

elif page == 'Research Dashboard':
    st.title('Research overview')
    hist = history()
    research, demo_meta = load_metadata('research'), load_metadata('demo')
    a, b, c = st.columns(3)
    a.metric('Personal guidance', 'Ready')
    b.metric('Evaluations recorded', len(hist))
    c.metric('Research model', 'Trained' if research else 'Not trained')
    st.info('The symptom checker provides transparent educational guidance. Demo and research classifiers are stored separately and do not diagnose users.')
    for label, meta in [('Research model', research), ('Synthetic demo model', demo_meta)]:
        with st.container(border=True):
            st.subheader(label)
            if meta:
                st.write(f"{meta['model_name']} · {meta['dataset']} · {meta['trained_at']}")
                st.write(f"{meta['training_rows']} training rows / {meta['test_rows']} test rows")
                st.caption(meta['provenance'])
            else:
                st.write('Open Train & Evaluate to prepare a model.')
    if not hist.empty:
        st.subheader('Latest evaluations')
        st.dataframe(hist.head(12).drop(columns=['id']), hide_index=True, use_container_width=True)

elif page == 'Experiment History':
    st.title('Experiment history')
    st.caption('Local evaluation records. DEMO identifies synthetic experiments; older untagged records have unverified provenance.')
    hist = history()
    if hist.empty:
        st.info('No experiments yet. Try the synthetic demo in the research lab.')
    else:
        st.dataframe(hist.drop(columns=['id']), hide_index=True, use_container_width=True)
        st.download_button('Download history CSV', hist.to_csv(index=False), 'experiment_history.csv', 'text/csv')

else:
    st.title('About MindCheck')
    st.write('An educational academic prototype for understanding selected symptoms and exploring machine learning. It has not been clinically validated.')
    st.subheader('How the guidance works')
    st.write('The app uses the symptoms you explicitly select. Low mood or reduced interest opens depression information; worry or sudden fear opens anxiety information. Any nonzero response triggers the relevant topic. These are display rules, not diagnostic criteria, scores, or likelihood estimates. Duration and daily-life impact help tailor the suggestion to seek care.')
    st.write('The tool does not assess all disorders, physical illness, pregnancy-related conditions, mania, psychosis, substance use, or medication effects. No triggered topic cannot rule out a health problem. The questionnaire is not a substitute for a clinical interview or a validated screening instrument.')
    st.subheader('Care and support')
    st.write('There is no single instant cure for a symptom list. A qualified clinician can assess what is causing symptoms and discuss appropriate care. Therapy, practical support, and sometimes medication may be considered after assessment. For children or teens, involve a trusted adult and an age-appropriate clinician.')
    st.write('For immediate danger, serious physical symptoms, or inability to stay safe, contact local emergency services or go to the nearest emergency department. Do not assume chest pain or breathing difficulty is anxiety.')
    st.subheader('Your data')
    st.write('Questionnaire responses are stored only in the current Streamlit session to show your results. They are not written to the experiment database. Downloading a summary creates a sensitive file wherever your browser saves it. Use the clear button to remove the current answers. This local prototype has no login or access controls; do not expose it publicly with sensitive data.')
    st.write('Uploaded training CSVs are processed in memory. Saved model artifacts may retain information about training data. Model files, provenance, evaluation CSVs, and experiment history remain in the project folder. Keep them private. Only load model files you trust.')
    st.subheader('Sources and review')
    for title, url in SOURCES.items():
        st.markdown(f'- [{title}]({url})')
    st.caption('Sources checked 8 December 2026. Display rules and English/Filipino wording are project-authored, not endorsed or validated by NIMH. Qualified clinical and language review is required before real-world use.')
