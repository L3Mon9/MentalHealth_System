"""Curated educational vocabulary and source-linked topics, not patient training data."""
from guidance import SYMPTOMS

EXTRA_SIGNS = {
    'muscle_tension': ('Muscle tension / Paninigas o tensyon ng kalamnan', [r'muscle tension', r'tense muscles', r'naninigas.{0,15}kalamnan', r'tensyon sa kalamnan']),
    'irritability': ('Irritability / Madaling mainis', [r'irritability', r'irritable', r'madaling mainis', r'madalas mainis']),
    'restlessness': ('Restlessness / Hindi mapakali', [r'restlessness', r'restless', r'hindi mapakali']),
    'reduced_expression': ('Reduced emotional expression / Nabawasang pagpapakita ng emosyon', [r'reduced emotional expression', r'flat affect', r'walang ekspresyon.{0,15}mukha']),
    'high_energy': ('Unusually elevated energy / Di-karaniwang sobrang sigla', [r'abnormally high energy', r'unusually (?:high|elevated) (?:energy|mood)', r'high energy', r'sobrang sigla', r'sobrang energetic', r'manic episode', r'mania', r'hypomania']),
    'reduced_sleep_need': ('Less need for sleep without tiredness / Kaunting tulog pero hindi pagod', [r'reduced need for sleep', r'(?:little|less) sleep.{0,30}(?:not tired|full of energy)', r'kaunti(?:ng)? tulog.{0,25}(?:hindi pagod|masigla)', r'hindi (?:ako )?inaantok kahit.{0,15}(?:tulog|puyat)']),
    'racing_thoughts': ('Racing thoughts / Mabilis at sunod-sunod na mga iniisip', [r'racing thoughts', r'thoughts (?:are )?racing', r'sunod.sunod (?:ang |na )?(?:mga )?iniisip', r'ang bilis ng (?:mga )?iniisip']),
    'rapid_speech': ('Very rapid speech / Di-karaniwang mabilis magsalita', [r'rapid speech', r'pressured speech', r'talking (?:very )?fast', r'mabilis (?:ako )?magsalita']),
    'grandiosity': ('Unusually inflated self-confidence / Di-karaniwang labis na kumpiyansa', [r'inflated self.esteem', r'grandiosity', r'feel invincible', r'(?:may|meron akong) (?:superpowers|espesyal na kapangyarihan)']),
    'risky_behavior': ('Unusual risky or impulsive behavior / Mapanganib o padalos-dalos na kilos', [r'risky behavio(?:u)?r', r'impulsive (?:spending|behavio(?:u)?r)', r'reckless spending', r'gastos nang gastos', r'padalos.dalos']),
    'intrusive_thoughts': ('Unwanted intrusive thoughts / Paulit-ulit na hindi gustong mga isipin', [r'intrusive thoughts', r'unwanted.{0,25}(?:thoughts|urges)', r'obsessions?', r'hindi (?:ko )?gustong (?:mga )?(?:isipin|kaisipan)', r'paulit.ulit.{0,25}(?:ayaw|hindi gusto).{0,15}(?:isip|kaisipan)']),
    'compulsions': ('Repetitive rituals/checking / Paulit-ulit na ritwal o pag-check', [r'compulsions?', r'(?:repetitive|mental) rituals', r'repetitive behavio(?:u)?rs?', r'repeated(?:ly)? (?:checking|washing)', r'keep checking', r'paulit.ulit (?:kong |akong |na )?(?:chinecheck|tinitingnan|naghuhugas|hinuhugasan)', r'ritwal']),
    'trauma': ('Experience or reminders of trauma / Karanasan o alaala ng trauma', [r'traumatic event', r'trauma', r'after (?:an? |the )?(?:assault|accident|abuse)', r'pagkatapos ng (?:aksidente|pang.aabuso|karahasan)']),
    'flashbacks': ('Intrusive memories/flashbacks / Bumabalik na matitinding alaala', [r'flashbacks?', r'intrusive memories', r'reliving (?:the )?(?:event|trauma)', r'parang nangyayari ulit', r'bumabalik (?:ang |yung )?(?:pangyayari|alaala)']),
    'nightmares': ('Recurring nightmares / Paulit-ulit na bangungot', [r'nightmares?', r'bangungot']),
    'avoidance': ('Avoiding reminders / Pag-iwas sa nagpapaalala ng karanasan', [r'avoid(?:ing|ance)? (?:of )?(?:triggers|reminders)', r'iniiwasan.{0,25}(?:nagpapaalala|alaala)', r'umiiwas sa nagpapaalala']),
    'hypervigilance': ('Constant alertness/easily startled / Laging nakaalerto o madaling magulat', [r'hypervigilance', r'hypervigilant', r'easily startled', r'constantly on guard', r'laging (?:nakaalerto|nakabantay)', r'madaling magulat']),
    'hallucinations': ('Hearing/seeing things others do not / May naririnig o nakikitang hindi nararanasan ng iba', [r'hallucinations?', r'hearing voices', r'hear voices', r'hear(?:ing)? things others (?:do not|don.t)', r'see(?:ing)? things others (?:do not|don.t)', r'nakakarinig (?:ako )?(?:ng )?(?:boses|mga boses)', r'may naririnig.{0,35}(?:boses|walang)', r'may nakikita.{0,35}(?:wala|hindi nakikita)']),
    'unusual_beliefs': ('Distressing unusual beliefs / Nakababahalang di-karaniwang paniniwala', [r'delusions?', r'fixed false beliefs', r'people (?:are )?reading my mind', r'(?:tv|television).{0,20}(?:messages|talking to me)', r'nababasa (?:nila|ng iba) (?:ang )?isip ko', r'may sumusubaybay sa akin']),
    'disorganized_thinking': ('Confused/disorganized thinking or speech / Magulong pag-iisip o pananalita', [r'disorgani[sz]ed (?:speech|thinking|behavio(?:u)?r)', r'incoherent speech', r'magulo (?:ang |yung )?(?:isip|pananalita)', r'hindi magkakaugnay.{0,15}(?:sinasabi|isip)']),
    'forgetfulness': ('Frequent forgetfulness / Madalas makalimot', [r'forgetfulness', r'forgetful', r'frequently forget', r'laging nakakalimot', r'madalas (?:akong )?makalimot']),
    'disorganization': ('Difficulty organizing tasks / Hirap mag-organisa ng gawain', [r'disorgani[sz]ation', r'trouble (?:staying )?organi[sz]ed', r'hirap mag.organisa', r'hindi maayos.{0,15}gawain']),
    'hyperactivity': ('Restlessness/fidgeting / Hindi mapakali o laging kumikilos', [r'hyperactivity', r'hyperactive', r'fidget(?:ing)?', r'excessive talking', r'hindi mapakali', r'galaw nang galaw']),
    'impulsivity': ('Interrupting/difficulty waiting / Pagsabat o hirap maghintay', [r'impulsivity', r'interrupt(?:ing)?', r'difficulty waiting', r'trouble waiting', r'hirap maghintay', r'laging sumasabat']),
    'social_communication': ('Social-communication differences / Pagkakaiba o hirap sa pakikipag-ugnayan', [r'social communication', r'social (?:interaction|cues)', r'hirap (?:akong )?(?:umintindi ng social cues|makipag.ugnayan)', r'hindi ko maintindihan.{0,15}(?:social cues|ekspresyon)', r'hirap makipag.usap mula pagkabata']),
    'repetitive_patterns': ('Repetitive movements/need for sameness / Paulit-ulit na kilos o mahigpit na routine', [r'repetitive (?:patterns|movements)', r'restricted.{0,15}behavio(?:u)?r', r'need for sameness', r'hand flapping', r'paulit.ulit na (?:kilos|galaw)', r'ayaw (?:ko )?(?:ng )?pagbabago sa routine']),
    'focused_interests': ('Intense focused interests / Matinding pagtutok sa tiyak na interes', [r'intense(?:ly)? focused interests?', r'restricted interests?', r'intense interests?', r'sobrang tutok sa (?:isang )?interes']),
    'sensory_sensitivity': ('Sensory sensitivity / Sensitibo sa tunog, liwanag o haplos', [r'sensory sensitivity', r'sensory sensitivities', r'sensory overload', r'sensitibo sa (?:tunog|ingay|ilaw|liwanag|haplos)', r'hindi ko kaya (?:ang )?(?:ingay|malakas na tunog)']),
    'body_image': ('Distress/preoccupation about weight or shape / Matinding pag-aalala sa timbang o hugis ng katawan', [r'preoccupation with.{0,30}(?:weight|shape)', r'body weight or shape', r'body (?:weight|shape|image)', r'fear of (?:gaining weight|getting fat)', r'takot (?:akong |ako )?tumaba', r'obsessed.{0,20}(?:weight|shape|timbang)', r'sobrang (?:alala|pag.aalala) sa (?:timbang|katawan)']),
    'food_restriction': ('Marked food restriction / Matinding paglilimita sa pagkain', [r'(?:severe |extreme |strict )?food restriction', r'restrict(?:ing|ion)?.{0,15}(?:food intake|eating)', r'skipping meals to lose weight', r'halos hindi (?:ako )?kumakain', r'tinitipid ko (?:ang )?pagkain para pumayat', r'nililimitahan.{0,15}pagkain', r'(?:severe|extreme) food']),
    'binge_eating': ('Loss of control during eating / Hirap kontrolin ang maramihang pagkain', [r'binge.eat(?:ing)?', r'binges?', r'loss of control.{0,20}eat', r'cannot stop eating', r"can.t stop eating", r'hindi (?:ko )?mapigilan (?:ang )?(?:pagkain|kumain)', r'kain nang kain.{0,20}(?:hindi|di).{0,10}(?:mapigil|makontrol)']),
    'purging': ('Vomiting/purging to control weight / Pagsusuka o purging para kontrolin ang timbang', [r'purging', r'self.induced vomiting', r'mak(?:ing|e) myself vomit', r'vomit.{0,20}(?:lose weight|after eating)', r'isinusuka (?:ko )?(?:ang )?kinain', r'pinapasuka (?:ko )?(?:ang )?sarili', r'laxative misuse']),
    'eating_disturbance': ('Distressing eating patterns / Nakababahalang pagbabago sa paraan ng pagkain', [r'(?:severe )?disturbances? in eating behavio(?:u)?rs?', r'disordered eating', r'eating disorder', r'problema sa pagkain.{0,20}(?:timbang|katawan)']),
    'emotional_regulation': ('Difficulty managing emotions / Hirap kontrolin ang matitinding emosyon', [r'emotional (?:dysregulation|regulation)', r'trouble (?:regulating|controlling) (?:my )?emotions', r'hirap (?:akong )?kontrolin.{0,15}emosyon', r'matinding pagbabago ng emosyon']),
    'relationship_instability': ('Repeated relationship instability / Paulit-ulit na matinding problema sa relasyon', [r'unstable relationships', r'interpersonal relationships', r'relationship instability', r'paulit.ulit.{0,20}problema sa relasyon', r'pabago.bago.{0,15}relasyon']),
    'abandonment_fear': ('Intense fear of abandonment / Matinding takot na iwan', [r'fear of abandonment', r'fear of being abandoned', r'takot (?:akong |ako )?iwan', r'natatakot (?:akong |ako )?iwan']),
    'longstanding_patterns': ('Long-standing rigid patterns / Matagal nang paulit-ulit at mahirap baguhing pattern', [r'long.standing.{0,25}(?:patterns?|rigid)', r'rigid patterns', r'since (?:my )?(?:childhood|teens)', r'mula (?:pa )?(?:noong )?(?:pagkabata|kabataan)', r'matagal nang.{0,20}(?:pattern|ugali|paulit.ulit)']),
}

CHAT_SYMPTOMS = SYMPTOMS | {key: label for key, (label, _) in EXTRA_SIGNS.items()}
TOPICS = {
    'depression': {'title': 'Depression-related concerns / Mga sintomas na kaugnay ng depresyon',
        'any': ['low_mood', 'loss_interest'], 'source': 'https://www.nimh.nih.gov/health/publications/depression',
        'en': 'Persistent low mood and reduced enjoyment can occur with depression, grief, stress, or other problems. Matching these words does not establish major depressive disorder.',
        'tl': 'Ang matagal na lungkot at pagkawala ng interes ay maaaring may kaugnayan sa depresyon, pagdadalamhati, stress, o ibang sanhi. Hindi sapat ang text upang sabihing may major depressive disorder.',
        'question_en': 'How long has the low mood or loss of interest lasted, and how does it affect daily life?',
        'question_tl': 'Gaano na katagal ang lungkot o pagkawala ng interes, at paano nito naaapektuhan ang araw-araw?'} ,
    'bipolar': {'title': 'Elevated-mood / bipolar-related assessment', 'anchor': ['high_energy', 'reduced_sleep_need'], 'companions': ['high_energy', 'reduced_sleep_need', 'racing_thoughts', 'rapid_speech', 'grandiosity', 'risky_behavior'], 'minimum': 2,
        'source': 'https://www.nimh.nih.gov/health/publications/bipolar-disorder',
        'en': 'Unusual energy together with reduced need for sleep, racing thoughts, or risky changes warrants assessment for an elevated-mood episode. Bipolar disorder is one possibility a clinician may consider; medicines, substances, and other conditions can also contribute. Seek prompt care for marked changes or prolonged lack of sleep.',
        'tl': 'Ang di-karaniwang sigla kasabay ng kaunting pangangailangan sa tulog o mabilis na pag-iisip ay dapat masuri. Isa lamang sa posibleng titingnan ng propesyonal ang bipolar disorder; maaari ring may ibang sanhi.',
        'question_en': 'Is this a clear change from your usual self, and how many days has the higher energy or reduced need for sleep lasted?',
        'question_tl': 'Malinaw bang iba ito sa karaniwan mong sarili, at ilang araw nang mataas ang sigla o kaunti ang kailangan mong tulog?'} ,
    'gad': {'title': 'Anxiety / generalized-worry concerns', 'any': ['worry'], 'source': 'https://www.nimh.nih.gov/health/publications/generalized-anxiety-disorder-gad',
        'en': 'Persistent difficult-to-control worry can occur with anxiety disorders or stress. Generalized anxiety disorder requires a broader assessment, including duration and other causes; everyday worry is not enough for a diagnosis.',
        'tl': 'Ang matagal at mahirap kontroling pag-aalala ay maaaring may kaugnayan sa anxiety o stress. Kailangan ng mas malawak na pagsusuri bago matukoy ang GAD.',
        'question_en': 'Is the worry hard to control, and has it persisted across different situations over months?',
        'question_tl': 'Mahirap bang pigilan ang pag-aalala, at ilang buwan na ba ito sa iba’t ibang sitwasyon?'} ,
    'panic': {'title': 'Panic attacks / panic-disorder concerns', 'any': ['panic'], 'source': 'https://www.nimh.nih.gov/health/publications/panic-disorder-when-fear-overwhelms',
        'en': 'Sudden fear may be a panic attack, but one attack does not establish panic disorder. Physical symptoms need medical assessment where appropriate; chest pain or breathing difficulty must not simply be assumed to be panic.',
        'tl': 'Ang biglaang takot ay maaaring panic attack, ngunit hindi ibig sabihing panic disorder agad. Huwag ipagpalagay na panic lang ang pananakit ng dibdib o hirap huminga.',
        'question_en': 'Do episodes arrive unexpectedly, and do you avoid situations because you fear another episode?',
        'question_tl': 'Biglaan bang dumarating ang mga episode, at may iniiwasan ka ba dahil natatakot kang maulit?'} ,
    'ocd': {'title': 'Obsessive-compulsive concerns / OCD information', 'any': ['intrusive_thoughts', 'compulsions'], 'source': 'https://www.nimh.nih.gov/health/publications/obsessive-compulsive-disorder-when-unwanted-thoughts-or-repetitive-behaviors-take-over',
        'en': 'Distressing unwanted thoughts or repeated rituals can occur with OCD and other difficulties. Intrusive thoughts are not the same as wanting to act on them. A clinician can assess distress, time spent, and the function of rituals.',
        'tl': 'Ang hindi gustong isipin o paulit-ulit na ritwal ay maaaring may kaugnayan sa OCD o ibang suliranin. Hindi katumbas ng kagustuhang kumilos ang pagkakaroon ng intrusive thoughts.',
        'question_en': 'How much time do these thoughts or rituals take, and do you feel driven to repeat an action to reduce distress?',
        'question_tl': 'Gaano karaming oras ang nauubos dito, at napipilitan ka bang ulitin ang isang kilos para mabawasan ang kaba?'} ,
    'ptsd': {'title': 'Trauma-related / PTSD assessment', 'anchor': ['trauma', 'flashbacks'], 'companions': ['trauma', 'flashbacks', 'nightmares', 'avoidance', 'hypervigilance'], 'minimum': 2, 'source': 'https://www.nimh.nih.gov/health/publications/post-traumatic-stress-disorder-ptsd',
        'en': 'Intrusive memories and other persistent reactions after trauma may warrant PTSD assessment. Many reactions after trauma have other explanations. You do not have to describe the traumatic event in this chat.',
        'tl': 'Ang bumabalik na alaala at patuloy na epekto ng trauma ay maaaring kailangang suriin para sa PTSD. Hindi mo kailangang ikuwento ang detalye ng trauma rito.',
        'question_en': 'Without describing the event, how long have the reactions lasted and are they disrupting sleep or daily activities?',
        'question_tl': 'Hindi kailangan ang detalye ng pangyayari: gaano na katagal ang epekto, at naaapektuhan ba ang tulog o gawain mo?'} ,
    'psychosis': {'title': 'Unusual perceptions / psychosis-spectrum assessment', 'any': ['hallucinations', 'unusual_beliefs', 'disorganized_thinking'], 'source': 'https://www.nimh.nih.gov/health/publications/understanding-psychosis',
        'en': 'Hearing or seeing things others do not, or distressing changes in thinking, deserve prompt assessment. These can have several mental or physical causes and do not by themselves establish schizophrenia. The chat cannot verify whether a belief or perception is true.',
        'tl': 'Ang di-karaniwang naririnig, nakikita, o pagbabago sa pag-iisip ay dapat maipatingin agad. Maraming posibleng sanhi at hindi ito awtomatikong schizophrenia. Hindi kayang patunayan ng chat ang isang paniniwala o persepsyon.',
        'question_en': 'Is this new or worsening? If voices tell you to harm yourself or someone else, or you cannot stay safe, seek emergency help now.',
        'question_tl': 'Bago ba ito o lumalala? Kung may boses na nag-uutos na manakit o hindi ka ligtas, humingi agad ng emergency na tulong.'} ,
    'adhd': {'title': 'Attention / ADHD-related developmental assessment', 'anchor': ['concentration', 'forgetfulness', 'disorganization', 'hyperactivity', 'impulsivity'], 'companions': ['concentration', 'forgetfulness', 'disorganization', 'hyperactivity', 'impulsivity'], 'minimum': 2, 'source': 'https://www.nimh.nih.gov/health/topics/attention-deficit-hyperactivity-disorder-adhd',
        'en': 'A persistent combination of attention, organization, or impulse-control difficulties may warrant ADHD assessment. Sleep loss, anxiety, and other causes can look similar. A clinician reviews childhood history and functioning across settings.',
        'tl': 'Ang magkakasamang patuloy na hirap sa atensyon, pag-organisa, o pagpigil sa kilos ay maaaring kailangang suriin para sa ADHD. Maaari ring sanhi ang puyat, anxiety, o ibang kondisyon.',
        'question_en': 'Were these difficulties present in childhood, and do they occur in more than one setting, such as school, home, or work?',
        'question_tl': 'Naranasan mo na ba ito noong bata ka pa, at nangyayari ba sa higit sa isang lugar gaya ng bahay, paaralan, o trabaho?'} ,
    'autism': {'title': 'Autism-related developmental differences / ASD information', 'anchor': ['social_communication'], 'companions': ['repetitive_patterns', 'focused_interests', 'sensory_sensitivity'], 'minimum': 1, 'source': 'https://www.nimh.nih.gov/health/publications/autism-spectrum-disorder',
        'en': 'Social-communication differences together with repetitive patterns, focused interests, or sensory differences may be worth discussing in a developmental assessment. Shyness or sensory sensitivity alone cannot establish autism. Support should be tailored to the person’s needs.',
        'tl': 'Ang pagkakaiba sa pakikipag-ugnayan kasama ng paulit-ulit na kilos, interes, o sensory differences ay maaaring talakayin sa developmental assessment. Hindi sapat ang pagkamahiyain lamang upang sabihing autism.',
        'question_en': 'Have these differences been present since early development, and what support would help with daily life?',
        'question_tl': 'Mula pa ba sa maagang paglaki ang mga pagkakaibang ito, at anong suporta ang makatutulong sa araw-araw?'} ,
    'eating': {'title': 'Eating-disorder concerns / Mga suliranin sa paraan ng pagkain', 'any': ['body_image', 'food_restriction', 'binge_eating', 'purging', 'eating_disturbance'], 'source': 'https://www.nimh.nih.gov/health/publications/eating-disorders',
        'en': 'Marked restriction, binge eating, purging, or distress about weight or shape can occur with eating disorders. A clinician may consider anorexia nervosa, bulimia nervosa, binge-eating disorder, or another eating condition; text alone cannot determine the subtype. These concerns can be serious at any body size. Seek a medical assessment promptly.',
        'tl': 'Ang matinding paglilimita ng pagkain, binge eating, purging, o pag-aalala sa timbang ay maaaring may kaugnayan sa eating disorder. Hindi matutukoy sa text lamang ang eksaktong uri. Maaari itong maging seryoso anuman ang laki ng katawan; magpatingin sa propesyonal.',
        'question_en': 'Are you restricting food, losing control during eating, or purging? You do not need to share weight or calorie numbers. Seek urgent care for fainting, severe weakness, dehydration, or vomiting blood.',
        'question_tl': 'Nililimitahan mo ba ang pagkain, nawawalan ng kontrol, o nagpu-purging? Hindi kailangang magbigay ng timbang o calories. Magpa-urgent care kung nahihimatay, sobrang nanghihina, dehydrated, o sumusuka ng dugo.'} ,
    'personality': {'title': 'Long-standing emotional / relationship-pattern assessment', 'anchor': ['longstanding_patterns'], 'companions': ['emotional_regulation', 'relationship_instability', 'abandonment_fear', 'risky_behavior'], 'minimum': 2, 'source': 'https://www.nhs.uk/mental-health/conditions/personality-disorder/',
        'en': 'Long-standing difficulties with emotions, identity, impulses, and relationships deserve a careful professional assessment. Personality disorders, including borderline or antisocial patterns, cannot be assigned from a short chat or from anger, sadness, or conflict alone.',
        'tl': 'Ang matagal nang suliranin sa emosyon, pagkakakilanlan, pagpigil sa kilos, at relasyon ay nangangailangan ng maingat na pagsusuri. Hindi maaaring magtalaga ng personality disorder batay lang sa maikling chat o pag-aaway.',
        'question_en': 'Has this pattern persisted over years and across situations? Describe the impact rather than labeling yourself or another person.',
        'question_tl': 'Ilang taon na ba at sa iba’t ibang sitwasyon nangyayari ang pattern? Mas mabuting ilarawan ang epekto kaysa lagyan agad ng label ang sarili o ibang tao.'} ,
    'borderline': {'title': 'Emotion regulation / borderline-personality information', 'anchor': ['abandonment_fear'], 'companions': ['emotional_regulation', 'relationship_instability'], 'minimum': 1, 'source': 'https://www.nimh.nih.gov/health/topics/borderline-personality-disorder',
        'en': 'Intense abandonment fears alongside emotional or relationship instability can be a reason to discuss borderline-personality information with a clinician. Trauma and other conditions may overlap; a longitudinal assessment is needed.',
        'tl': 'Ang matinding takot maiwan kasabay ng problema sa emosyon o relasyon ay maaaring talakayin sa propesyonal. Maaaring may ibang sanhi; kailangan ng pagsusuri sa mas mahabang panahon.',
        'question_en': 'How long has this pattern affected your relationships and wellbeing?',
        'question_tl': 'Gaano na katagal naaapektuhan ng pattern na ito ang relasyon at kalagayan mo?'} ,
}


def topic_matches(tags):
    selected = set(tags)
    matches = []
    for key, topic in TOPICS.items():
        if 'any' in topic:
            evidence = selected & set(topic['any'])
            active = bool(evidence)
        else:
            evidence = selected & (set(topic['anchor']) | set(topic['companions']))
            active = bool(selected & set(topic['anchor'])) and len(selected & set(topic['companions'])) >= topic['minimum']
        if active:
            matches.append((key, topic, [name for name in CHAT_SYMPTOMS if name in evidence]))
    return matches
