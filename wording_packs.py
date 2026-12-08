"""Project-authored language examples, not clinical records or diagnostic labels.

Each row contains literal phrases (English, Filipino, Taglish). Matching a phrase
only proposes an editable symptom tag; medical topic rules remain separate.
"""

WORDINGS = {
    'low_mood': (
        'I feel miserable|feeling downhearted|my mood is very low|I feel emotionally empty|I cannot shake this sadness|I keep feeling tearful',
        'parang ang bigat ng loob ko|lungkot na lungkot ako|lagi akong naiiyak|parang wala akong saya|ang baba ng pakiramdam ko|malungkot ang pakiramdam ko',
        'sobrang down ng mood ko|feeling empty ako lately'),
    'loss_interest': (
        'nothing feels enjoyable anymore|my hobbies no longer interest me|I have stopped enjoying things|I do not enjoy my usual activities|I have lost my enthusiasm|things I liked feel pointless',
        'hindi ko na naeenjoy ang dati kong gusto|wala na akong interes sa mga hilig ko|hindi na ako nasisiyahan sa mga gawain|nawalan ako ng gana sa mga libangan|ayoko na sa dati kong hilig|hindi na nakakatuwa ang dati kong gusto',
        'wala na akong interest sa hobbies ko|hindi ko na enjoy ang activities ko'),
    'worry': (
        'I keep thinking something bad will happen|my worries feel uncontrollable|I cannot stop worrying|I am worried all the time|my mind keeps going to worst case scenarios|I feel nervous about everything',
        'hindi ko mapigilan ang pag aalala|lagi akong nag aalala|parang laging may masamang mangyayari|kabado ako sa lahat|sobra akong mag isip ng problema|hindi matahimik ang isip ko sa pag aalala',
        'nonstop ang overthinking ko|always worried ako kahit maliit na bagay'),
    'sleep': (
        'I lie awake for hours|I keep waking up at night|I cannot fall asleep|I wake too early and cannot get back to sleep|my sleep is broken every night|I sleep too much and still struggle',
        'gising ako halos buong gabi|hindi ako dalawin ng antok|putol putol ang tulog ko|lagi akong nagigising sa gabi|maaga akong nagigising at di na makatulog|sobra ang tulog ko pero hirap pa rin',
        'broken ang sleep ko gabi gabi|hirap akong mag fall asleep'),
    'energy': (
        'I feel drained all day|I have no energy for ordinary tasks|I feel worn out constantly|I get exhausted very easily|my energy has dropped|I feel unusually fatigued',
        'ubos ang lakas ko|lagi akong nanghihina|parang wala akong enerhiya|konting gawain pagod agad ako|nauubos agad ang lakas ko|matamlay ako buong araw',
        'super drained ako buong araw|low battery ang feeling ko palagi'),
    'concentration': (
        'my attention keeps drifting|I cannot keep my mind on a task|I lose focus while working|I struggle to pay attention|I cannot follow what I am reading|my mind wanders during conversations',
        'hindi ako makapag concentrate|hindi ko matutukan ang ginagawa ko|lumilipad ang isip ko habang nag aaral|hirap akong makinig nang tuloy tuloy|hindi ko masundan ang binabasa ko|madaling mawala ang atensyon ko',
        'hirap akong mag concentrate sa tasks|lagi akong distracted habang working'),
    'appetite': (
        'my appetite has changed a lot|I have been eating much less than usual|I have been eating more than usual|food no longer appeals to me|I have no desire to eat|my eating appetite is very different',
        'nawala ang gana ko sa pagkain|wala akong ganang kumain|hindi ako nagugutom gaya ng dati|mas kaunti ang kain ko kaysa dati|mas marami ang kain ko kaysa dati|nagbago nang malaki ang gana ko sa pagkain',
        'nag change ang appetite ko|wala akong appetite lately'),
    'worthlessness': (
        'I feel like I have no value|I feel useless all the time|I blame myself for everything|I feel excessive guilt|I feel like a failure as a person|I feel I am not worth anything',
        'pakiramdam ko wala akong silbi|sinisisi ko ang sarili ko sa lahat|parang wala akong halaga|pakiramdam ko palpak ako bilang tao|lagi akong nakokonsensya nang sobra|ang tingin ko sa sarili ko walang kwenta',
        'feeling worthless ako palagi|sobrang guilty ako kahit di ko kasalanan'),
    'panic': (
        'I get sudden waves of terror|I have intense bursts of fear|I suddenly feel I am losing control|fear overwhelms me without warning|I have episodes of overwhelming panic|a sudden surge of fear hits me',
        'bigla akong natatakot nang sobra|parang nawawalan ako ng kontrol sa takot|sinusumpong ako ng matinding kaba|bigla akong kinakabahan nang matindi|may mga bugso ng sobrang takot|hindi ko inaasahan ang biglaang takot',
        'biglang may intense fear ako|nagpa panic ako out of nowhere'),
    'social_withdrawal': (
        'I keep avoiding my friends|I have stopped talking to people|I isolate myself from others|I withdraw from family gatherings|I avoid contact with everyone lately|I keep pulling away from people',
        'iniiwasan ko na ang mga kaibigan ko|ayoko nang makihalubilo|lumalayo ako sa pamilya ko|hindi na ako nakikipag usap sa mga tao|gusto ko na lang umiwas sa lahat|ikinukulong ko ang sarili ko palayo sa iba',
        'nagwi withdraw ako sa friends ko|ayoko munang makipag socialize lately'),
    'muscle_tension': (
        'my muscles feel constantly tense|my shoulders stay tight|my neck muscles are tense|I notice tension in my muscles|my body feels physically tense|I keep clenching my muscles',
        'laging tensyonado ang mga kalamnan ko|naninigas ang balikat ko|tensyonado ang leeg ko|parang mahigpit ang mga kalamnan ko|lagi kong hinihigpitan ang katawan ko|ramdam ko ang tensyon sa katawan',
        'super tense ng muscles ko|laging tight ang shoulders ko'),
    'irritability': (
        'little things make me very irritable|I get irritated more easily lately|I feel unusually snappy|I am constantly irritable|I lose my temper easily|I get annoyed much faster than usual',
        'mabilis uminit ang ulo ko|madali akong mapikon|konting bagay naiinis agad ako|mas mainitin ang ulo ko kaysa dati|madalas akong iritado|lagi akong naiirita sa maliliit na bagay',
        'super irritable ako lately|madali akong ma annoy ngayon'),
    'restlessness': (
        'I cannot settle down|I feel keyed up all the time|I cannot relax my body|I feel constantly on edge|I have an uneasy restless feeling|I find it hard to sit calmly',
        'hindi ako mapakali kahit nakaupo|parang lagi akong aligaga|hindi ako makapagpahinga nang payapa|hindi kumakalma ang katawan ko|lagi akong balisang balisa|hirap akong manatiling kalmado',
        'restless ako kahit walang ginagawa|hindi ako maka relax lately'),
    'reduced_expression': (
        'my face shows very little emotion|I seem emotionally flat|others say my expression is flat|my voice has become expressionless|I show less emotion than before|my emotional expression has reduced',
        'parang wala nang emosyon ang mukha ko|sabi nila walang ekspresyon ang mukha ko|nabawasan ang pagpapakita ko ng damdamin|parang walang emosyon ang boses ko|hindi na halata sa mukha ang damdamin ko|mas kaunti ang ipinapakita kong emosyon',
        'flat ang expression ko lately|parang expressionless ang face ko'),
    'high_energy': (
        'my energy is unusually high|I feel much more energized than my usual self|I feel extremely revved up|I am unusually active and energetic|I feel abnormally elated|I feel a surge of unusually high energy',
        'sobrang taas ng enerhiya ko kumpara sa dati|di pangkaraniwan ang sigla ko|sobrang sigla ko kaysa karaniwan|parang sobra ang aking lakas at sigla|masyado akong masigla nang di karaniwan|parang sobrang taas ng mood ko',
        'unusually high ang energy ko|super energized ako compared sa usual ko'),
    'reduced_sleep_need': (
        'I barely sleep but do not feel tired|I need much less sleep without feeling sleepy|I sleep very little and still feel energized|I feel rested after unusually little sleep|I do not seem to need my usual sleep|I hardly sleep yet have lots of energy',
        'kaunti lang tulog ko pero masigla pa rin|halos walang tulog pero hindi ako pagod|kulang sa tulog pero hindi inaantok|konting tulog lang sapat na raw sa akin ngayon|halos hindi natutulog pero mataas pa rin ang sigla|mas kaunti ang kailangan kong tulog nang hindi napapagod',
        'konti lang sleep ko pero full energy pa rin|barely natutulog pero hindi tired'),
    'racing_thoughts': (
        'my thoughts are going too fast|ideas rush through my head|my mind races from idea to idea|my thoughts will not slow down|many thoughts race at once|my ideas keep speeding ahead',
        'sobrang bilis ng takbo ng isip ko|sunod sunod ang ideya ko|hindi bumabagal ang mga iniisip ko|nagmamadali ang mga ideya sa utak ko|sabay sabay ang mabilis na mga isipin ko|palipat lipat nang mabilis ang iniisip ko',
        'racing ang mind ko lately|ang bilis ng thoughts ko nonstop'),
    'rapid_speech': (
        'I speak much faster than usual|people cannot keep up with how fast I talk|I feel pressured to keep talking|my speech is unusually fast|I cannot slow my talking down|I talk rapidly without my usual pauses',
        'sobrang bilis kong magsalita kaysa dati|hindi nila masundan ang bilis ng salita ko|hindi ko mapabagal ang pagsasalita ko|sunod sunod ang mabilis kong pananalita|parang kailangan kong magsalita nang magsalita|di pangkaraniwan ang bilis ng pagsasalita ko',
        'super fast ang speech ko|hindi maka keep up ang iba sa pagsasalita ko'),
    'grandiosity': (
        'I feel far more powerful than usual|I feel unusually invincible|I believe I have extraordinary abilities|I feel exceptionally important compared with my usual self|my self confidence feels abnormally inflated|I think I have special powers',
        'pakiramdam ko hindi ako kayang talunin ninuman|pakiramdam ko may pambihirang kapangyarihan ako|di karaniwan ang sobrang taas ng tingin ko sa sarili|parang napakalaki ng kapangyarihan ko ngayon|pakiramdam ko mas espesyal ako kaysa lahat|labis na labis ang kumpiyansa ko kumpara sa dati',
        'feeling invincible ako unusually|parang may special powers ako'),
    'risky_behavior': (
        'I am taking unusual risks|I keep spending impulsively beyond my means|my behavior has become unusually reckless|I make risky decisions without thinking|I act on dangerous impulses|I am behaving much more recklessly than usual',
        'sumusugal ako sa mapanganib na desisyon|hindi ko pinag iisipan ang delikadong ginagawa ko|gumagastos ako nang padalos dalos|puro mapanganib na pasya ang ginagawa ko ngayon|hindi karaniwan ang pagiging padalos dalos ko|ginagawa ko agad ang mapanganib na naiisip ko',
        'sobrang reckless ng decisions ko lately|impulsive ang spending ko beyond budget'),
    'intrusive_thoughts': (
        'unwanted thoughts keep intruding|disturbing thoughts pop up against my wishes|I have upsetting thoughts I do not want|unwanted images keep entering my mind|I cannot shake intrusive mental images|repeated unwanted urges distress me',
        'may mga isipin akong ayaw ko pero bumabalik|pumapasok ang di ko gustong larawan sa isip|paulit ulit ang nakababahalang kaisipan|may pumapasok na isipin na hindi ko ginusto|hindi ko gusto ang paulit ulit na nasa isip ko|binabagabag ako ng di gustong mga kaisipan',
        'unwanted thoughts ang paulit ulit sa mind ko|may intrusive images ako na ayaw ko'),
    'compulsions': (
        'I repeatedly check the locks|I wash my hands repeatedly to ease distress|I feel forced to repeat a ritual|I must repeat actions until they feel right|I repeat mental rituals to reduce distress|I keep checking things over and over',
        'paulit ulit kong chine check ang kandado|paulit ulit kong tinitingnan ang pinto|kailangan kong ulitin ang ritwal para kumalma|inuulit ko ang kilos hanggang maging tama ang pakiramdam|naghuhugas ako nang paulit ulit para mawala ang kaba|napipilitan akong ulitin ang isang gawain',
        'paulit ulit akong nagche check ng locks|may rituals akong inuulit para less anxious'),
    'trauma': (
        'I went through a traumatic experience|this started after a frightening event|I survived a traumatic accident|I witnessed a traumatic event|the effects began after abuse|I am affected by a past traumatic experience',
        'may pinagdaanan akong traumatikong karanasan|nagsimula ito matapos ang nakakatakot na pangyayari|nakaranas ako ng matinding trauma|may nasaksihan akong traumatikong pangyayari|naapektuhan ako ng nakaraang pang aabuso|may epekto pa rin ang dating traumatikong karanasan',
        'after ng traumatic event nagsimula ito|affected pa rin ako ng past trauma'),
    'flashbacks': (
        'it feels like the event is happening again|memories of the event intrude suddenly|I relive the traumatic experience|I have vivid flashbacks of the event|past traumatic memories feel present|I suddenly feel back in the traumatic event',
        'parang nauulit ang masamang pangyayari|biglang bumabalik ang matinding alaala|pakiramdam ko nasa dating pangyayari ulit ako|matingkad na bumabalik ang alaala ng trauma|parang nangyayari ngayon ang dating trauma|binabalikan ako ng matitinding alaala',
        'parang nire relive ko yung event|may vivid flashbacks ako lately'),
    'nightmares': (
        'I have repeated frightening dreams|bad dreams keep waking me up|I have recurring distressing dreams|I am troubled by repeated nightmares|terrifying dreams return often|my nightmares keep repeating',
        'paulit ulit akong binabangungot|masasamang panaginip ang gumigising sa akin|lagi akong may nakakatakot na panaginip|bumabalik ang nakakabahalang panaginip|pare parehong bangungot ang nararanasan ko|binabagabag ako ng masasamang panaginip',
        'recurring ang bad dreams ko|nightmares nang nightmares gabi gabi'),
    'avoidance': (
        'I avoid reminders of the traumatic event|I stay away from places that remind me of it|I avoid talking about the traumatic experience|I avoid things that bring back the event|I keep avoiding trauma related reminders|I steer away from reminders of what happened',
        'iniiwasan ko ang mga nagpapaalala ng trauma|ayoko sa mga lugar na nagpapaalala ng pangyayari|umiiwas ako sa usapan tungkol sa trauma|iniiwasan ko ang may kaugnayan sa masamang pangyayari|lumalayo ako sa mga nagpapaalala ng nangyari|ayokong harapin ang mga alaala ng trauma',
        'ina avoid ko ang trauma reminders|umiiwas ako sa places na trigger ng alaala'),
    'hypervigilance': (
        'I am always scanning for danger|I feel constantly on high alert|small sounds startle me easily|I cannot stop being on guard|I am excessively watchful for threats|I feel constantly alert to possible danger',
        'lagi akong nakabantay sa panganib|konting tunog nagugulat agad ako|parang lagi akong naka alarma|hindi ako makaalis sa pagiging alerto|lagi akong nagbabantay sa posibleng banta|madali akong magulat kahit ligtas ang paligid',
        'always on high alert ako|konting sound startled agad ako'),
    'hallucinations': (
        'I hear voices that others do not hear|I see things other people cannot see|I hear sounds nobody else can hear|I hear a voice when nobody is there|I see figures that others do not see|I experience perceptions others do not share',
        'may naririnig akong boses na hindi naririnig ng iba|may nakikita ako na hindi nakikita ng iba|parang may nagsasalita kahit walang tao|may mga tunog akong naririnig na wala sa iba|may nakikita akong mga anino na wala raw sa iba|may naririnig akong boses kahit mag isa ako',
        'may voices akong naririnig na others cannot hear|may nakikita akong figures na hindi makita ng iba'),
    'unusual_beliefs': (
        'I feel people can read my thoughts|I believe television messages are specifically for me|I am distressed by beliefs others do not share|I believe strangers are sending me secret messages|I feel someone controls my thoughts|I believe others can put thoughts in my mind',
        'pakiramdam ko nababasa ng iba ang isip ko|naniniwala akong may mensahe sa telebisyon para sa akin|nababahala ako sa paniniwalang hindi sang ayon ang iba|pakiramdam ko may kumokontrol sa isip ko|parang may naglalagay ng isipin sa utak ko|pakiramdam ko nagpapadala ng lihim na mensahe ang mga estranghero',
        'feeling ko others can read my mind|parang may secret messages para sa akin sa TV'),
    'disorganized_thinking': (
        'my thoughts feel disorganized|my speech feels difficult to follow|I cannot organize my thoughts coherently|others say my words do not connect|my thinking has become unusually confused|my sentences feel disconnected',
        'hindi magkakaugnay ang mga sinasabi ko|hirap kong ayusin ang mga iniisip ko|magulo ang pagkakasunod ng isip ko|sabi nila hindi masundan ang pananalita ko|parang hindi nagtutugma ang mga pangungusap ko|di karaniwan ang pagkalito ng pag iisip ko',
        'disorganized ang thoughts ko|hindi coherent ang mga sentences ko'),
    'forgetfulness': (
        'I keep forgetting appointments|I often forget everyday obligations|I lose track of things I need to remember|I frequently forget instructions|I forget tasks again and again|I am unusually forgetful in daily life',
        'lagi kong nakakalimutan ang mga dapat gawin|madalas kong malimutan ang usapan|paulit ulit kong nakakalimutan ang bilin|lagi kong nalilimutan ang iskedyul|madali kong makalimutan ang gawain|makakalimutin ako sa pang araw araw',
        'lagi kong nakakalimutan ang appointments ko|super forgetful ako sa daily tasks'),
    'disorganization': (
        'I struggle to organize everyday tasks|my tasks are hard to keep organized|I have trouble planning my work|I cannot keep track of task steps|my daily responsibilities feel disorganized|I struggle with organizing my schedule',
        'hirap akong mag ayos ng mga gawain|hindi ko maorganisa ang iskedyul ko|nalilito ako sa pagkakasunod ng trabaho|hindi ko maplano nang maayos ang gagawin|magulo ang pag aasikaso ko sa responsibilidad|hirap kong isaayos ang mga hakbang ng gawain',
        'disorganized ang daily tasks ko|hirap akong mag organize ng schedule'),
    'hyperactivity': (
        'I keep fidgeting in my seat|I move around when I need to stay seated|I am constantly moving my hands or feet|I cannot stay still when expected|I talk excessively compared with the situation|I keep squirming when sitting',
        'hindi mapirmi ang mga kamay at paa ko|galaw ako nang galaw kahit dapat nakaupo|lagi akong likot nang likot sa upuan|hindi ko mapatigil ang paglikot ko|sobra akong nagsasalita kahit hindi angkop|hindi ako mapirmi sa pagkakaupo',
        'fidget nang fidget ako sa seat ko|hindi ako maka stay still'),
    'impulsivity': (
        'I interrupt before people finish speaking|I struggle to wait my turn|I blurt things out without waiting|I act before thinking through a decision|I often cut into conversations|waiting for my turn is very difficult',
        'sumasabat ako bago matapos magsalita ang iba|hirap akong hintayin ang turno ko|nasasabi ko agad ang isip ko nang di naghihintay|nauuna ang kilos ko bago pag isipan|lagi akong sumisingit sa usapan|nahihirapan akong maghintay ng pagkakataon ko',
        'lagi akong nagi interrupt sa conversations|hirap akong mag wait ng turn ko'),
    'social_communication': (
        'I struggle to understand social cues|I find back and forth conversation difficult|I have longstanding communication differences|I struggle to interpret gestures and expressions|social interaction has always felt difficult|I have difficulty with reciprocal conversation',
        'hirap kong unawain ang pahiwatig ng ibang tao|hirap ako sa palitang pag uusap|mula bata may pagkakaiba ako sa pakikipag ugnayan|hindi ko madaling maintindihan ang kilos at ekspresyon ng iba|matagal na akong nahihirapan sa pakikisalamuha|hirap kong sundan ang pahiwatig sa usapan',
        'hirap akong mag read ng social cues|challenging sa akin ang back and forth conversation'),
    'repetitive_patterns': (
        'I repeat the same movements frequently|changes in routines cause me great distress|I need my routines to stay exactly the same|I have repetitive body movements|I strongly rely on unchanging routines|I repeatedly rock or flap my hands',
        'paulit ulit ang parehong galaw ko|sobrang nababagabag ako kapag nagbabago ang routine|kailangan pareho lagi ang aking nakasanayan|may inuulit akong kilos ng katawan|hirap na hirap ako sa pagbabago ng nakasanayan|paulit ulit akong umuugoy o kumakampay ng kamay',
        'sobrang distressed ako sa changes in routine|repetitive ang body movements ko'),
    'focused_interests': (
        'I have very intense narrow interests|my interests are unusually focused|I become intensely absorbed in a specific topic|I spend much of my time on one focused interest|my interests are restricted and very strong|I have unusually intense specialist interests',
        'napakatindi ng pagtutok ko sa isang interes|halos iisang paksa lang ang matinding hilig ko|sobrang nakatuon ako sa tiyak na paksa|napakalakas ng hilig ko sa limitadong bagay|matindi ang pagkaabala ko sa iisang interes|halos lahat ng oras ko ay sa tiyak na hilig',
        'super intense ang focused interest ko|sobrang absorbed ako sa isang special interest'),
    'sensory_sensitivity': (
        'ordinary sounds feel painfully overwhelming|bright lights overwhelm my senses|textures feel unbearable to me|I am unusually sensitive to certain sounds|I experience sensory overload in busy places|certain sensations overwhelm me intensely',
        'sobrang bigat sa pakiramdam ang malakas na ingay|hindi ko makayanan ang matitingkad na ilaw|hirap ako sa ilang tekstura sa balat|sobra akong sensitibo sa ilang tunog|naooverwhelm ako sa sabay sabay na tunog at ilaw|hindi ko matiis ang ilang haplos at pakiramdam',
        'sensory overload ako sa crowded places|super sensitive ako sa textures'),
    'body_image': (
        'I am intensely afraid of weight gain|worries about my body shape dominate my day|I obsess over my weight and appearance|I feel distressed about my body size|my fear of gaining weight feels overwhelming|thoughts about body shape interfere with my life',
        'labis ang takot kong madagdagan ang timbang|umiikot ang isip ko sa hugis ng katawan ko|sobrang iniisip ko ang timbang ko buong araw|matindi ang pag aalala ko sa laki ng katawan ko|hindi mawala ang takot kong tumaba|naaapektuhan ang buhay ko ng pag aalala sa hugis ng katawan',
        'obsessed ako sa body shape ko|overwhelming ang fear ko sa weight gain'),
    'food_restriction': (
        'I severely limit the amount I eat|I restrict my food intake a lot|I skip meals because I fear gaining weight|I avoid eating to control my weight|I have been restricting food severely|I barely allow myself to eat',
        'sobrang kaunti ng pinapayagan kong kainin|labis kong nililimitahan ang kinakain ko|nilalaktawan ko ang pagkain dahil takot tumaba|umiiwas akong kumain para kontrolin ang timbang|matindi ang paglilimita ko sa pagkain|halos ayaw kong payagang kumain ang sarili ko',
        'severe ang pag restrict ko ng food|nag skip ako ng meals dahil fear of weight gain'),
    'binge_eating': (
        'I lose control over how much I eat|I have episodes of eating with loss of control|I eat large amounts and feel unable to stop|I feel out of control during eating episodes|I cannot control my eating during binges|I have repeated episodes of uncontrolled eating',
        'nawawalan ako ng kontrol habang kumakain|may pagkakataong hindi ko mapatigil ang pagkain ko|marami akong kinakain na hindi ko makontrol|pakiramdam ko wala akong kontrol sa dami ng kinakain|paulit ulit ang di mapigilang sobrang pagkain|may mga episode akong kain nang kain na hindi matigil',
        'out of control ako during eating episodes|hindi ko ma stop ang binge eating ko'),
    'purging': (
        'I make myself throw up after eating|I purge to control my weight|I induce vomiting after meals|I misuse laxatives to compensate for eating|I try to get rid of food by vomiting|I force myself to vomit to avoid weight gain',
        'pinipilit kong isuka ang kinain ko|sinusuka ko ang pagkain para hindi tumaba|sinasadya kong magsuka matapos kumain|inaabuso ko ang pampadumi para bumawi sa kinain|pinipilit kong alisin ang kinain sa pamamagitan ng pagsusuka|nagpu purging ako para kontrolin ang timbang',
        'pinipilit kong mag vomit after meals|nagpu purge ako for weight control'),
    'eating_disturbance': (
        'my eating patterns are causing serious distress|I have a distressing relationship with food|my eating behavior feels severely disturbed|food related behaviors are interfering with my life|I feel very troubled by my eating patterns|my relationship with eating has become harmful',
        'matinding problema ang paraan ng pagkain ko|nakababahala ang relasyon ko sa pagkain|naaapektuhan ang buhay ko ng paraan ng pagkain ko|nakapipinsala na ang nakasanayan ko sa pagkain|matindi ang pagdurusa ko dahil sa paraan ng pagkain|magulo at nakababahala ang ugali ko sa pagkain',
        'distressing ang relationship ko with food|nakakasagabal sa life ko ang eating patterns ko'),
    'emotional_regulation': (
        'I struggle to manage intense emotions|my emotions feel hard to regulate|I cannot calm down after strong feelings|I have difficulty controlling emotional reactions|my feelings become overwhelming very quickly|I struggle with emotional ups and downs',
        'hirap akong pamahalaan ang matitinding damdamin|hindi ko makontrol ang bugso ng emosyon ko|hirap akong kumalma pagkatapos ng matinding damdamin|mabilis akong madaig ng emosyon|nahihirapan akong ayusin ang pabago bagong damdamin|hirap kong pangasiwaan ang reaksyon ng damdamin ko',
        'hirap akong mag regulate ng emotions|overwhelming ang emotional reactions ko'),
    'relationship_instability': (
        'my close relationships are repeatedly unstable|my relationships swing between closeness and conflict|I have recurring intense relationship conflicts|my relationships repeatedly become very turbulent|I struggle with unstable attachments|my relationships are persistently chaotic',
        'paulit ulit na magulo ang malalapit kong relasyon|pabago bago ang lapit at away sa relasyon ko|madalas matindi ang gulo sa mga relasyon ko|hindi matatag ang mga malalapit kong relasyon|paulit ulit na nagkakagulo ang samahan ko|palaging matindi ang alitan sa malalapit kong relasyon',
        'unstable ang close relationships ko|paulit ulit ang intense conflicts sa relationships ko'),
    'abandonment_fear': (
        'I am terrified people will leave me|the thought of being abandoned overwhelms me|I feel intense fear when someone might leave|I panic about being abandoned|I am deeply afraid of being left behind|fear of people leaving dominates my relationships',
        'matindi ang takot kong iwan ako ng iba|hindi ko kayanin ang isip na iiwan ako|sobrang natatakot akong mapag iwanan|nangingibabaw sa relasyon ang takot kong iwan|takot na takot akong iwanan|matinding kaba ang dulot ng posibilidad na iwan ako',
        'terrified ako na iiwan ako|overwhelming ang abandonment fear ko'),
    'longstanding_patterns': (
        'this pattern has continued for many years|these rigid patterns have persisted since my teens|I have had this pattern since childhood|these difficulties follow a longstanding pattern|this has been a rigid pattern across my life|the same enduring pattern affects different situations',
        'ilang taon nang ganito ang pattern ko|mula kabataan paulit ulit na ang ganitong pattern|matagal nang mahirap baguhin ang ganitong ugali|matagal na itong pattern sa iba ibang sitwasyon|mula bata ganito na ang paulit ulit na pattern|matagal nang nananatili ang ganitong nakasanayan',
        'longstanding na itong pattern sa life ko|since childhood paulit ulit na ang pattern na ito'),
}


def wording_rows():
    """Return auditable unique language/sign/phrase rows without multiplying templates."""
    for key, packs in WORDINGS.items():
        for language, packed in zip(['English', 'Filipino', 'Taglish'], packs):
            for phrase in dict.fromkeys(packed.split('|')):
                yield {'symptom_key': key, 'language': language, 'phrase': phrase,
                       'origin': 'Project-authored wording example; no patient records',
                       'clinical_validation': False}
