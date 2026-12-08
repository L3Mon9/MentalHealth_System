import streamlit as st
from guidance import FEATURES, SYMPTOMS, SOURCES, build_guidance
from chatbot import CHAT_SOURCES
from chat_ui import render_chat
from ui_styles import apply_styles

SCALE = {'Not at all / Hindi': 0, 'A few days / Ilang araw': 1,
         'More than half the days / Madalas': 2, 'Nearly every day / Halos araw-araw': 3}
NAVIGATION = ['Symptom Chat', 'Symptom Checker', 'About & Safety']
st.set_page_config(page_title='MindCheck | Your next step', page_icon='🌿', layout='wide')
apply_styles()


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
    lines.extend(['', 'The absence of listed topics or frequent symptoms does not rule out an illness.',
                  'This questionnaire does not cover all mental or physical health conditions.', '', 'Sources:'])
    lines.extend(SOURCES.values())
    return '\n'.join(lines)


st.sidebar.title('🌿 MindCheck')
st.sidebar.caption('A little clarity. A practical next step.')
page = st.sidebar.radio('Navigation', NAVIGATION)
st.sidebar.divider()
st.sidebar.caption('Chat and questionnaire responses stay in this session. Clear your responses whenever you choose.')
if st.sidebar.button('Clear my symptom responses', width='stretch'):
    for key in list(st.session_state):
        if key.startswith(('q_', 'chat_')) or key in ['personal_result', 'duration', 'impact', 'risk', 'emergency']:
            del st.session_state[key]
    st.rerun()
if st.sidebar.button('I need urgent help', width='stretch'):
    st.session_state.pop('personal_result', None)
    if 'chat_state' in st.session_state:
        st.session_state.chat_state.update(locked=True, tags=[], signal='harm')
    urgent_help()
    st.stop()

if page == 'Symptom Chat':
    render_chat()

elif page == 'Symptom Checker':
    st.markdown('''<div class="hero"><span class="eyebrow">YOUR WELLBEING, ONE STEP AT A TIME</span>
    <h1>How are you feeling today?</h1><p>Kumusta ang pakiramdam mo? Share what you have noticed,
    learn about symptoms, and find a practical next step.</p></div>''', unsafe_allow_html=True)
    st.info('This tool offers general support and information about possible conditions to discuss with a clinician. It cannot diagnose a disorder, prescribe medicine, or promise a cure. It covers selected mental health symptoms only.')
    st.caption('The questions are illustrative, not a validated screening scale. Guidance is available after you submit your answers.')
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
        submitted = st.form_submit_button('Show my guidance / Tingnan ang gabay', type='primary', width='stretch')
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
                           'mindcheck_personal_summary.txt', 'text/plain', width='stretch')
        st.caption('The downloaded file contains sensitive symptom information. Save or share it only where you choose. Use “Clear my symptom responses” to remove the in-app summary.')


else:
    st.title('About MindCheck')
    st.write('MindCheck offers educational mental-health information and practical next steps. It has not been clinically validated and does not replace a health professional.')
    st.subheader('English / Filipino symptom chat')
    st.write('Choose English or Filipino for replies. Describe symptoms or ask a general question such as “Ano ang OCD?” Review the editable tags and matched wording. The chat remembers earlier tags until you remove or deny them. Replies explain possible assessment topics, why they were matched, and relevant follow-up questions with medical-source links. They do not diagnose a disorder.')
    st.write('The vocabulary covers the listed mood, anxiety, trauma, OCD, psychosis, attention, autism, eating, and personality-related topics. It is not a complete catalogue of disorders or a patient training dataset. Phrase matching may misunderstand context, negation, slang, historical descriptions, or another person’s symptoms.')
    st.subheader('How the guidance works')
    st.write('The app uses the symptoms you explicitly select. Low mood or reduced interest opens depression information; worry or sudden fear opens anxiety information. Any nonzero response triggers the relevant topic. These are display rules, not diagnostic criteria, scores, or likelihood estimates. Duration and daily-life impact help tailor the suggestion to seek care.')
    st.write('The tool does not assess all disorders, physical illness, pregnancy-related conditions, mania, psychosis, substance use, or medication effects. The absence of a topic does not rule out a health problem. The questionnaire is not a substitute for a clinical interview or a validated screening instrument.')
    st.subheader('Care and support')
    st.write('There is no single instant cure for a symptom list. A qualified clinician can assess what is causing symptoms and discuss appropriate care. Therapy, practical support, and sometimes medication may be considered after assessment. For children or teens, involve a trusted adult and an age-appropriate clinician.')
    st.write('For immediate danger, serious physical symptoms, or inability to stay safe, contact local emergency services or go to the nearest emergency department. Do not assume chest pain or breathing difficulty is anxiety.')
    st.subheader('Your data')
    st.write('Chat and questionnaire responses stay in the current local session and are not saved to files or a database by this app. No external AI service receives your messages. Chat retains up to 30 messages; clear responses or start a new conversation to remove them. Downloaded summaries contain health information, and clearing the app does not delete those files. Do not enter identifying patient information. This local prototype has no login or access controls.')
    st.subheader('Sources and review')
    for title, url in CHAT_SOURCES.items():
        st.markdown(f'- [{title}]({url})')
    st.caption('Sources checked 8 December 2026. Display rules and English/Filipino wording are project-authored, not endorsed or validated by NIMH. Qualified clinical and language review is required before real-world use.')
