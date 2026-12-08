r"""Run: .venv\Scripts\python.exe -m unittest -v test_project"""
import tempfile
import unittest
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest
from guidance import FEATURES, build_guidance
from training import ALGORITHMS, make_demo_dataset, train_models, validate_dataset


class GuidanceTests(unittest.TestCase):
    def test_no_symptoms_does_not_claim_a_disorder(self):
        result = build_guidance(dict.fromkeys(FEATURES, 0), 'No current concerns', 'No difficulty')
        self.assertEqual(result['cards'], [])
        self.assertIn('whenever you are concerned', result['next_step'])

    def test_overlapping_symptoms_show_both_educational_topics(self):
        answers = dict.fromkeys(FEATURES, 0) | {'low_mood': 2, 'worry': 1}
        result = build_guidance(answers, '2–4 weeks', 'Some difficulty')
        self.assertEqual(len(result['cards']), 2)
        self.assertIn('appointment', result['next_step'])

    def test_basic_needs_get_urgent_assessment(self):
        result = build_guidance(dict.fromkeys(FEATURES, 0), 'Less than 2 weeks', 'Unable to manage basic needs')
        self.assertIn('urgent in-person assessment today', result['next_step'])


class TrainingTests(unittest.TestCase):
    def test_bad_and_missing_features_are_rejected(self):
        for bad in ['not numeric', None, 4, -1, .5]:
            data = make_demo_dataset().astype({'low_mood': object})
            data.loc[0, 'low_mood'] = bad
            with self.assertRaises(ValueError):
                validate_dataset(data, 'target_label')

    def test_no_target_one_class_and_small_data(self):
        data = make_demo_dataset()
        with self.assertRaises(ValueError):
            validate_dataset(data, 'missing_target')
        data['target_label'] = 'only class'
        with self.assertRaises(ValueError):
            validate_dataset(data, 'target_label')
        with self.assertRaises(ValueError):
            train_models(make_demo_dataset(6), 'target_label', ['Random Forest'])
        with self.assertRaises(ValueError):
            train_models(make_demo_dataset(), 'target_label', ['Ensemble Learning'])

    def test_all_algorithms_text_labels_and_roundtrip(self):
        data = make_demo_dataset()
        data = pd.concat([data, data.iloc[:10]], ignore_index=True)
        result = train_models(data, 'target_label', ALGORITHMS)
        self.assertEqual(len(result['results']), 4)
        self.assertGreaterEqual(result['metadata']['duplicates_removed'], 10)
        self.assertEqual(result['matrix'].to_numpy().sum(), result['metadata']['test_rows'])
        self.assertTrue(result['results']['F1-score'].between(0, 1).all())
        bundle = result['bundle']
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
            path = Path(folder) / 'model.joblib'
            joblib.dump(bundle, path)
            loaded = joblib.load(path)
            prediction = loaded['encoder'].inverse_transform(loaded['model'].predict(data[FEATURES].head()))
            self.assertTrue(set(prediction) <= set(data['target_label']))

    def test_grouped_holdout_and_tuning(self):
        # The same symptom profile with different labels must stay in a single partition.
        from sklearn.model_selection import StratifiedGroupKFold
        data = make_demo_dataset()
        work, _ = validate_dataset(data, 'target_label')
        groups = pd.util.hash_pandas_object(work[FEATURES], index=False).to_numpy()
        tr, te = next(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(work[FEATURES], work.target_label, groups))
        self.assertFalse(set(groups[tr]) & set(groups[te]))
        result = train_models(data, 'target_label', ['Random Forest'], optimize=True)
        self.assertEqual(len(result['results']), 1)


class AppTests(unittest.TestCase):
    def open_app(self):
        app = AppTest.from_file(str(Path(__file__).with_name('app.py')), default_timeout=40).run()
        app.sidebar.radio[0].set_value('Symptom Checker').run()
        self.assertFalse(app.exception)
        return app

    def submit(self, app):
        next(button for button in app.button if button.label.startswith('Show my guidance')).click().run()
        self.assertFalse(app.exception)

    def test_incomplete_form(self):
        app = self.open_app()
        app.radio(key='risk').set_value('No')
        self.submit(app)
        self.assertNotIn('personal_result', app.session_state)
        self.assertTrue(any('Please answer all ten' in item.value for item in app.warning))

    def test_results_then_emergency_removes_summary(self):
        app = self.open_app()
        for feature in FEATURES:
            app.selectbox(key=f'q_{feature}').select_index(2)
        app.radio(key='risk').set_value('No')
        self.submit(app)
        self.assertIn('personal_result', app.session_state)
        self.assertEqual(len(app.session_state['personal_result']['guidance']['cards']), 2)
        app.radio(key='risk').set_value('Yes')
        self.submit(app)
        self.assertNotIn('personal_result', app.session_state)
        self.assertTrue(any('immediate human support' in error.value for error in app.error))

    def test_physical_emergency_and_skipped_safety(self):
        app = self.open_app()
        app.checkbox(key='emergency').check()
        self.submit(app)
        self.assertNotIn('personal_result', app.session_state)
        self.assertTrue(app.error)
        app.checkbox(key='emergency').uncheck()
        self.submit(app)
        self.assertNotIn('personal_result', app.session_state)
        self.assertTrue(any('safety question was skipped' in message.value for message in app.info))

    def test_clear_and_navigation(self):
        app = self.open_app()
        for feature in FEATURES:
            app.selectbox(key=f'q_{feature}').select_index(1)
        app.radio(key='risk').set_value('No')
        self.submit(app)
        next(button for button in app.button if button.label.startswith('Clear my')).click().run()
        self.assertFalse(app.exception)
        self.assertNotIn('personal_result', app.session_state)
        self.assertEqual(app.selectbox(key='q_low_mood').value, 'Choose an answer')
        for page in ['Symptom Chat', 'About & Safety']:
            app.sidebar.radio[0].set_value(page).run()
            self.assertFalse(app.exception)


if __name__ == '__main__':
    unittest.main()

