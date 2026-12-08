"""English/Filipino educational replies using the curated source library."""
from guidance import SOURCES
from mental_health_library import CHAT_SYMPTOMS, topic_matches

SLEEP_SOURCE = 'https://www.nhs.uk/conditions/insomnia/'


def compose_reply(features, duration, impact, language='English'):
    selected = set(features)
    tl = language == 'Filipino'
    if not selected:
        return ('Walang kinumpirmang sintomas. Hindi matutukoy rito ang kondisyon. Kung may alalahanin, kumonsulta sa propesyonal; hindi nito naaalis ang posibilidad ng sakit.' if tl else
                'No symptoms were confirmed. I cannot identify a condition from this. An empty list cannot rule out illness; discuss concerns with a health care professional.')
    topics = topic_matches(selected)
    lines = ['**Batay sa paglalarawang kinumpirma mo**' if tl else '**Based on the description you confirmed**',
             ', '.join(CHAT_SYMPTOMS[key] for key in CHAT_SYMPTOMS if key in selected),
             '**Mga posibleng paksang ipasuri — hindi diagnosis**' if tl else '**Possible topics for assessment — not diagnoses**']
    for key, topic, evidence in topics:
        source_label = 'NIMH: depression' if key == 'depression' else ('NHS' if 'nhs.uk' in topic['source'] else 'NIMH')
        lines.extend([f"### {topic['title']}", topic['tl'] if tl else topic['en'],
                      ('Mga binanggit na palatandaan: ' if tl else 'Matched topic signs: ') + ', '.join(CHAT_SYMPTOMS[tag] for tag in evidence),
                      f"[{source_label}: source information]({topic['source']})",
                      '**Tanong para mas malinaw:** ' + topic['question_tl'] if tl else '**A useful follow-up:** ' + topic['question_en']])
    if not topics:
        lines.append('Hindi sapat ang mga palatandaang ito para tumukoy ng isang partikular na paksa. Maaaring may magkakapatong na sanhi. Hindi ito nangangahulugang walang problema.' if tl else
                     'These signs are nonspecific and do not support a more specific topic match. Many mental or physical causes can overlap. No match does not mean nothing is wrong.')
    if 'sleep' in selected:
        lines.append(('Ang hirap sa pagtulog ay maaaring kaugnay ng insomnia, stress, routine, gamot, o ibang sanhi. ' if tl else
                      'Sleep difficulty may relate to insomnia, stress, routines, medicines, or another cause. ') + f'[NHS: insomnia]({SLEEP_SOURCE})')
    lines.append('**Susunod na hakbang**' if tl else '**Your next step**')
    if impact == 'Unable to manage basic needs':
        step = ('Magpa-urgent in-person assessment ngayong araw kung hindi makakain, makainom, o maalagaan ang sarili. Magpatulong sa taong pinagkakatiwalaan.' if tl else
                'Seek urgent in-person assessment today if you cannot eat, drink, or care for yourself. Ask someone you trust to help you get care.')
    elif selected & {'hallucinations', 'unusual_beliefs', 'disorganized_thinking', 'purging', 'food_restriction'}:
        step = ('Magpatingin nang maagap sa doktor o mental health professional, lalo na kung bago, lumalala, o nakaaapekto sa pagkain o pang-araw-araw na gawain. Kung hindi ligtas o may malubhang pisikal na sintomas, humingi agad ng emergency na tulong.' if tl else
                'Arrange a prompt medical or mental health assessment, especially for new or worsening changes, purging, or major restriction of food. Seek urgent in-person help for inability to stay safe or serious physical symptoms.')
    elif duration in ['2–4 weeks', 'More than a month'] or impact in ['Some difficulty', 'A lot of difficulty']:
        step = ('Magpa-appointment sa doktor o mental health professional. Mas maagang humingi ng tulong kung malubha o lumalala; hindi kailangang maghintay ng dalawang linggo.' if tl else
                'Arrange an appointment with a primary care or mental health professional. Seek help sooner if symptoms are severe or worsening; you do not need to wait two weeks.')
    else:
        step = ('Maaaring humingi ng propesyonal na payo anumang oras na may alalahanin. Hindi garantiya ng kaligtasan ang maikli o hindi tiyak na tagal.' if tl else
                'Seek professional advice whenever you are concerned. Short or uncertain duration does not establish low risk.')
    lines.extend([step, f"[NIMH: getting help]({SOURCES['Self-care and seeking help']})"])
    if not selected & {'purging', 'food_restriction', 'binge_eating', 'eating_disturbance', 'body_image'}:
        lines.extend(['**Maliit na hakbang habang naghahanap ng suporta**' if tl else '**While arranging support**',
                      'Makipag-usap sa taong pinagkakatiwalaan at pumili ng isang kayang gawin ngayong araw. Ang pangkalahatang self-care ay hindi kapalit ng paggamot.' if tl else
                      'Consider contacting someone you trust and choosing one manageable task today. General self-care does not replace treatment.',
                      f"[NIMH: self-care]({SOURCES['Self-care and seeking help']})"])
    lines.append('Hindi ito tiyak na diagnosis, reseta, o porsiyento ng posibilidad ng sakit. Maraming kondisyon ang may magkakaparehong sintomas. Huwag magbago ng gamot batay rito. Kung menor de edad, humingi rin ng tulong sa pinagkakatiwalaang nakatatanda at angkop na clinician.' if tl else
                 'This is not a diagnosis, prescription, or disease probability. Symptoms overlap across conditions. Do not change medicines based on this chat. If you are under 18, involve a trusted adult and an age-appropriate clinician.')
    return '\n\n'.join(lines)
