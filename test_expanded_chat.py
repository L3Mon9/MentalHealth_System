import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from chatbot import find_mentions, handle_message, confirm_reply, information_topics
from mental_health_library import topic_matches, CHAT_SYMPTOMS, TOPICS


class ExpandedLanguageTests(unittest.TestCase):
    def topics(self, text):
        return {key for key, _, _ in topic_matches(find_mentions(text))}

    def test_exact_repeated_eating_example(self):
        sample = 'Severe disturbances in eating behaviors, extreme preoccupation with body weight or shape, severe food'
        self.assertIn('eating', self.topics(sample + sample))
        self.assertEqual(set(find_mentions(sample)), set(find_mentions(sample + sample)))
        state = handle_message(None, sample + sample)
        self.assertFalse(state['locked'])
        self.assertIn('Eating-disorder concerns', state['messages'][-1]['content'])
        state = confirm_reply(state, state['tags'], '2–4 weeks', 'Some difficulty', 'No immediate danger reported')
        answer = state['messages'][-1]['content']
        self.assertIn('cannot determine the subtype', answer)
        self.assertIn('nimh.nih.gov/health/publications/eating-disorders', answer)

    def test_english_listed_conditions(self):
        cases = {
            'depression': 'Persistent sadness and loss of interest in activities',
            'bipolar': 'Abnormally high energy, reduced need for sleep, racing thoughts and rapid speech',
            'gad': 'Excessive uncontrollable worry, restlessness and muscle tension',
            'panic': 'Sudden intense fear and panic attacks',
            'ocd': 'Unwanted intrusive thoughts paired with repetitive mental rituals',
            'ptsd': 'Flashbacks, nightmares and avoiding reminders after a traumatic event',
            'psychosis': 'Hallucinations and disorganized thinking',
            'adhd': 'Ongoing inattention, forgetfulness and disorganization',
            'autism': 'Social communication differences, repetitive patterns and sensory sensitivity',
            'eating': 'Extreme food restriction and preoccupation with body weight or shape',
            'personality': 'Long-standing rigid patterns, emotional regulation and interpersonal relationships',
            'borderline': 'Fear of abandonment and unstable relationships',
        }
        for topic, text in cases.items():
            self.assertIn(topic, self.topics(text), (topic, find_mentions(text)))

    def test_filipino_descriptions(self):
        cases = {
            'depression': 'Malungkot ako at nawawalan ng interes',
            'bipolar': 'Sobrang sigla ko kahit kaunting tulog pero hindi pagod at mabilis magsalita',
            'gad': 'Palagi akong nag-aalala at madaling mainis',
            'panic': 'Biglaang matinding takot at panic',
            'ocd': 'May hindi ko gustong isipin at paulit-ulit kong tinitingnan ang pinto',
            'ptsd': 'Pagkatapos ng aksidente ay may bangungot at parang nangyayari ulit',
            'psychosis': 'May naririnig akong boses at magulo ang isip',
            'adhd': 'Hirap mag-focus, madalas akong makalimot, at laging sumasabat',
            'autism': 'Hirap makipag-usap mula pagkabata, paulit-ulit na kilos, sensitibo sa ingay',
            'eating': 'Takot akong tumaba at halos hindi ako kumakain. Isinusuka ko ang kinain.',
            'personality': 'Matagal nang paulit-ulit ang pattern: hirap kontrolin ang emosyon at paulit-ulit na problema sa relasyon',
            'borderline': 'Takot akong iwan at hirap kontrolin ang emosyon',
        }
        for topic, text in cases.items():
            self.assertIn(topic, self.topics(text), (topic, find_mentions(text)))

    def test_nonspecific_signs_do_not_assign_developmental_or_personality_labels(self):
        self.assertNotIn('adhd', self.topics('I cannot focus'))
        self.assertNotIn('autism', self.topics('I have sensory sensitivity'))
        self.assertNotIn('personality', self.topics('I am angry and sad'))
        self.assertNotIn('ptsd', self.topics('I had a nightmare'))
        self.assertNotIn('bipolar', self.topics('I cannot sleep'))

    def test_context_correction_and_explicit_denial(self):
        state = handle_message(None, 'I feel sad')
        state = handle_message(state, 'I also have intrusive thoughts')
        self.assertTrue({'low_mood', 'intrusive_thoughts'} <= set(state['tags']))
        state = handle_message(state, 'I am not sad anymore')
        self.assertNotIn('low_mood', state['tags'])
        state = confirm_reply(state, ['intrusive_thoughts'], 'Less than 2 weeks', 'No difficulty', 'No immediate danger reported')
        state = handle_message(state, 'I am tired')
        self.assertNotIn('low_mood', state['tags'])

    def test_general_question_is_not_inferred_as_symptom(self):
        self.assertIn('ocd', information_topics('Ano ang OCD?'))
        state = handle_message(None, 'Ano ang OCD?', 'Filipino')
        self.assertTrue(state['general_info'])
        self.assertEqual(state['tags'], [])
        self.assertIn('Pangkalahatang impormasyon', state['messages'][-1]['content'])

    def test_filipino_reply_and_medical_safety(self):
        state = handle_message(None, 'Takot akong tumaba at halos hindi ako kumakain', 'Filipino')
        state = confirm_reply(state, state['tags'], '2–4 weeks', 'Some difficulty', 'No immediate danger reported')
        self.assertIn('hindi matutukoy', state['messages'][-1]['content'].lower())
        urgent = handle_message(None, 'Sumusuka ako ng dugo', 'Filipino')
        self.assertTrue(urgent['locked'])
        self.assertIn('Magpatingin agad', urgent['messages'][-1]['content'])
        urgent = handle_message(None, 'The voices are telling me to hurt myself')
        self.assertTrue(urgent['locked'])


class ExpandedUITests(unittest.TestCase):
    def test_public_entry_full_width_expanded_tags_and_language(self):
        app = AppTest.from_file(str(Path(__file__).with_name('app.py')), default_timeout=40).run()
        self.assertFalse(app.exception)
        self.assertEqual(list(app.sidebar.radio[0].options), ['Symptom Chat', 'Symptom Checker', 'About & Safety'])
        self.assertTrue(any('max-width:100%!important' in item.value for item in app.markdown))
        app.selectbox(key='chat_language').set_value('Filipino').run()
        app.chat_input[0].set_value('Takot akong tumaba at halos hindi ako kumakain').run()
        self.assertFalse(app.exception)
        self.assertIn('body_image', app.session_state['chat_state']['tags'])
        self.assertIn('food_restriction', app.session_state['chat_state']['tags'])
        self.assertGreater(len(app.multiselect[0].options), 30)
        next(r for r in app.radio if r.key.startswith('chat_safety_')).set_value('No immediate danger reported')
        next(b for b in app.button if b.label == 'Explain my confirmed symptoms').click().run()
        self.assertFalse(app.exception)
        self.assertIn('posibleng paksang', app.session_state['chat_state']['messages'][-1]['content'].lower())


if __name__ == '__main__':
    unittest.main()
