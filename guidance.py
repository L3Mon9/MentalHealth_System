"""Transparent educational guidance; never a diagnostic or treatment algorithm."""
FEATURES = ['low_mood', 'loss_interest', 'worry', 'sleep', 'energy', 'concentration',
            'appetite', 'worthlessness', 'panic', 'social_withdrawal']
SYMPTOMS = dict(zip(FEATURES, [
    'Feeling sad or empty / Malungkot o walang gana',
    'Less interest in activities / Nawawalan ng interes',
    'Worry or feeling on edge / Sobrang pag-aalala',
    'Sleep changes / Hirap o pagbabago sa pagtulog',
    'Low energy / Madaling mapagod',
    'Difficulty concentrating / Hirap mag-focus',
    'Appetite changes / Pagbabago sa gana sa pagkain',
    'Worthlessness or guilt / Pakiramdam na walang halaga o may kasalanan',
    'Sudden intense fear / Biglaang matinding takot',
    'Withdrawing from others / Paglayo sa mga tao',
]))
SOURCES = {
    'Self-care and seeking help': 'https://www.nimh.nih.gov/health/topics/caring-for-your-mental-health',
    'Depression information': 'https://www.nimh.nih.gov/health/publications/depression',
    'Anxiety information': 'https://www.nimh.nih.gov/health/publications/generalized-anxiety-disorder-gad',
}


def build_guidance(answers, duration, impact):
    """Presence triggers educational cards, not clinical thresholds or risk scores."""
    if set(answers) != set(FEATURES) or any(type(v) is not int or v not in range(4) for v in answers.values()):
        raise ValueError('Complete all ten symptoms using values 0–3.')
    cards = []
    if answers['low_mood'] or answers['loss_interest']:
        cards.append({
            'title': 'Depression and other causes of low mood',
            'reason': 'You reported low mood or reduced interest. These can occur with depression, stress, grief, and other conditions. This questionnaire cannot tell which applies.',
            'care': 'A clinician can assess the cause and discuss psychotherapy and, when appropriate, medication. Do not start, stop, or change medication using this app.',
            'source': SOURCES['Depression information'],
        })
    if answers['worry'] or answers['panic']:
        cards.append({
            'title': 'Anxiety disorders and stress responses',
            'reason': 'You reported worry or sudden intense fear. These experiences may occur with anxiety disorders, stress, or physical health problems. A panic-like episode does not establish panic disorder.',
            'care': 'A professional can assess triggers, duration, and physical causes, and discuss therapy such as CBT and other treatment options. The two-week questionnaire cannot establish generalized anxiety disorder.',
            'source': SOURCES['Anxiety information'],
        })
    steps = ['Reach out to someone you trust and choose one manageable task for today.',
             'Try a regular sleep routine, regular meals, and gentle activity if comfortable.']
    if answers['worry'] or answers['panic']:
        steps.append('If comfortable, sit somewhere quiet and try gentle, unforced breathing or a relaxing activity. Stop if you feel worse.')
    if answers['sleep']:
        steps.append('Keep a consistent wake-up time and reduce screen use before bed.')
    if answers['social_withdrawal']:
        steps.append('Consider one small connection today, such as a message to a supportive friend.')
    if any(answers[k] for k in ['energy', 'sleep', 'appetite', 'concentration']):
        steps.append('Discuss persistent sleep, energy, appetite, or concentration changes with a primary care clinician; physical conditions or medicines can also contribute.')
    persistent = duration in ['2–4 weeks', 'More than a month']
    disruptive = impact in ['Some difficulty', 'A lot of difficulty']
    if impact == 'Unable to manage basic needs':
        next_step = 'Seek urgent in-person assessment today. Ask someone you trust to help you access care, especially if you cannot eat, drink, or care for yourself.'
    elif persistent or disruptive or any(v == 3 for v in answers.values()):
        next_step = 'Arrange an appointment with a primary care or mental health professional. Seek help sooner if symptoms worsen or feel severe; you do not need to wait two weeks.'
    else:
        next_step = 'Monitor how you feel and seek professional advice whenever you are concerned. If symptoms persist, worsen, or affect daily life, arrange an assessment.'
    return {'cards': cards, 'steps': steps, 'next_step': next_step,
            'reported': [SYMPTOMS[k] for k, v in answers.items() if v > 0]}
