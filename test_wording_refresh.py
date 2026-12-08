import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from chatbot import find_mentions, find_denials
from mental_health_library import CHAT_SYMPTOMS
from wording_packs import wording_rows


class WordingPackTests(unittest.TestCase):
    def test_pack_coverage_and_examples_are_recognizable(self):
        rows = list(wording_rows())
        self.assertGreaterEqual(len(rows), 600)
        self.assertEqual({row['symptom_key'] for row in rows}, set(CHAT_SYMPTOMS))
        self.assertEqual({row['language'] for row in rows}, {'English', 'Filipino', 'Taglish'})
        for row in rows:
            self.assertIn(row['symptom_key'], find_mentions(row['phrase']), row)
            self.assertFalse(row['clinical_validation'])

    def test_literal_wordings_preserve_negation_and_spacing(self):
        self.assertNotIn('low_mood', find_mentions('I do not feel sad'))
        self.assertIn('low_mood', find_denials('I do not feel sad'))
        self.assertIn('sleep', find_mentions('I   cannot   fall   asleep'))
        self.assertIn('compulsions', find_mentions('paulit-ulit kong chine-check ang kandado'))
        self.assertIn('energy', find_mentions('I have no energy for ordinary tasks'))
        self.assertNotIn('body_image', find_mentions('I want to buy a body lotion'))


class FriendlyChatUITests(unittest.TestCase):
    def app(self):
        app = AppTest.from_file(str(Path(__file__).with_name('app.py')), default_timeout=40).run()
        self.assertFalse(app.exception)
        return app

    def test_topic_starter_is_information_not_assessment(self):
        app = self.app()
        self.assertFalse(app.session_state['chat_state']['messages'])
        app.button(key='chat_starter_1').click().run()
        self.assertFalse(app.exception)
        state = app.session_state['chat_state']
        self.assertTrue(state['general_info'])
        self.assertEqual(state['tags'], [])
        self.assertIn('General information only', state['messages'][-1]['content'])
        self.assertFalse(app.multiselect)

    def test_toolbar_reset_keeps_language_and_clears_chat(self):
        app = self.app()
        app.selectbox(key='chat_language').set_value('Filipino').run()
        app.chat_input[0].set_value('super drained ako buong araw').run()
        self.assertFalse(app.exception)
        self.assertIn('energy', app.session_state['chat_state']['tags'])
        app.button(key='chat_reset').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key='chat_language').value, 'Filipino')
        self.assertFalse(app.session_state['chat_state']['messages'])
        self.assertEqual(list(app.sidebar.radio[0].options), ['Symptom Chat', 'Symptom Checker', 'About & Safety'])


if __name__ == '__main__':
    unittest.main()
