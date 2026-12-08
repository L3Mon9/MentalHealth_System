"""Friendly user-only chat interface; no training or researcher navigation."""
import pandas as pd
import streamlit as st
from mental_health_library import CHAT_SYMPTOMS as SYMPTOMS, TOPICS
from chatbot import DURATIONS, IMPACTS, REVIEWED_ON, handle_message, confirm_reply, transcript_text

STARTERS = [
    ('🌤️  Mood & motivation', 'What is depression?'),
    ('💭  Worry & anxiety', 'What is generalized anxiety disorder?'),
    ('🌱  Food & body image', 'What are eating disorders?'),
    ('🧩  Thoughts & rituals', 'What is OCD?'),
]


def reset_chat():
    for key in list(st.session_state):
        if key.startswith('chat_') and key != 'chat_language':
            del st.session_state[key]


def render_chat():
    if 'chat_state' not in st.session_state:
        st.session_state.chat_state = {'messages': [], 'tags': [], 'locked': False, 'revision': 0}
    state = st.session_state.chat_state
    st.markdown('''<div class="hero chat-hero">
    <span class="eyebrow">MINDCHECK · A LITTLE CLARITY, ONE STEP AT A TIME</span>
    <h1>Let’s talk about how you feel.</h1>
    <p>Kumusta ka? You don’t need the perfect words. Describe what you’ve noticed,
    and we’ll help you explore information and a practical next step.</p>
    <div class="chat-pills"><span>English · Filipino · Taglish</span>
    <span>Source-linked information</span><span>Messages stay in this session</span></div>
    </div>''', unsafe_allow_html=True)

    with st.container(key='chat_toolbar'):
        language_col, new_col, export_col = st.columns([1.2, 1, 1], gap='medium')
        language = language_col.selectbox('Reply language / Wika ng sagot', ['English', 'Filipino'], key='chat_language')
        if new_col.button('＋  New conversation', key='chat_reset', width='stretch', help='Clear this chat and keep your language preference.'):
            reset_chat()
            st.rerun()
        export_col.download_button('↓  Download summary', transcript_text(state), 'mindcheck_chat_summary.txt',
                                    'text/plain', key='chat_export', disabled=not bool(state['messages']),
                                    width='stretch', help='Contains the messages you typed. Save or share only where you choose.')

    st.caption('Educational support, not a diagnosis or a doctor consultation. Review the suggested topics before requesting an explanation. Please leave out names and identifying details.')
    with st.container(key='chat_urgent_notice'):
        st.warning('Need urgent help? If you cannot stay safe, may harm someone, or have severe breathing difficulty or sudden/persistent chest pain, seek urgent in-person care now. Do not wait for this chat.')

    prompt = st.chat_input('Type how you feel… / I-type ang nararamdaman mo…', key='chat_prompt',
                           max_chars=4000, disabled=state['locked'])
    if prompt:
        try:
            st.session_state.chat_state = handle_message(state, prompt, language)
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    if not state['messages']:
        st.markdown('''<div class="chat-welcome"><span class="welcome-icon">🌿</span>
        <h2>A comfortable place to begin</h2>
        <p>You can write a sentence, a few words, or a mix of English and Filipino.</p>
        <div class="chat-steps"><span><b>01</b> Describe what you feel</span>
        <span><b>02</b> Check what we understood</span><span><b>03</b> Explore your next step</span></div>
        </div>''', unsafe_allow_html=True)
        st.caption('For example: “Hirap akong matulog, pagod ako buong araw, at lagi akong nag-aalala.”')

    with st.expander('Explore a topic / Pumili ng paksang aalamin', expanded=not bool(state['messages'])):
        st.caption('These buttons open general information. They do not add symptoms to your assessment.')
        columns = st.columns(4, gap='small')
        for index, ((label, question), column) in enumerate(zip(STARTERS, columns)):
            if column.button(label, key=f'chat_starter_{index}', width='stretch', disabled=state['locked']):
                st.session_state.chat_state = handle_message(state, question, language)
                st.rerun()

    if state['messages']:
        with st.container(key='chat_thread'):
            for message in state['messages']:
                with st.chat_message(message['role'], avatar='🌿' if message['role'] == 'assistant' else '🙂'):
                    st.markdown(message['content'])
        if state['locked']:
            st.error('Condition suggestions are paused. Please seek human support as described above. This chatbot cannot confirm that you are safe.')
        elif state.get('general_info'):
            st.info('Want to talk about your own experience? Type what you feel in the message box below.')
        else:
            render_confirmation(state, language)

    with st.expander('How this chat works & medical sources / Mga sanggunian'):
        st.write('The chat proposes editable tags from wording patterns and remembers tags until you remove or deny them. It can misunderstand context, slang, negation, and symptoms described about another person. Matching a phrase is not a clinical finding.')
        st.write('Information covers the listed mood, anxiety, OCD, trauma, psychosis, attention, autism, eating, and personality-related topics. It does not assess every disorder or calculate disease probabilities. No external AI service receives your messages.')
        st.caption('Downloads contain health information. Clearing the chat does not delete a previously downloaded file.')
        for topic in TOPICS.values():
            st.markdown(f"- [{topic['title']}]({topic['source']})")
    st.caption(f'Sources checked {REVIEWED_ON}. Project-authored wording and replies; independent clinical and language validation remain pending.')


def render_confirmation(state, language):
    revision = state['revision']
    with st.container(key='chat_review'):
        st.markdown('''<div class="review-heading"><span class="eyebrow">LET’S MAKE SURE WE UNDERSTOOD</span>
        <h2>Your words, your corrections.</h2><p>Review the topics below, then add a little context.</p></div>''', unsafe_allow_html=True)
        with st.form(f'chat_confirmation_{revision}'):
            st.subheader('1. Check your symptom tags')
            tags = st.multiselect('Symptoms / experiences described — add or remove tags', list(SYMPTOMS),
                                  default=state['tags'], format_func=SYMPTOMS.get, key=f'chat_tags_{revision}')
            st.caption('Keep only what describes your experience. Earlier tags stay until you remove or deny them. No severity or disease likelihood is inferred.')
            with st.expander('Why were these tags suggested? / Paano nakilala ang salita?'):
                evidence = state.get('evidence', {})
                st.dataframe(pd.DataFrame([{'Recognized topic': SYMPTOMS[tag], 'Matched wording': evidence.get(tag, 'Manually selected')}
                                           for tag in state['tags']], columns=['Recognized topic', 'Matched wording']),
                             hide_index=True, width='stretch')
                st.caption('These are editable wording matches. Repeating a sentence does not increase a score.')
            st.subheader('2. Add a little context')
            a, b = st.columns(2, gap='medium')
            duration = a.selectbox('How long has this been happening?', DURATIONS, key=f'chat_duration_{revision}')
            impact = b.selectbox('Effect on daily life', IMPACTS, key=f'chat_impact_{revision}')
            st.subheader('3. Your immediate safety')
            safety = st.radio('Right now, do you need immediate help for thoughts of harm, inability to stay safe, or a physical emergency?',
                              ['Not answered / Unsure', 'No immediate danger reported', 'Immediate help needed'],
                              key=f'chat_safety_{revision}')
            st.divider()
            if st.form_submit_button('Explain my confirmed symptoms', type='primary', width='stretch'):
                try:
                    state['language'] = language
                    st.session_state.chat_state = confirm_reply(state, tags, duration, impact, safety)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            st.caption('Your explanation will include source-linked information and care options—not a diagnosis or prescription.')
