"""Separate local researcher workspace. Not linked or imported by the user app."""
from pathlib import Path
from contextlib import contextmanager, closing
import json
import sqlite3
import pandas as pd
import streamlit as st
from thesis_lab import render_thesis_overview, render_thesis_lab
from ui_styles import apply_styles

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / 'experiments.db'
NAVIGATION = ['Thesis Overview', 'Train & Evaluate', 'Research Dashboard', 'Experiment History']
st.set_page_config(page_title='MindCheck | Researcher Workspace', page_icon='📊', layout='wide')
apply_styles()


@contextmanager
def database():
    with closing(sqlite3.connect(DB_PATH)) as con:
        with con:
            yield con


def init_db():
    with database() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS experiments(
            id INTEGER PRIMARY KEY, created_at TEXT, dataset TEXT, target TEXT,
            model TEXT, accuracy REAL, precision REAL, recall REAL, f1 REAL, rows INTEGER)''')


def history():
    with database() as con:
        hist = pd.read_sql_query('SELECT * FROM experiments ORDER BY id DESC', con)
    return hist[~hist['dataset'].fillna('').str.startswith('[DEMO]')]


init_db()
st.sidebar.title('Researcher workspace')
st.sidebar.caption('PLMUN ensemble learning thesis')
page = st.sidebar.radio('Navigation', NAVIGATION)
st.sidebar.caption('Separate local research tool. No user-app link or role switch. This process has no account authentication; keep it on localhost.')

if page == 'Thesis Overview':
    render_thesis_overview(APP_DIR)
elif page == 'Train & Evaluate':
    render_thesis_lab(APP_DIR, database)
elif page == 'Research Dashboard':
    st.title('Research overview')
    hist = history()
    path = APP_DIR / 'research_metadata.json'
    try:
        meta = json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
    except (OSError, ValueError):
        meta = None
        st.warning('Research metadata could not be read. Check the saved run or retrain.')
    a, b, c = st.columns(3)
    a.metric('Thesis ensemble', 'Soft voting')
    b.metric('Evaluations recorded', len(hist))
    c.metric('Research model', 'Trained' if meta else 'Not trained')
    if meta:
        st.write(f"{meta['model_name']} · {meta['dataset']} · {meta['trained_at']}")
        st.caption(meta['provenance'])
    else:
        st.info('Upload the selected dataset in Train & Evaluate. Thesis findings remain pending.')
    if not hist.empty:
        st.dataframe(hist.head(12).drop(columns=['id']), hide_index=True, width='stretch')
else:
    st.title('Experiment history')
    hist = history()
    if hist.empty:
        st.info('No research experiments yet.')
    else:
        st.dataframe(hist.drop(columns=['id']), hide_index=True, width='stretch')
        st.download_button('Download history CSV', hist.to_csv(index=False), 'experiment_history.csv', 'text/csv')
