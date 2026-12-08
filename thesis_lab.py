"""Thesis overview and experiment UI; educational chat is supplementary."""
from pathlib import Path
from datetime import datetime
from io import StringIO
import csv
import json
import joblib
import pandas as pd
import streamlit as st
from thesis_experiments import THESIS_TITLE, run_experiment, export_experiment


def render_thesis_overview(base_dir):
    st.markdown('''<div class="hero"><span class="eyebrow">PLMUN · BS COMPUTER SCIENCE · DECEMBER 2026</span>
    <h1>Thesis research workspace</h1><p>Evaluate individual models, compare optimization outcomes,
    and examine an equal-weight soft-voting ensemble under the same experimental conditions.</p></div>''', unsafe_allow_html=True)
    st.subheader(THESIS_TITLE)
    st.write('Researchers: Leah May Abrenica · Raphael Rascel M. Cuya · Raymond Dozado')
    st.caption('Pamantasan ng Lungsod ng Muntinlupa · College of Information Technology and Computer Studies')
    st.info('This workspace implements the manuscript’s experimental/comparative research scope. It does not deploy a clinical decision support system. Symptom Chat and Symptom Checker are supplementary educational features, not the evaluated prediction algorithms.')
    a, b, c = st.columns(3)
    a.metric('Algorithms compared', '4')
    b.metric('Experiment phases', 'Baseline + optimized')
    c.metric('Ensemble strategy', 'Soft voting')
    st.subheader('Connect your manuscript to the experiment')
    st.dataframe(pd.DataFrame([
        ['Chapter 1 · Objectives', 'LR, RF, XGBoost optimization; individual vs ensemble comparison', 'Train & Evaluate'],
        ['Chapter 2 · IPO framework', 'Dataset + configuration → preprocessing/CV/training → metrics and reports', 'Overview + export metadata'],
        ['Chapter 3 · Methods', 'Mixed tabular features, training-only preprocessing, grouped holdout and inner CV', 'Dataset and experiment configuration'],
        ['Chapter 4 · Correctness', 'Accuracy, precision, recall, F1; baseline/optimized deltas; per-class reports', 'Evaluation CSV + confusion matrices'],
        ['Chapter 4 · Time efficiency', 'Separate CV/search, fit, and prediction timings', 'Resource measurements'],
        ['Chapter 4 · Space efficiency', 'Python-tracked allocation peak + serialized estimator size', 'Resource measurements; memory caveat applies'],
        ['Chapter 4 · Scalability', 'Optional training-size experiment with fixed holdout', 'Scalability CSV + line chart'],
        ['Appendices', 'Configuration, parameters, versions, row partitions, and results package', 'Download experiment ZIP'],
    ], columns=['Manuscript section', 'Implemented support', 'Where to find evidence']), hide_index=True, width='stretch')
    st.subheader('Before reporting thesis findings')
    st.write('Your manuscript leaves the dataset and result tables to be determined. Supply the chosen dataset, its source/permission, target definition, and defensible feature selection. Run the experiments, then report the observed results—even when optimization or ensembling does not improve them. No existing synthetic result is used to fill your manuscript.')
    st.warning('Method detail to disclose: memory currently means peak incremental Python-tracked allocations, not total process/native RAM. Timing is one warm-process measurement per fit/predict. Use repeated isolated resource benchmarks if your final manuscript claims full RAM usage or stable speed differences.')
    path = Path(base_dir) / 'THESIS_ALIGNMENT.md'
    if path.exists():
        st.download_button('Download the system-to-manuscript alignment guide', path.read_text(encoding='utf-8'),
                           'THESIS_ALIGNMENT.md', 'text/markdown', width='stretch')


def render_thesis_lab(base_dir, database):
    base_dir = Path(base_dir)
    st.title('Train & Evaluate · Thesis experiments')
    st.caption('Logistic Regression · Random Forest · XGBoost · Equal-weight soft-voting ensemble')
    st.info('Compare baseline and optimized configurations on the same holdout. Hyperparameter search and saved-model selection use training-only grouped cross-validation. The chatbot is not part of these experiments.')
    st.write('Upload the selected documented mental-health CSV. Use its actual numerical/categorical columns; the ten-question symptom schema is not required here. Remove direct identifiers and exclude variables that reveal the target or would not be available at prediction time.')
    uploaded = st.file_uploader('Labeled research CSV', type=['csv'], key='thesis_csv')
    provenance = st.text_area('Dataset name/source URL, license or permission, population, target-label method, and feature rationale', key='thesis_provenance')
    permission = st.checkbox('I have permission to use this de-identified dataset and have documented its label meaning.', key='thesis_permission')
    if uploaded:
        try:
            content = uploaded.getvalue().decode('utf-8-sig')
            header = next(csv.reader(StringIO(content)))
            if len(set(header)) != len(header):
                raise ValueError('Duplicate CSV headers are not allowed.')
            df = pd.read_csv(StringIO(content))
            if df.empty:
                raise ValueError('The CSV contains no records.')
            st.write(f'{len(df):,} source rows · {len(df.columns)} columns')
            with st.expander('Dataset inspection'):
                st.dataframe(df.head(10), hide_index=True, width='stretch')
                st.dataframe(pd.DataFrame({'dtype': df.dtypes.astype(str), 'missing': df.isna().sum(),
                                           'distinct values': df.nunique()}), width='stretch')
            target = st.selectbox('Documented target classification column', list(df.columns), index=len(df.columns) - 1)
            grouping = st.selectbox('Participant/group identifier, if repeated participants exist', ['None supplied'] + [col for col in df if col != target])
            group_column = None if grouping == 'None supplied' else grouping
            candidates = [col for col in df if col not in [target, group_column]]
            features = st.multiselect('Input features selected before evaluation', candidates, default=candidates)
            st.caption('Without a participant/group identifier, identical full feature profiles are grouped together. Different profiles from the same participant cannot be recognized automatically. Identifiers are excluded from features and exported predictions.')
            a, b, c = st.columns(3)
            folds = a.selectbox('Outer holdout partition', [5, 4, 3], format_func=lambda n: f'1 of {n} folds (~{100/n:.0f}% test)')
            averaging = b.selectbox('Precision / recall / F1 averaging', ['macro', 'weighted'])
            search_iterations = c.selectbox('Random-search candidates per base model', [3, 5, 8, 10], index=1)
            scalability = st.checkbox('Also measure baseline execution time at 25%, 50%, 75%, and 100% of the training partition (takes longer)')
            st.caption('Numeric missing values: median imputation + scaling. Categorical: missing marker + one-hot encoding. Every preprocessing fit occurs within the relevant training fold. Inner grouped CV: 3 folds, fixed seed 42. Ensemble weights: equal, not separately tuned.')
            st.warning('Memory measurements track Python allocations only; native numerical-library allocations and total process RAM are not fully measured. Uploaded dataset suitability and provenance require researcher review.')
            if st.button('Run baseline and optimized thesis experiment', type='primary', disabled=not (features and provenance.strip() and permission), width='stretch'):
                st.session_state.pop('thesis_result', None)
                status = st.empty()
                try:
                    with st.spinner('Running the manuscript-aligned experiment…'):
                        result = run_experiment(df, target, features, provenance, uploaded.name, group_column,
                                                folds, search_iterations, averaging, scalability, progress=status.info)
                    artifact_dir = base_dir / 'research_runs' / result['metadata']['run_id']
                    artifact_dir.mkdir(parents=True, exist_ok=True)
                    evidence = export_experiment(result)
                    (artifact_dir / 'thesis_evidence.zip').write_bytes(evidence)
                    (artifact_dir / 'metadata.json').write_text(json.dumps(result['metadata'], indent=2), encoding='utf-8')
                    result['results'].to_csv(artifact_dir / 'evaluation.csv', index=False)
                    joblib.dump(result['bundle'], artifact_dir / 'selected_model.joblib')
                    # Compatibility summary for the existing dashboard; historical runs remain intact.
                    (base_dir / 'research_metadata.json').write_text(json.dumps(result['metadata'], indent=2), encoding='utf-8')
                    joblib.dump(result['bundle'], base_dir / 'research_model.joblib')
                    result['results'].to_csv(base_dir / 'research_evaluation.csv', index=False)
                    with database() as con:
                        for row in result['results'].to_dict('records'):
                            con.execute('INSERT INTO experiments(created_at,dataset,target,model,accuracy,precision,recall,f1,rows) VALUES(?,?,?,?,?,?,?,?,?)',
                                        (datetime.now().isoformat(timespec='seconds'), f"[RESEARCH] {uploaded.name}", target,
                                         f"{row['Algorithm']} | {row['Phase']}", row['Accuracy'], row['Precision'], row['Recall'], row['F1-score'], result['metadata']['rows']))
                    st.session_state.thesis_result = result
                    status.success('Experiment complete. Results and reproducibility evidence saved locally.')
                except Exception as exc:
                    status.empty()
                    st.error(f'Experiment could not finish: {exc}')
        except Exception as exc:
            st.error(f'Could not prepare this CSV: {exc}')
    else:
        st.info('No selected thesis dataset has been uploaded. Research results remain pending; no demonstration data is substituted.')
    if 'thesis_result' in st.session_state:
        render_results(st.session_state.thesis_result)


def render_results(result):
    meta = result['metadata']
    st.divider()
    st.header('Last completed thesis experiment')
    st.caption(f"Dataset: {meta['dataset']} · Run: {meta['run_id']} · {meta['training_rows']} training / {meta['test_rows']} test rows · {meta['averaging']} averaging")
    st.write(f"Saved configuration: **{meta['model_name']}**, selected using training-only CV F1. The holdout results below were not used to select it.")
    metrics, resources, configs, scaling = st.tabs(['Correctness & optimization', 'Time & space', 'Parameters & evidence', 'Scalability'])
    with metrics:
        columns = ['Algorithm', 'Phase', 'Accuracy', 'Precision', 'Recall', 'F1-score', 'Inner CV F1 mean', 'Inner CV F1 std']
        st.dataframe(result['results'][columns], hide_index=True, width='stretch')
        st.subheader('Before / after differences')
        st.dataframe(result['improvements'], hide_index=True, width='stretch')
        st.caption('A positive delta indicates improvement for this split; zero or negative deltas must also be reported.')
        metric = st.selectbox('Comparison chart (manuscript Figures 11–14)', ['Accuracy', 'Precision', 'Recall', 'F1-score'])
        st.bar_chart(result['results'].pivot(index='Algorithm', columns='Phase', values=metric))
        name = st.selectbox('Confusion matrix / per-class report', list(result['matrices']))
        st.caption('Confusion matrix rows = actual; columns = predicted dataset labels.')
        st.dataframe(result['matrices'][name], width='stretch')
        st.json(result['reports'][name], expanded=False)
    with resources:
        st.dataframe(result['results'].drop(columns=['Accuracy', 'Precision', 'Recall', 'F1-score']), hide_index=True, width='stretch')
        st.bar_chart(result['results'].assign(Configuration=lambda frame: frame.Algorithm + ' | ' + frame.Phase).set_index('Configuration')[['Training time (s)', 'Prediction time (s)']])
        st.warning(meta['memory_method'])
        st.caption(meta['timing_method'] + '. Timings are descriptive single-run measurements, not statistically stable hardware comparisons.')
    with configs:
        st.json(meta, expanded=False)
        st.json(result['parameters'], expanded=False)
        st.caption('Feature selection is manual and documented before evaluation. Automatic feature ranking is not claimed. Hyperparameter search spaces are included in the evidence ZIP.')
    with scaling:
        if result['scalability'].empty:
            st.info('Scalability was not measured. Enable the option before running; do not fill the manuscript’s scalability table from assumed values.')
        else:
            st.dataframe(result['scalability'], hide_index=True, width='stretch')
            st.line_chart(result['scalability'].pivot(index='Training rows', columns='Algorithm', values='Training time (s)'))
            st.caption('X-axis is training rows, with the same held-out test partition throughout. Baseline parameters are fixed; no extra optimization is performed at each size.')
    st.download_button('Download Chapter 4 evidence package (ZIP)', export_experiment(result),
                       f"thesis_evidence_{meta['run_id']}.zip", 'application/zip', width='stretch')
    st.download_button('Download evaluation table CSV', result['results'].to_csv(index=False), 'thesis_evaluation.csv', 'text/csv')
    st.caption('The package contains held-out dataset labels. Protect it as research data. These results demonstrate dataset classification performance, not clinical diagnosis or treatment validity.')
