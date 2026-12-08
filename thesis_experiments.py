"""Manuscript-aligned tabular experiments, independent of personal symptom guidance."""
from datetime import datetime
from importlib.metadata import version
from io import BytesIO
import hashlib
import json
import os
import platform
import time
import tracemalloc
import zipfile
import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from sklearn.model_selection import StratifiedGroupKFold, RandomizedSearchCV, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, LabelEncoder

THESIS_TITLE = 'Evaluation and Optimization of Ensemble Learning Algorithms for Mental Health Prediction'
BASE_NAMES = ['Logistic Regression', 'Random Forest', 'XGBoost']
SEED = 42


def prepare_data(df, target, features, group_column=None):
    if not df.columns.is_unique or len(set(features)) != len(features):
        raise ValueError('Column names and selected features must be unique.')
    if target not in df or not features or set(features) - set(df):
        raise ValueError('Select an existing target and at least one existing feature.')
    if target in features or (group_column and group_column in features):
        raise ValueError('The target and participant/group identifier cannot be model features.')
    if group_column and (group_column not in df or group_column == target):
        raise ValueError('Choose a separate existing participant/group column.')
    columns = features + [target] + ([group_column] if group_column else [])
    work = df[columns].copy()
    if work[target].isna().any() or work[target].astype(str).str.strip().eq('').any():
        raise ValueError('Every record needs a nonempty documented target label; resolve missing labels before training.')
    work[target] = work[target].astype(str).str.strip()
    if work[target].nunique() < 2:
        raise ValueError('At least two target classes are required.')
    if group_column and (work[group_column].isna().any() or work[group_column].astype(str).str.strip().eq('').any()):
        raise ValueError('Participant/group IDs must not be missing or empty.')
    numeric, categorical = [], []
    for col in features:
        if work[col].isna().all():
            raise ValueError(f'{col}: all values are missing. Remove or resolve this feature.')
        if pd.api.types.is_numeric_dtype(work[col]):
            if np.isinf(work[col].to_numpy(dtype=float, na_value=np.nan)).any():
                raise ValueError(f'{col}: infinite numeric values are not supported.')
            work[col] = pd.to_numeric(work[col]).astype(float)
            numeric.append(col)
        else:
            work[col] = work[col].map(lambda val: str(val) if pd.notna(val) else np.nan).astype(object)
            categorical.append(col)
    before = len(work)
    # Keep different participants' identical records when a group ID is provided.
    work = work.drop_duplicates().copy()
    source_rows = work.index.to_numpy()
    work = work.reset_index(drop=True)
    groups = (pd.factorize(work[group_column].astype(str))[0] if group_column else
              pd.util.hash_pandas_object(work[features], index=False).to_numpy())
    return work, numeric, categorical, groups, source_rows, before - len(work)


def make_preprocessor(numeric, categorical):
    parts = []
    if numeric:
        parts.append(('numeric', Pipeline([
            ('impute', SimpleImputer(strategy='median', keep_empty_features=True)),
            ('scale', StandardScaler()),
        ]), numeric))
    if categorical:
        parts.append(('categorical', Pipeline([
            ('impute', SimpleImputer(strategy='constant', fill_value='__MISSING__', keep_empty_features=True)),
            ('encode', OneHotEncoder(handle_unknown='ignore', sparse_output=True)),
        ]), categorical))
    return ColumnTransformer(parts, sparse_threshold=1.0)


def model_definitions(numeric, categorical):
    from xgboost import XGBClassifier
    models = {
        'Logistic Regression': LogisticRegression(C=1.0, max_iter=2000, class_weight='balanced', random_state=SEED),
        'Random Forest': RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=SEED, n_jobs=1),
        'XGBoost': XGBClassifier(n_estimators=100, max_depth=3, learning_rate=.1, random_state=SEED, n_jobs=1),
    }
    spaces = {
        'Logistic Regression': {'model__C': [.01, .1, 1., 10.], 'model__class_weight': [None, 'balanced']},
        'Random Forest': {'model__n_estimators': [75, 150], 'model__max_depth': [None, 5, 10], 'model__min_samples_leaf': [1, 2, 4]},
        'XGBoost': {'model__n_estimators': [75, 150], 'model__max_depth': [2, 4, 6], 'model__learning_rate': [.03, .1, .2]},
    }
    return {name: Pipeline([('prepare', make_preprocessor(numeric, categorical)), ('model', model)])
            for name, model in models.items()}, spaces


def measured_fit(estimator, Xtrain, ytrain, Xtest):
    # tracemalloc reports Python-tracked allocation peaks, not total/native RAM.
    tracing_before = tracemalloc.is_tracing()
    if not tracing_before:
        tracemalloc.start()
    baseline_bytes = tracemalloc.get_traced_memory()[0]
    tracemalloc.reset_peak()
    try:
        start = time.perf_counter()
        estimator.fit(Xtrain, ytrain)
        fit_time = time.perf_counter() - start
        start = time.perf_counter()
        prediction = estimator.predict(Xtest)
        predict_time = time.perf_counter() - start
        peak = max(0, tracemalloc.get_traced_memory()[1] - baseline_bytes) / (1024 ** 2)
    finally:
        if not tracing_before:
            tracemalloc.stop()
    buffer = BytesIO()
    joblib.dump(estimator, buffer, compress=0)
    return prediction, {'Training time (s)': fit_time, 'Prediction time (s)': predict_time,
                        'Peak traced Python allocations (MiB)': peak,
                        'Serialized model size (MiB)': len(buffer.getvalue()) / (1024 ** 2)}


def run_experiment(df, target, features, provenance, dataset_name='uploaded.csv', group_column=None,
                   folds=5, search_iterations=5, averaging='macro', scalability=False, progress=None):
    if not provenance.strip():
        raise ValueError('Document the dataset source, permission, population, and label method.')
    if folds not in [3, 4, 5] or averaging not in ['macro', 'weighted'] or search_iterations not in range(1, 11):
        raise ValueError('Choose supported split, averaging, and search settings.')
    work, numeric, categorical, groups, source_rows, removed = prepare_data(df, target, features, group_column)
    encoder = LabelEncoder().fit(work[target])
    y = encoder.transform(work[target])
    X = work[features]
    group_counts = pd.DataFrame({'label': work[target], 'group': groups}).groupby('label')['group'].nunique()
    if group_counts.min() < folds:
        raise ValueError(f'Each target class needs at least {folds} distinct groups/profiles for this holdout. Add data or reduce the fold setting.')
    train_idx, test_idx = next(StratifiedGroupKFold(folds, shuffle=True, random_state=SEED).split(X, y, groups))
    Xtr, Xte, ytr, yte = X.iloc[train_idx], X.iloc[test_idx], y[train_idx], y[test_idx]
    classes = set(range(len(encoder.classes_)))
    if set(ytr) != classes or set(yte) != classes:
        raise ValueError('Every class must appear in training and holdout. More diverse groups are needed for this split.')
    if pd.DataFrame({'label': ytr, 'group': groups[train_idx]}).groupby('label')['group'].nunique().min() < 3:
        raise ValueError('Every class needs at least three distinct training groups for inner cross-validation.')
    cv = list(StratifiedGroupKFold(3, shuffle=True, random_state=SEED).split(Xtr, ytr, groups[train_idx]))
    for tr, val in cv:
        if set(ytr[tr]) != classes or set(ytr[val]) != classes:
            raise ValueError('Inner cross-validation omitted a class. More diverse groups are needed.')
    base, spaces = model_definitions(numeric, categorical)
    scorer = f'f1_{averaging}'
    fitted, records, parameters, matrices, reports = {}, [], {}, {}, {}
    predictions = pd.DataFrame({'Source row index (zero-based)': source_rows[test_idx],
                                'Actual dataset label': encoder.inverse_transform(yte)})

    def notify(message):
        if progress:
            progress(message)

    def record(name, phase, estimator, cv_mean, cv_std, search_time):
        key = f'{name} | {phase}'
        notify(f'Fitting and measuring {key}')
        prediction, resources = measured_fit(estimator, Xtr, ytr, Xte)
        records.append({'Algorithm': name, 'Phase': phase, 'Accuracy': accuracy_score(yte, prediction),
                        'Precision': precision_score(yte, prediction, average=averaging, zero_division=0),
                        'Recall': recall_score(yte, prediction, average=averaging, zero_division=0),
                        'F1-score': f1_score(yte, prediction, average=averaging, zero_division=0),
                        'Inner CV F1 mean': cv_mean, 'Inner CV F1 std': cv_std,
                        'CV/search time (s)': search_time, **resources})
        fitted[key] = estimator
        predictions[key] = encoder.inverse_transform(prediction)
        matrices[key] = pd.DataFrame(confusion_matrix(yte, prediction, labels=range(len(encoder.classes_))),
                                     index=encoder.classes_, columns=encoder.classes_)
        reports[key] = classification_report(yte, prediction, labels=range(len(encoder.classes_)),
                                              target_names=encoder.classes_, output_dict=True, zero_division=0)

    def cross_validate_and_record(name, phase, estimator):
        start = time.perf_counter()
        scores = cross_val_score(estimator, Xtr, ytr, scoring=scorer, cv=cv, n_jobs=1, error_score='raise')
        record(name, phase, estimator, float(scores.mean()), float(scores.std()), time.perf_counter() - start)

    for name in BASE_NAMES:
        notify(f'Baseline cross-validation: {name}')
        parameters[f'{name} | Baseline'] = base[name].named_steps['model'].get_params(deep=False)
        cross_validate_and_record(name, 'Baseline', clone(base[name]))
        notify(f'Training-only randomized search: {name}')
        start = time.perf_counter()
        search = RandomizedSearchCV(clone(base[name]), spaces[name], n_iter=search_iterations, scoring=scorer,
                                    cv=cv, random_state=SEED, refit=False, n_jobs=1, error_score='raise')
        search.fit(Xtr, ytr)
        elapsed = time.perf_counter() - start
        tuned = clone(base[name]).set_params(**search.best_params_)
        parameters[f'{name} | Optimized'] = tuned.named_steps['model'].get_params(deep=False)
        record(name, 'Optimized', tuned, float(search.best_score_),
               float(search.cv_results_['std_test_score'][search.best_index_]), elapsed)
    for phase in ['Baseline', 'Optimized']:
        ensemble = VotingClassifier([(f'm{i}', clone(fitted[f'{name} | {phase}']))
                                      for i, name in enumerate(BASE_NAMES)], voting='soft', n_jobs=1)
        parameters[f'Ensemble Learning | {phase}'] = {'voting': 'soft', 'weights': [1, 1, 1],
                                                     'base_models': BASE_NAMES, 'base_model_phase': phase}
        notify(f'Soft-voting ensemble cross-validation: {phase}')
        cross_validate_and_record('Ensemble Learning', phase, ensemble)
    results = pd.DataFrame(records)
    # Model choice uses TRAINING CV only, never displayed holdout metrics.
    best_row = results.loc[results['Inner CV F1 mean'].idxmax()]
    best_key = f"{best_row['Algorithm']} | {best_row['Phase']}"
    baseline = results[results.Phase == 'Baseline'].set_index('Algorithm')
    optimized = results[results.Phase == 'Optimized'].set_index('Algorithm')
    improvements = (optimized[['Accuracy', 'Precision', 'Recall', 'F1-score']] -
                    baseline[['Accuracy', 'Precision', 'Recall', 'F1-score']]).add_suffix(' delta (optimized - baseline)').reset_index()
    scaling_rows = []
    if scalability:
        for fraction in [.25, .5, .75, 1.0]:
            if fraction == 1:
                indices = np.arange(len(Xtr))
            else:
                try:
                    indices, _ = train_test_split(np.arange(len(Xtr)), train_size=fraction, stratify=ytr, random_state=SEED)
                except ValueError:
                    continue
            if set(ytr[indices]) != classes:
                continue
            for name in BASE_NAMES + ['Ensemble Learning']:
                notify(f'Scalability: {name}, {len(indices)} training rows')
                model = clone(fitted[f'{name} | Baseline'])
                _, resources = measured_fit(model, Xtr.iloc[indices], ytr[indices], Xte)
                scaling_rows.append({'Algorithm': name, 'Phase': 'Baseline', 'Training rows': len(indices),
                                     'Fixed holdout rows': len(Xte), **resources})
    packages = {name: version(name) for name in ['numpy', 'pandas', 'scikit-learn', 'xgboost', 'streamlit', 'joblib']}
    metadata = {'title': THESIS_TITLE, 'run_id': datetime.now().strftime('%Y%m%d_%H%M%S_%f'),
                'trained_at': datetime.now().isoformat(timespec='seconds'), 'dataset': dataset_name,
                'dataset_sha256': hashlib.sha256(work.to_csv(index=False).encode()).hexdigest(),
                'provenance': provenance, 'target': target, 'features': features, 'numeric_features': numeric,
                'categorical_features': categorical, 'feature_selection': 'Researcher-specified columns, frozen before evaluation',
                'rows': len(work), 'original_rows': len(df), 'duplicates_removed': removed,
                'training_rows': len(Xtr), 'test_rows': len(Xte), 'label_classes': encoder.classes_.tolist(),
                'class_distribution': work[target].value_counts().to_dict(),
                'missing_values': {col: int(work[col].isna().sum()) for col in features},
                'group_column': group_column, 'split': f'Stratified grouped holdout: first of {folds} folds',
                'group_policy': 'Participant/group ID' if group_column else 'Identical complete input feature profiles',
                'inner_cv_folds': 3, 'seed': SEED, 'averaging': averaging, 'search_iterations': search_iterations,
                'search_method': 'RandomizedSearchCV, training-only grouped folds, refit=False; separate measured final fit',
                'selection_rule': f'Highest training inner-CV mean {averaging} F1; holdout not used to choose model',
                'model_name': best_key, 'ensemble': 'Equal-weight soft voting of LR, RF, XGBoost',
                'memory_method': 'Peak incremental Python-tracked allocations during fit + prediction using tracemalloc; NOT total process RAM or native allocations',
                'timing_method': 'Single warm-process fit and single holdout predict; CV/search time recorded separately; serialization excluded',
                'model_size_method': 'Uncompressed joblib estimator bytes, including preprocessing; excludes the separate label encoder',
                'scalability': 'Baseline models, 25/50/75/100% of training partition; same holdout; not measured' if not scalability else
                               'Baseline models, stratified 25/50/75/100% training subsets, same holdout; subset preprocessing refitted',
                'clinical_validation': False, 'mode': 'research', 'synthetic': False,
                'data_status': 'Researcher-supplied; provenance is declared, not independently verified',
                'environment': {'python': platform.python_version(), 'os': platform.platform(), 'processor': platform.processor(),
                                'logical_cpu_count': os.cpu_count(), 'packages': packages}}
    return {'results': results, 'improvements': improvements, 'matrices': matrices, 'reports': reports,
            'predictions': predictions, 'scalability': pd.DataFrame(scaling_rows), 'parameters': parameters,
            'search_spaces': spaces, 'metadata': metadata,
            'bundle': {'model': fitted[best_key], 'encoder': encoder, 'features': features}}


def export_experiment(result):
    """Portable evidence without the source CSV or a serialized executable model."""
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for filename, value in [('evaluation_results.csv', result['results']), ('optimization_deltas.csv', result['improvements']),
                                ('holdout_predictions.csv', result['predictions']), ('scalability.csv', result['scalability'])]:
            archive.writestr(filename, value.to_csv(index=False))
        for filename, value in [('experiment_metadata.json', result['metadata']), ('hyperparameters.json', result['parameters']),
                                ('search_spaces.json', result['search_spaces']), ('per_class_reports.json', result['reports'])]:
            archive.writestr(filename, json.dumps(json_safe(value), indent=2, allow_nan=False))
        for index, (name, matrix) in enumerate(result['matrices'].items()):
            archive.writestr(f'confusion_matrices/{index + 1}_{name.replace(" | ", "_").replace(" ", "_")}.csv', matrix.to_csv())
        archive.writestr('READ_ME.txt', 'Research experiment evidence, not clinical validation.\n'
                         'Contains holdout dataset labels; protect this file. No raw feature data is included.\n'
                         'Table mappings: baseline/optimized metrics -> Chapter 4 model evaluation tables;\n'
                         'training/prediction columns -> Time Efficiency; traced allocations/model size -> Space Efficiency;\n'
                         'scalability.csv -> Execution Time vs Dataset Size (training rows, fixed holdout).\n'
                         'Memory is Python-tracked allocation peak, not total process RAM.\n'
                         'Single-run timings need repeated isolated benchmarks before stable speed claims.\n'
                         'Zero deltas or negative deltas are valid outcomes; never claim improvement without evidence.\n'
                         'Sources and data permission are researcher declarations, not automatically verified.\n')
    return buffer.getvalue()


def json_safe(value):
    """Keep evidence JSON portable; e.g. XGBoost's missing-value NaN is named text."""
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    if isinstance(value, np.generic):
        return json_safe(value.item())
    if isinstance(value, float) and not np.isfinite(value):
        return str(value)
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    return str(value)
