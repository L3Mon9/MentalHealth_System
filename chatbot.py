"""Local, curated health-information chat. No LLM, diagnosis, or demo-model inference."""
import re
import unicodedata
from guidance import SOURCES
from mental_health_library import CHAT_SYMPTOMS as SYMPTOMS, EXTRA_SIGNS, TOPICS, topic_matches
from chat_responses import compose_reply
from wording_packs import wording_rows

REVIEWED_ON = '8 December 2026'
SLEEP_SOURCE = 'https://www.nhs.uk/conditions/insomnia/'
BREATH_SOURCE = 'https://www.nhs.uk/symptoms/shortness-of-breath/'
CHEST_SOURCE = 'https://www.nhs.uk/symptoms/chest-pain/'
CHAT_SOURCES = SOURCES | {'Sleep difficulties (NHS)': SLEEP_SOURCE,
                         'Breathing symptoms (NHS)': BREATH_SOURCE, 'Chest pain (NHS)': CHEST_SOURCE}
DURATIONS = ['Not sure / Hindi sigurado', 'Less than 2 weeks', '2–4 weeks', 'More than a month']
IMPACTS = ['Not sure / Hindi sigurado', 'No difficulty', 'Some difficulty', 'A lot of difficulty', 'Unable to manage basic needs']

# These phrases suggest editable topic tags only. They do not measure symptom frequency.
PHRASES = {
    'low_mood': [r'sad', r'low mood', r'feeling down', r'depress(?:ed|ion)', r'malungkot', r'nalulungkot', r'lulungkot', r'empty'],
    'loss_interest': [r'lost interest', r'loss of interest', r'no interest', r'not interested', r'walang interes', r'wala(?: na)? akong interes', r'nawawalan ng interes', r'walang gana sa (?:gawain|dating ginagawa)'],
    'worry': [r'worr(?:y|ied|ying)', r'anxious', r'anxiety', r'overthink(?:ing)?', r'pag.aalala', r'nag.aalala', r'kinakabahan', r'kaba', r'balisa', r'stress(?:ed)?'],
    'sleep': [r'(?:can.?t|cannot|unable to) sleep', r'not sleeping', r'trouble sleeping', r'difficulty sleeping', r'insomnia', r'hirap (?:ma)?tulog', r'hindi (?:ako )?makatulog', r'(?:di|hindi) (?:ako )?maka(?: )?tulog', r'puyat', r'oversleep(?:ing)?'],
    'energy': [r'tired', r'fatigue', r'exhausted', r'low energy', r'pagod', r'madaling mapagod', r'walang lakas'],
    'concentration': [r'(?:can.?t|cannot) (?:focus|concentrate)', r'trouble concentrating', r'hirap mag.?focus', r'hindi (?:ako )?maka.?focus', r'difficulty concentrating'],
    'appetite': [r'(?:no|lost|loss of|poor) appetite', r'not eating', r'eating too much', r'walang gana(?:ng)? (?:kumain|sa pagkain)', r'wala(?: na)? akong ganang kumain', r'walang ganang kumain', r'appetite changes'],
    'worthlessness': [r'worthless', r'worthlessness', r'guilt', r'walang halaga', r'walang kwenta', r'walang kuwenta'],
    'panic': [r'panic(?:king)?', r'panic attacks?', r'matinding takot', r'biglang takot', r'biglaang takot'],
    'social_withdrawal': [r'isolat(?:ed|ing|ion)', r'withdraw(?:ing|al)', r'avoiding people', r'ayaw (?:kong )?makipag.usap', r'lumalayo sa (?:tao|mga tao)', r'iniiwasan (?:ko )?(?:ang )?(?:mga )?tao'],
}
PHRASES['low_mood'] += [r'sadness', r'persistent sadness', r'walang saya']
PHRASES['loss_interest'] += [r'anhedonia']
PHRASES['concentration'] += [r'inattention', r'trouble focusing', r'hirap tumutok']
PHRASES['appetite'] += [r'wala (?:na )?akong gana(?:ng)? (?:kumain|sa pagkain)']
PHRASES['panic'] += [r'sudden.{0,20}(?:fear|terror)', r'bigla.{0,15}matinding takot']
PHRASES.update({key: patterns for key, (_, patterns) in EXTRA_SIGNS.items()})
CHAT_SOURCES.update({topic['title']: topic['source'] for topic in TOPICS.values()})


def normalize(text):
    return unicodedata.normalize('NFKC', text).lower().replace('’', "'").replace('‘', "'")


for _row in wording_rows():
    # Treat author-written phrases as literals, permitting whitespace/hyphen variation.
    _pattern = re.escape(normalize(_row['phrase'])).replace(r'\ ', r'[\s-]+')
    PHRASES[_row['symptom_key']].append(_pattern)
PHRASES = {key: list(dict.fromkeys(patterns)) for key, patterns in PHRASES.items()}
_MATCHERS = {key: re.compile(r'(?<!\w)(?:' + '|'.join(patterns) + r')(?!\w)')
             for key, patterns in PHRASES.items()}


def negated(text, start):
    """Conservative short-window negation; never treated as a clinical language parser."""
    prefix = re.split(r'[.!?;,\n]|\b(?:but|pero|and|at)\b', text[:start])[-1]
    tokens = re.findall(r"[a-z']+", prefix)[-5:]
    return bool(set(tokens) & {'no', 'not', 'never', "don't", 'deny', 'denies', 'without', 'hindi', 'di', 'wala'})


def find_mentions(message):
    text = normalize(message)
    matches = {}
    for feature, matcher in _MATCHERS.items():
        for match in matcher.finditer(text):
            if not negated(text, match.start()):
                matches[feature] = message[match.start():match.end()]
                break
    return matches


def find_denials(message):
    text = normalize(message)
    positive = find_mentions(message)
    return {key for key, matcher in _MATCHERS.items() if key not in positive and
            any(negated(text, match.start()) for match in matcher.finditer(text))}


def information_topics(message):
    text = normalize(message).strip(' ?.!')
    names = {'depression': ['depression', 'depresyon', 'major depressive disorder'],
             'bipolar': ['bipolar', 'bipolar disorder'], 'gad': ['gad', 'generalized anxiety disorder'],
             'panic': ['panic disorder'], 'ocd': ['ocd', 'obsessive compulsive disorder', 'obsessive-compulsive disorder'],
             'ptsd': ['ptsd', 'post traumatic stress disorder', 'post-traumatic stress disorder'],
             'psychosis': ['psychosis', 'schizophrenia'], 'adhd': ['adhd'], 'autism': ['autism', 'asd'],
             'eating': ['eating disorders', 'eating disorder', 'anorexia', 'bulimia', 'binge-eating disorder'],
             'personality': ['personality disorder', 'antisocial personality disorder'],
             'borderline': ['borderline personality disorder', 'bpd']}
    asking = bool(re.search(r'what is|what are|ano (?:ang|yung)|tell me about|explain|impormasyon|information about|meaning', text))
    return [key for key, aliases in names.items()
            if any((asking and re.search(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', text)) or text == alias for alias in aliases)]


def information_reply(keys, language):
    tl = language == 'Filipino'
    lines = ['**Pangkalahatang impormasyon lamang — hindi konklusyon tungkol sa iyo.**' if tl else
             '**General information only — not a conclusion about you.**']
    for key in keys:
        topic = TOPICS[key]
        lines.extend([f"### {topic['title']}", topic['tl'] if tl else topic['en'], f"[Medical source]({topic['source']})"])
    lines.append('Kung gusto mong ilarawan ang nararamdaman mo, mag-type ng sintomas at itama ang mga tag bago humingi ng paliwanag.' if tl else
                 'To discuss a description of symptoms, type what you feel and review the suggested tags before requesting an explanation.')
    return '\n\n'.join(lines)


def safety_signals(message):
    """Limited phrase flags only. All chats also require direct safety confirmation."""
    text = normalize(message)
    harm = [r"(?:want|plan|going|planning) to (?:kill|hurt|harm) (?:myself|someone)",
            r"(?:don't|do not) want to (?:live|be alive)", r'want to die', r'end my life',
            r'(?:ayoko|ayaw ko)(?: na)?(?:ng)? (?:mabuhay|buhay)', r'gusto(?: ko)?(?: na| nang)? mamatay',
            r'magpakamatay', r'pagpapakamatay', r'sasaktan ko (?:ang )?(?:sarili|siya)',
            r"(?:cannot|can't|not|hindi) (?:stay|keep myself|ako)? ?safe",
            r'hindi ako ligtas', r'overdos(?:e|ed|ing)', r'killing myself']
    for pattern in harm:
        if re.search(pattern, text):
            return 'harm'
    if re.search(r'(?:voices?|boses).{0,60}(?:tell|telling|utos|inuutusan).{0,40}(?:kill|hurt|harm|manakit|saktan|patayin)', text):
        return 'harm'
    if re.search(r'vomit(?:ing)? blood|sumusuka (?:ako )?ng dugo|faint(?:ed|ing)|nahimatay|severe dehydration', text):
        return 'medical'
    for pattern in [r'suicid(?:al|e)', r'self.harm', r'hurt myself', r'harm myself']:
        for match in re.finditer(pattern, text):
            if not negated(text, match.start()):
                return 'harm'
    # These trigger a medical check, never an anxiety label. Negation is deliberately
    # not used to give clearance for possible serious physical symptoms.
    physical = [r'chest pain', r'chest (?:tightness|pressure)', r'(?:sakit|masakit|pananakit).{0,20}dibdib',
                r'hirap (?:akong |ako )?huminga', r'cannot breathe', r"can't breathe", r'shortness of breath',
                r'difficulty breathing', r'not breathing', r'(?:blue|grey) lips', r'coughing (?:up )?blood']
    return 'physical' if any(re.search(pattern, text) for pattern in physical) else None


def urgent_reply(kind='harm', language='English'):
    if language == 'Filipino':
        if kind == 'harm':
            return ('**Humingi agad ng tulong sa isang tao.** Kung maaari mong saktan ang sarili o ibang tao, nakapag-overdose, o hindi mo mapanatiling ligtas ang sarili, tumawag sa lokal na emergency services o pumunta sa pinakamalapit na emergency department. '
                    'Magpasama sa pinagkakatiwalaang tao. Kung ligtas gawin, lumayo sa mga bagay na maaaring gamitin sa pananakit. Hindi kayang suriin ng chat ang kaligtasan mo. Naka-pause ang mga mungkahing paksa; simulan lamang ang bagong usapan kapag handa ka na.')
        return ('**Magpatingin agad kung kasalukuyan o malubha ang pisikal na sintomas.** Kung may matinding hirap huminga, biglaan o tuloy-tuloy na pananakit ng dibdib, pagkawala ng malay, matinding dehydration, o pagsusuka ng dugo, humingi agad ng emergency na tulong. '
                'Huwag magmaneho nang mag-isa. Para sa ibang hindi maipaliwanag na sintomas, magpatingin nang maagap. Hindi dapat ipalagay na anxiety lamang ito. '
                f'[NHS: dibdib]({CHEST_SOURCE}) · [NHS: paghinga]({BREATH_SOURCE})')
    if kind == 'medical':
        return ('**Please seek urgent medical assessment / Magpatingin agad.** Your message mentions a potentially serious physical symptom such as fainting, severe dehydration, or vomiting blood. '
                'If this is happening now, contact local emergency services or get urgent in-person care. The chat cannot determine the cause. '
                'Ask someone you trust to help you access care. No mental-disorder suggestion is generated for this response. '
                '[NIMH: eating disorders and physical health](https://www.nimh.nih.gov/health/publications/eating-disorders)')
    if kind == 'physical':
        return ('**Please check whether you need urgent medical care.** Your message includes words about chest pain or breathing problems; this text matcher cannot tell whether they are current, severe, or negated. '
                'If you have severe breathing difficulty, sudden or persistent chest pain, chest pain with breathlessness, pain spreading to your arm or jaw, or blue/grey lips, contact local emergency services now. '
                'Do not drive yourself. For other new or unexplained chest or breathing symptoms, seek medical assessment promptly. Do not assume it is anxiety.\n\n'
                f'[NHS: chest pain]({CHEST_SOURCE}) · [NHS: breathing symptoms]({BREATH_SOURCE})')
    return ('**Please get immediate human support / Humingi agad ng tulong.** '
            'If you may act on thoughts of hurting yourself or someone else, have taken an overdose, or cannot stay safe, contact local emergency services or go to the nearest emergency department now. '
            'Ask a trusted person to stay with you and help you get care. If safe, move away from things you could use to hurt yourself. '
            'Even if you do not intend to act, tell someone you trust and contact a qualified professional promptly. '
            'I cannot assess your safety through chat. This conversation will pause condition suggestions; use “Start a new conversation” when you are ready. No diagnosis is generated.')


def intake_reply(mentions, language='English'):
    if mentions:
        labels = '\n'.join(f'- {SYMPTOMS[key]}' for key in mentions)
        possible = '\n'.join(f'- {topic["title"]}' for _, topic, _ in topic_matches(mentions))
        if language == 'Filipino':
            return ('Salamat sa pag-share. Mga posibleng palatandaang nabanggit:\n\n' + labels +
                    ('\n\n**Mga paksang maaaring ipasuri, hindi diagnosis:**\n' + possible if possible else '') +
                    '\n\n**Kumpirmahin o itama ang mga tag sa ibaba.** Hindi pa ito diagnosis o antas ng kalubhaan. Maaaring magkamali ang pagkakaunawa sa salita, negation, o kung tungkol ito sa ibang tao.')
        return ('Salamat sa pag-share. I found possible mentions of these topics:\n\n' + labels +
                ('\n\n**Possible assessment topics, not diagnoses:**\n' + possible if possible else '') +
                '\n\n**Please confirm or correct the symptom tags below.** A phrase match may miss context, negation, or symptoms about someone else. '
                'I have not assigned a disorder or assumed how severe or frequent the symptoms are. Add duration, daily-life impact, and safety context to receive source-based information.')
    if language == 'Filipino':
        return ('Hindi ko matiyak kung anong mga suportadong sintomas ang inilalarawan. Pumili o magdagdag ng angkop na tag sa ibaba, o ilarawan muli ang nararamdaman. '
                'Ang walang match ay hindi nangangahulugang walang sakit. Kung may alalahanin, kumonsulta sa doktor o mental health professional.')
    return ('I could not confidently match your wording to the supported mental-health topics. '
            'Please choose or correct symptom tags below, or describe what you feel using other words. '
            'For example: “Hirap akong matulog at palagi akong nag-aalala.” '
            'This chatbot does not assess general physical illness. A clinician can help with physical or unexplained symptoms. '
            'No match does not mean that nothing is wrong.')


def source_reply(features, duration, impact, language='English'):
    if set(features) - set(SYMPTOMS):
        raise ValueError('Unknown symptom tag.')
    if duration not in DURATIONS or impact not in IMPACTS:
        raise ValueError('Choose valid duration and daily-life context.')
    return compose_reply(features, duration, impact, language)


def handle_message(state, message, language='English'):
    """Return a new serializable session state; no file, network, or database writes."""
    if not isinstance(message, str) or not message.strip():
        raise ValueError('Please type a symptom or question.')
    if len(message) > 4000:
        raise ValueError('Please keep each message to 4,000 characters or fewer.')
    state = state or {'messages': [], 'tags': [], 'locked': False, 'revision': 0}
    updated = {**state, 'messages': list(state['messages']), 'language': language}
    updated['messages'].append({'role': 'user', 'content': message.strip()})
    signal = safety_signals(message)
    if signal or state.get('locked'):
        updated.update(locked=True, tags=[], signal=signal or state.get('signal', 'harm'))
        answer = urgent_reply(updated['signal'], language)
    elif information_topics(message):
        updated.update(general_info=True, revision=state.get('revision', 0) + 1)
        answer = information_reply(information_topics(message), language)
    else:
        mentions = find_mentions(message)
        denied = find_denials(message)
        tags = [tag for tag in state.get('tags', []) if tag not in denied]
        tags = list(dict.fromkeys(tags + list(mentions)))
        updated.update(tags=tags, evidence={**state.get('evidence', {}), **mentions}, general_info=False, revision=state.get('revision', 0) + 1)
        answer = intake_reply({tag: updated['evidence'].get(tag, '') for tag in tags}, language)
    updated['messages'].append({'role': 'assistant', 'content': answer})
    # Bound in-memory history. Current turns remain complete user/assistant pairs.
    updated['messages'] = updated['messages'][-30:]
    return updated


def confirm_reply(state, tags, duration, impact, safety):
    if not state or state.get('locked'):
        raise ValueError('Start a new conversation to continue.')
    updated = {**state, 'messages': list(state['messages'])}
    if safety == 'Immediate help needed':
        updated.update(locked=True, tags=[], signal='harm')
        reply = urgent_reply(language=state.get('language', 'English'))
    elif safety != 'No immediate danger reported':
        reply = ('No condition-specific interpretation was generated because immediate safety is uncertain or unanswered. '
                 'If you may be unsafe, seek immediate human support. You can also read the general sources in About & Safety.')
    else:
        reply = source_reply(tags, duration, impact, state.get('language', 'English'))
        updated.update(tags=list(tags), duration=duration, impact=impact)
    updated['messages'].extend([
        {'role': 'user', 'content': 'Confirmed topics: ' + (', '.join(SYMPTOMS[key] for key in tags) or 'none') +
         f'. Duration: {duration}. Daily-life impact: {impact}. Safety response: {safety}.'},
        {'role': 'assistant', 'content': reply},
    ])
    updated['messages'] = updated['messages'][-30:]
    return updated


def transcript_text(state):
    header = ('MindCheck — educational chat summary\nNot a diagnosis or doctor consultation. '
              'Local phrase matching and curated source-linked information; not a generative AI model.\n\n')
    return header + '\n\n'.join(f"{message['role'].upper()}:\n{message['content']}" for message in state['messages'])
