"""Synthetic fixtures verify software only; these tests are not thesis findings."""
from io import BytesIO
from pathlib import Path
import json
import unittest
import zipfile
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from streamlit.testing.v1 import AppTest
from thesis_experiments import prepare_data, run_experiment, export_experiment, json_safe


def fixture():
    rng = np.random.default_rng(71)
    frame = pd.DataFrame({'measurement': rng.normal(size=120),
                          'context': rng.choice(['work', 'school', 'home'], 120).astype(object),
                          'participant': np.repeat(np.arange(20), 6),
                          'label': np.tile(['category A', 'category B', 'category C'], 40)})
    frame.loc[0, 'measurement'] = np.nan
    frame.loc[1, 'context'] = np.nan
    return frame


class ThesisValidationTests(unittest.TestCase):
    def test_resource_evidence_has_portable_strict_json(self):
        payload = {'missing_sentinel': np.nan, 'limit': np.inf, 'count': np.int64(3)}
        encoded = json.dumps(json_safe(payload), allow_nan=False)
        self.assertEqual(json.loads(encoded)['missing_sentinel'], 'nan')
        self.assertEqual(json.loads(encoded)['count'], 3)

    def test_target_identifiers_infinite_and_missing_labels(self):
        data = fixture()
        for features, group in [(['label'], None), (['measurement', 'participant'], 'participant')]:
            with self.assertRaises(ValueError):
                prepare_data(data, 'label', features, group)
        for bad in [np.inf, -np.inf]:
            invalid = data.copy()
            invalid.loc[0, 'measurement'] = bad
            with self.assertRaises(ValueError):
                prepare_data(invalid, 'label', ['measurement', 'context'])
        data.loc[0, 'label'] = None
        with self.assertRaises(ValueError):
            prepare_data(data, 'label', ['measurement'])

    def test_participant_grouping_and_missing_feature_pipeline_inputs(self):
        work, numeric, categorical, groups, _, _ = prepare_data(fixture(), 'label', ['measurement', 'context'], 'participant')
        self.assertEqual(numeric, ['measurement'])
        self.assertEqual(categorical, ['context'])
        train, test = next(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(work[numeric + categorical], work.label, groups))
        self.assertFalse(set(work.participant.iloc[train]) & set(work.participant.iloc[test]))


class ThesisExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_experiment(fixture(), 'label', ['measurement', 'context'],
                                    'SYNTHETIC SOFTWARE TEST FIXTURE, not clinical data or thesis evidence.',
                                    'software_fixture.csv', group_column='participant', search_iterations=1,
                                    scalability=True)

    def test_all_phases_metrics_and_soft_voting(self):
        result = self.result
        self.assertEqual(len(result['results']), 8)
        self.assertEqual(set(result['results'].Phase), {'Baseline', 'Optimized'})
        self.assertEqual(len(result['matrices']), 8)
        for name, matrix in result['matrices'].items():
            self.assertEqual(matrix.to_numpy().sum(), result['metadata']['test_rows'], name)
        self.assertTrue(result['results']['F1-score'].between(0, 1).all())
        self.assertTrue((result['results']['Serialized model size (MiB)'] > 0).all())
        self.assertTrue((result['results']['Prediction time (s)'] >= 0).all())
        for phase in ['Baseline', 'Optimized']:
            self.assertEqual(result['parameters'][f'Ensemble Learning | {phase}']['voting'], 'soft')

    def test_selection_uses_cv_and_inference_handles_unknown_category(self):
        result = self.result
        chosen = result['results'].loc[result['results']['Inner CV F1 mean'].idxmax()]
        self.assertEqual(result['metadata']['model_name'], f"{chosen['Algorithm']} | {chosen['Phase']}")
        test = pd.DataFrame({'measurement': [None, .2], 'context': ['never-seen-category', None]})
        # Normalize missing objects as the dataset preprocessing path does.
        test['measurement'] = test['measurement'].astype(float)
        test['context'] = test['context'].fillna(np.nan)
        prediction = result['bundle']['model'].predict(test)
        labels = result['bundle']['encoder'].inverse_transform(prediction)
        self.assertTrue(set(labels) <= {'category A', 'category B', 'category C'})

    def test_exports_and_observed_improvements(self):
        result = self.result
        self.assertEqual(len(result['scalability']), 16)
        with zipfile.ZipFile(BytesIO(export_experiment(result))) as archive:
            self.assertIn('hyperparameters.json', archive.namelist())
            self.assertIn('search_spaces.json', archive.namelist())
            self.assertEqual(len([name for name in archive.namelist() if name.startswith('confusion_matrices/')]), 8)
            self.assertFalse(any(name.endswith('.joblib') for name in archive.namelist()))
            metadata = json.loads(archive.read('experiment_metadata.json'))
            for filename in archive.namelist():
                if filename.endswith('.json'):
                    json.loads(archive.read(filename), parse_constant=lambda text: self.fail(f'Nonstandard JSON constant: {text}'))
            self.assertEqual(metadata['group_column'], 'participant')
            self.assertIn('NOT total process RAM', metadata['memory_method'])
            exported = pd.read_csv(BytesIO(archive.read('evaluation_results.csv')))
            self.assertEqual(len(exported), 8)
        for algorithm in result['improvements'].Algorithm:
            subset = result['results'].set_index(['Algorithm', 'Phase'])
            observed = subset.loc[(algorithm, 'Optimized'), 'F1-score'] - subset.loc[(algorithm, 'Baseline'), 'F1-score']
            delta = result['improvements'].set_index('Algorithm').loc[algorithm, 'F1-score delta (optimized - baseline)']
            self.assertAlmostEqual(delta, observed)

    def test_thesis_overview_and_results_render(self):
        app = AppTest.from_file(str(Path(__file__).with_name('researcher_app.py')), default_timeout=40)
        app.session_state['thesis_result'] = self.result
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.sidebar.radio[0].value, 'Thesis Overview')
        app.sidebar.radio[0].set_value('Train & Evaluate').run()
        self.assertFalse(app.exception)
        self.assertTrue(any('Last completed thesis experiment' in element.value for element in app.header))
        self.assertGreaterEqual(len(app.dataframe), 4)


if __name__ == '__main__':
    unittest.main()
