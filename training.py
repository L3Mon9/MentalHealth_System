"""Research-only training, strict CSV validation, and grouped holdout evaluation."""
from datetime import datetime
import time
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold, RandomizedSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, LabelEncoder
from guidance import FEATURES

ALGORITHMS = ['Logistic Regression', 'Random Forest', 'XGBoost', 'Ensemble Learning']


def validate_dataset(df, target):
    if df.columns.duplicated().any():
        raise ValueError('Duplicate column names are not allowed.')
    if target in FEATURES or target not in df:
        raise ValueError('Select a separate target label column.')
    missing = set(FEATURES) - set(df.columns)
    if missing:
        raise ValueError('Missing features: ' + ', '.join(sorted(missing)))
    work = df[FEATURES + [target]].copy()
    for feature in FEATURES:
        values = pd.to_numeric(work[feature], errors='coerce')
        if not values.isin([0, 1, 2, 3]).all():
            raise ValueError(f'{feature}: every value must be an integer from 0 to 3. Missing or nonnumeric values are not allowed.')
        work[feature] = values.astype(int)
    if work[target].isna().any():
        raise ValueError('Target labels must not be missing.')
    work[target] = work[target].astype(str).str.strip()
    if work[target].eq('').any():
        raise ValueError('Target labels must not be empty.')
    before = len(work)
    work = work.drop_duplicates().reset_index(drop=True)
    if work[target].nunique() < 2:
        raise ValueError('At least two target categories are required.')
    return work, before - len(work)


def train_models(df, target, selected, folds=5, optimize=False):
    work, duplicates = validate_dataset(df, target)
    if not selected or set(selected) - set(ALGORITHMS):
        raise ValueError('Select valid algorithms.')
    if 'Ensemble Learning' in selected and len(set(selected) - {'Ensemble Learning'}) < 2:
        raise ValueError('Select at least two base algorithms for the ensemble.')
    X = work[FEATURES]
    encoder = LabelEncoder().fit(work[target])
    y = encoder.transform(work[target])
    groups = pd.util.hash_pandas_object(X, index=False).to_numpy()
    group_counts = work.assign(group=groups).groupby(target)['group'].nunique()
    if group_counts.min() < folds:
        raise ValueError(f'Each category needs at least {folds} distinct symptom profiles for this split. Add appropriate data or choose fewer folds.')
    splitter = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=42)
    train_idx, test_idx = next(splitter.split(X, y, groups))
    Xtr, Xte, ytr, yte = X.iloc[train_idx], X.iloc[test_idx], y[train_idx], y[test_idx]
    if len(np.unique(ytr)) != len(encoder.classes_) or len(np.unique(yte)) != len(encoder.classes_):
        raise ValueError('This grouped split did not include every category in both partitions. More diverse data is needed.')
    base = {
        'Logistic Regression': make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight='balanced')),
        'Random Forest': RandomForestClassifier(n_estimators=150, random_state=42, class_weight='balanced', n_jobs=1),
    }
    if 'XGBoost' in selected:
        try:
            from xgboost import XGBClassifier
        except ImportError as exc:
            raise ValueError('XGBoost is unavailable. Install requirements or deselect it.') from exc
        base['XGBoost'] = XGBClassifier(n_estimators=100, max_depth=4, learning_rate=.05, random_state=42, n_jobs=1)
    fitted, records = {}, []

    def evaluate(name, estimator):
        started = time.perf_counter()
        estimator.fit(Xtr, ytr)
        predicted = estimator.predict(Xte)
        records.append({'Algorithm': name, 'Accuracy': accuracy_score(yte, predicted),
                        'Precision': precision_score(yte, predicted, average='weighted', zero_division=0),
                        'Recall': recall_score(yte, predicted, average='weighted', zero_division=0),
                        'F1-score': f1_score(yte, predicted, average='weighted', zero_division=0),
                        'Execution time (s)': time.perf_counter() - started})
        fitted[name] = estimator

    for name in selected:
        if name == 'Ensemble Learning':
            continue
        estimator = base[name]
        if name == 'Random Forest' and optimize:
            train_groups = groups[train_idx]
            if work.iloc[train_idx].assign(group=train_groups).groupby(target)['group'].nunique().min() < 3:
                raise ValueError('Optimization requires at least three distinct training profiles per category.')
            cv = list(StratifiedGroupKFold(3, shuffle=True, random_state=42).split(Xtr, ytr, train_groups))
            estimator = RandomizedSearchCV(estimator, {'n_estimators': [100, 150], 'max_depth': [None, 5, 10],
                                                       'min_samples_leaf': [1, 2, 4]}, n_iter=5,
                                           scoring='f1_weighted', cv=cv, random_state=42, n_jobs=1, error_score='raise')
        evaluate(name, estimator)
    if 'Ensemble Learning' in selected:
        evaluate('Ensemble Learning', VotingClassifier(
            estimators=[(f'm{i}', fitted[name].best_estimator_ if hasattr(fitted[name], 'best_estimator_') else fitted[name])
                        for i, name in enumerate(selected) if name != 'Ensemble Learning'], voting='hard'))
    results = pd.DataFrame(records).sort_values('F1-score', ascending=False).reset_index(drop=True)
    best = results.iloc[0]['Algorithm']
    model = fitted[best]
    matrix = confusion_matrix(yte, model.predict(Xte), labels=np.arange(len(encoder.classes_)))
    return {'bundle': {'model': model, 'encoder': encoder, 'features': FEATURES}, 'results': results,
            'matrix': pd.DataFrame(matrix, index=encoder.classes_, columns=encoder.classes_),
            'metadata': {'model_name': best, 'features': FEATURES, 'target': target,
                         'trained_at': datetime.now().isoformat(timespec='minutes'),
                         'label_classes': encoder.classes_.tolist(), 'rows': len(work),
                         'training_rows': len(train_idx), 'test_rows': len(test_idx),
                         'duplicates_removed': duplicates, 'split': 'Stratified grouped holdout; identical symptom profiles stay together',
                         'clinical_validation': False}}


def make_demo_dataset(rows=600):
    """Invented classes and distributions solely to exercise the software."""
    rng = np.random.default_rng(42)
    labels = np.array(['Demo pattern A', 'Demo pattern B', 'Demo pattern C'])
    y = np.arange(rows) % 3
    values = rng.integers(0, 4, size=(rows, len(FEATURES)))
    for index, category in enumerate(y):
        columns = ([0, 1, 7], [2, 8], [3, 4])[category]
        values[index, columns] = rng.choice([1, 2, 3], size=len(columns), p=[.1, .3, .6])
    df = pd.DataFrame(values, columns=FEATURES)
    df['target_label'] = labels[y]
    return df
