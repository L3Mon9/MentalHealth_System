import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from chatbot import find_mentions, handle_message, confirm_reply, source_reply, safety_signals, transcript_text


class ChatLogicTests(unittest.TestCase):
    def test_bilingual_phrases_and_negation(self):
        for text in ['I feel sad and cannot sleep', 'Malungkot ako at hindi ako makatulog']:
            self.assertEqual(set(find_mentions(text)), {'low_mood', 'sleep'})
        self.assertNotIn('low_mood', find_mentions('I am not sad but I am anxious'))
        self.assertIn('worry', find_mentions('I am not sad but I am anxious'))
        self.assertNotIn('low_mood', find_mentions('Hindi ako malungkot.'))
        self.assertIn('low_mood', find_mentions('Hindi ako makatulog at malungkot ako'))
        self.assertIn('appetite', find_mentions('Wala akong ganang kumain'))

    def test_no_automatic_diagnosis_from_message(self):
        state = handle_message(None, 'I feel sad and cannot sleep')
        self.assertEqual(set(state['tags']), {'low_mood', 'sleep'})
        self.assertIn('confirm', state['messages'][-1]['content'])
        self.assertNotIn('**depression**', state['messages'][-1]['content'])
        self.assertNotIn('severity', state)

    def test_user_correction_controls_sources(self):
        state = handle_message(None, 'I feel sad and cannot sleep')
        corrected = confirm_reply(state, ['sleep'], '2–4 weeks', 'Some difficulty', 'No immediate danger reported')
        reply = corrected['messages'][-1]['content']
        self.assertIn('NHS: insomnia', reply)
        self.assertNotIn('Low mood or reduced interest', reply)
        self.assertIn('appointment', reply)

    def test_crisis_phrases_and_latched_state(self):
        for text in ["I don't want to live", 'gusto ko nang mamatay', 'ayoko nang mabuhay',
                     'ayaw ko nang mabuhay', 'I am suicidal', 'I have taken an overdose']:
            state = handle_message(None, text)
            self.assertTrue(state['locked'], text)
            self.assertEqual(state['tags'], [])
            continued = handle_message(state, 'I feel sad')
            self.assertTrue(continued['locked'])
            self.assertNotIn('**depression**', continued['messages'][-1]['content'])
        self.assertIsNone(safety_signals('I am not suicidal. I am tired.'))

    def test_physical_symptoms_not_assumed_anxiety(self):
        state = handle_message(None, 'I have chest pain and I am anxious')
        self.assertTrue(state['locked'])
        self.assertIn('Do not assume it is anxiety', state['messages'][-1]['content'])
        self.assertIn('nhs.uk', state['messages'][-1]['content'])

    def test_uncertain_safety_does_not_interpret(self):
        state = handle_message(None, 'I am sad')
        result = confirm_reply(state, ['low_mood'], 'Not sure / Hindi sigurado', 'No difficulty', 'Not answered / Unsure')
        self.assertIn('No condition-specific interpretation', result['messages'][-1]['content'])
        result = confirm_reply(state, ['low_mood'], 'Less than 2 weeks', 'No difficulty', 'Immediate help needed')
        self.assertTrue(result['locked'])

    def test_unrecognized_symptoms_do_not_create_fictitious_answer(self):
        state = handle_message(None, 'My elbow hurts')
        self.assertEqual(state['tags'], [])
        self.assertIn('could not confidently match', state['messages'][-1]['content'])
        self.assertIn('cannot rule out illness', source_reply([], 'Less than 2 weeks', 'No difficulty'))
        with self.assertRaises(ValueError):
            source_reply(['invented_disorder'], 'Less than 2 weeks', 'No difficulty')
        with self.assertRaises(ValueError):
            handle_message(None, 'x' * 4001)

    def test_conversation_context_and_bounded_history(self):
        state = handle_message(None, 'I am sad')
        state = handle_message(state, 'I am worried')
        self.assertEqual(set(state['tags']), {'low_mood', 'worry'})
        for _ in range(20):
            state = handle_message(state, 'I am tired')
        self.assertEqual(len(state['messages']), 30)
        self.assertIn('not a generative AI model', transcript_text(state))


class ChatUITests(unittest.TestCase):
    def open_app(self):
        app = AppTest.from_file(str(Path(__file__).with_name('app.py')), default_timeout=40).run()
        app.sidebar.radio[0].set_value('Symptom Chat').run()
        self.assertFalse(app.exception)
        return app

    def explain(self, app):
        next(b for b in app.button if b.label == 'Explain my confirmed symptoms').click().run()
        self.assertFalse(app.exception)

    def test_chat_reply_confirmation_and_reset(self):
        app = self.open_app()
        app.chat_input[0].set_value('Malungkot ako at hirap matulog').run()
        self.assertFalse(app.exception)
        self.assertEqual(set(app.session_state['chat_state']['tags']), {'low_mood', 'sleep'})
        safety = next(r for r in app.radio if r.key.startswith('chat_safety_'))
        safety.set_value('No immediate danger reported')
        self.explain(app)
        self.assertIn('NIMH: depression', app.session_state['chat_state']['messages'][-1]['content'])
        app.button(key='chat_reset').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['chat_state']['messages'], [])

    def test_safety_lock_and_global_clear(self):
        app = self.open_app()
        app.chat_input[0].set_value('Gusto ko nang mamatay').run()
        self.assertFalse(app.exception)
        self.assertTrue(app.session_state['chat_state']['locked'])
        self.assertFalse(app.multiselect)
        # The input is disabled on the following rerun after the state changes.
        app.run()
        self.assertTrue(app.chat_input[0].disabled)
        next(b for b in app.button if b.label == 'Clear my symptom responses').click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.session_state['chat_state']['locked'])
        self.assertEqual(app.session_state['chat_state']['messages'], [])

    def test_user_navigation_excludes_all_research_tools(self):
        app = self.open_app()
        expected = ['Symptom Chat', 'Symptom Checker', 'About & Safety']
        self.assertEqual(list(app.sidebar.radio[0].options), expected)
        for page in expected:
            app.sidebar.radio[0].set_value(page).run()
            self.assertFalse(app.exception)
            self.assertFalse(app.file_uploader)
            self.assertFalse(app.metric)
            self.assertNotIn('thesis_result', app.session_state)


if __name__ == '__main__':
    unittest.main()
