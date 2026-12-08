"""Static curriculum content for NOVA English Academy.

This module is deliberately framework-independent: it contains only Python
data structures and helper functions, so it can be imported by Django views,
management commands, tests, or standalone scripts.
"""

from datetime import date


# ---------------------------------------------------------------------------
# Levels, courses and units
# ---------------------------------------------------------------------------

LEVELS = [
    {
        "code": "A1",
        "name": "Beginner",
        "name_uz": "Boshlang'ich",
        "description": "Understand and use everyday expressions and simple sentences.",
        "description_uz": "Kundalik iboralar va oddiy gaplarni tushunib, ishlata olish.",
        "order": 1,
    },
    {
        "code": "A2",
        "name": "Elementary",
        "name_uz": "Elementar",
        "description": "Communicate in simple, routine situations and describe familiar topics.",
        "description_uz": "Oddiy va takroriy vaziyatlarda muloqot qilish, tanish mavzularni tasvirlash.",
        "order": 2,
    },
    {
        "code": "B1",
        "name": "Intermediate",
        "name_uz": "O'rta",
        "description": "Handle common travel, work and study situations with connected speech.",
        "description_uz": "Sayohat, ish va o'qish vaziyatlarida bog'lang'an nutq bilan muloqot qilish.",
        "order": 3,
    },
    {
        "code": "B2",
        "name": "Upper Intermediate",
        "name_uz": "O'rta yuqori",
        "description": "Express opinions, explain viewpoints and understand main ideas of complex texts.",
        "description_uz": "Fikr bildirish, nuqtai nazarni tushuntirish va murakkab matnlarning asosiy ma'nosini tushunish.",
        "order": 4,
    },
    {
        "code": "C1",
        "name": "Advanced",
        "name_uz": "Yuqori",
        "description": "Use language flexibly, precisely and effectively for professional purposes.",
        "description_uz": "Tilni kasbiy maqsadlarda moslashuvchan, aniq va samarali ishlatish.",
        "order": 5,
    },
]


COURSES = [
    {"id": "a1-foundations", "level": "A1", "title": "English Foundations", "title_uz": "Ingliz tili asoslari", "description": "Greetings, people and the grammar needed for first conversations.", "description_uz": "Salomlashish, odamlar va dastlabki muloqot uchun zarur grammatika.", "order": 1, "icon": "seedling"},
    {"id": "a1-daily-life", "level": "A1", "title": "Daily Life", "title_uz": "Kundalik hayot", "description": "Routines, time, family and simple descriptions of everyday life.", "description_uz": "Kundalik tartib, vaqt, oila va oddiy tavsiflar.", "order": 2, "icon": "sun"},
    {"id": "a1-basic-grammar", "level": "A1", "title": "Basic Grammar", "title_uz": "Asosiy grammatika", "description": "Present tenses, question forms and clear basic sentence patterns.", "description_uz": "Hozirgi zamon, savol shakllari va oddiy gap tuzilmalari.", "order": 3, "icon": "puzzle"},
    {"id": "a2-travel", "level": "A2", "title": "Travel and Transport", "title_uz": "Sayohat va transport", "description": "Directions, Transport, hotels and useful travel language.", "description_uz": "Yo'l ko'rsatish, transport, mehmonxona va sayohat iboralari.", "order": 4, "icon": "train"},
    {"id": "a2-food", "level": "A2", "title": "Food and Shopping", "title_uz": "Oziq-ovqat va xarid", "description": "Buying food, describing recipes and comparing prices.", "description_uz": "Oziq-ovqat xarid qilish, retseptlar va narxlarni solishtirish.", "order": 5, "icon": "basket"},
    {"id": "a2-past", "level": "A2", "title": "Talking About the Past", "title_uz": "O'tmish haqida gapirish", "description": "Past events, interruptions and short personal stories.", "description_uz": "O'tgan voqealar, uzilishlar va qisqa shaxsiy hikoyalar.", "order": 6, "icon": "clock"},
    {"id": "b1-experience", "level": "B1", "title": "Life Experience", "title_uz": "Hayot tajribasi", "description": "Talking about experiences, changes and ongoing activities.", "description_uz": "Tajribalar, o'zgarishlar va davom etayotgan harakatlar haqida gapirish.", "order": 7, "icon": "compass"},
    {"id": "b1-work", "level": "B1", "title": "Work and Study", "title_uz": "Ish va o'qish", "description": "Workplace vocabulary, job ads and practical email writing.", "description_uz": "Ish joyi lugati, ish e'lonlari va amaliy xat yozish.", "order": 8, "icon": "briefcase"},
    {"id": "b1-future", "level": "B1", "title": "Future Plans", "title_uz": "Kelajak rejalari", "description": "Future arrangements, intentions, predictions and conditionals.", "description_uz": "Kelajak rejalari, niyatlar, bashoratlar va shartli gaplar.", "order": 9, "icon": "rocket"},
    {"id": "b2-opinions", "level": "B2", "title": "Opinions and Arguments", "title_uz": "Fikr va dalillar", "description": "Expressing views, supporting arguments and writing opinion texts.", "description_uz": "Fikr bildirish, dalil keltirish va fikr matnlari yozish.", "order": 10, "icon": "chat"},
    {"id": "b2-culture", "level": "B2", "title": "Culture and Media", "title_uz": "Madaniyat va ommaviy axborot", "description": "Reviews, news language and detailed descriptions of people and things.", "description_uz": "Sharhlar, yangiliklar tili va odamlar hamda narsalarning batafsil tavsifi.", "order": 11, "icon": "book"},
    {"id": "b2-advanced-grammar", "level": "B2", "title": "Advanced Grammar", "title_uz": "Ilg'or grammatika", "description": "Complex past tenses, passive voice and reported speech.", "description_uz": "Murakkab o'tgan zamonlar, passiv sifat va bilvosita nutq.", "order": 12, "icon": "cog"},
    {"id": "c1-fluency", "level": "C1", "title": "Advanced Fluency", "title_uz": "Yuqori ravonlik", "description": "Precise vocabulary, register control and critical reading.", "description_uz": "Aniq lug'at, uslub nazorati va tanqidiy o'qish.", "order": 13, "icon": "wave"},
    {"id": "c1-professional", "level": "C1", "title": "Professional English", "title_uz": "Kasbiy ingliz tili", "description": "Negotiation, presentations and professional listening practice.", "description_uz": "Muzokaralar, taqdimotlar va kasbiy tinglash amaliyoti.", "order": 14, "icon": "building"},
    {"id": "c1-mastery", "level": "C1", "title": "Language Mastery", "title_uz": "Til mahorati", "description": "Sentence precision, editing, idioms and translation nuance.", "description_uz": "Gap aniqligi, tahrir, iboralar va tarjima nozikliklari.", "order": 15, "icon": "star"},
]


_UNIT_TITLES = {
    "a1-foundations": [("First Words and Greetings", "Dastlabki so'zlar va salomlashish"), ("People and Numbers", "Odamlar va raqamlar")],
    "a1-daily-life": [("Routines and Time", "Kundalik tartib va vaqt"), ("Family and Home", "Oila va uy")],
    "a1-basic-grammar": [("Present Simple", "Hozirgi oddiy zamon"), ("Questions and Negatives", "Savol va inkor shakllari")],
    "a2-travel": [("Getting Around", "Shahar bo'ylab harakatlanish"), ("At the Hotel", "Mehmonxonada")],
    "a2-food": [("At the Market", "Bozorda"), ("In the Kitchen", "Oshxonada")],
    "a2-past": [("Last Weekend", "O'tgan dam olish kunlari"), ("Life Stories", "Hayot hikoyalari")],
    "b1-experience": [("Ever and Never", "Hech qachon va hech qachon emas"), ("Since and For", "Beridan va davomida")],
    "b1-work": [("Job Skills", "Ish ko'nikmalari"), ("Email and Meetings", "Elektron xat va yig'ilishlar")],
    "b1-future": [("Plans and Intentions", "Reja va niyatlar"), ("Predictions", "Bashoratlar")],
    "b2-opinions": [("Expressing Opinions", "Fikr bildirish"), ("Debating Ideas", "G'oyalarni muhokama qilish")],
    "b2-culture": [("Film and Books", "Filmlar va kitoblar"), ("News and Society", "Yangiliklar va jamiyat")],
    "b2-advanced-grammar": [("Complex Sentences", "Murakkab gaplar"), ("Reported Speech", "Bilvosita nutq")],
    "c1-fluency": [("Nuanced Meaning", "Nozik ma'nolar"), ("Register and Tone", "Uslub va ohang")],
    "c1-professional": [("Negotiation", "Muzokara"), ("Presentations", "Taqdimotlar")],
    "c1-mastery": [("Precision and Style", "Aniqlik va uslub"), ("Idioms and Phrasal Verbs", "Iboralar va fe'l old qo'shimchalari")],
}


def _build_units():
    result = []
    for course in COURSES:
        for index, (title, title_uz) in enumerate(_UNIT_TITLES[course["id"]], start=1):
            result.append({
                "id": "%s-u%d" % (course["id"], index),
                "course_id": course["id"],
                "title": title,
                "title_uz": title_uz,
                "order": index,
            })
    return result


UNITS = _build_units()


# ---------------------------------------------------------------------------
# Lesson builders
# ---------------------------------------------------------------------------

def _make_lesson(lesson_id, unit_id, course_id, level, title, title_uz, skill,
                 order, xp, intro, explanation_uz, rules, formulas, structures,
                 examples, mistakes, exercises):
    return {
        "id": lesson_id,
        "unit_id": unit_id,
        "course_id": course_id,
        "level": level,
        "title": title,
        "title_uz": title_uz,
        "skill": skill,
        "order": order,
        "xp": xp,
        "intro": intro,
        "explanation_uz": explanation_uz,
        "rules_en": rules,
        "formulas": formulas,
        "structures": structures,
        "examples": examples,
        "common_mistakes": mistakes,
        "exercises": ["ex-%s-%d" % (lesson_id, index + 1) for index in range(len(exercises))],
        "homework": [
            "Write five original sentences about %s. Har bir gapni o'zingiz yozing va yuqoridagi formulalardan foydalaning." % title,
            "Translate the examples into Uzbek, then correct one common mistake and explain the rule in Uzbek.",
            "Complete all lesson exercises and record two new words or phrases from this topic in your vocabulary notebook.",
        ],
    }


def grammar_lesson(lesson_id, unit_id, course_id, level, title, title_uz, order,
                   xp, intro, explanation_uz, rules, formulas, structures,
                   examples, mistakes, exercises):
    """Build a grammar lesson from real rules, examples, mistakes and exercises."""
    return _make_lesson(lesson_id, unit_id, course_id, level, title, title_uz,
                        "grammar", order, xp, intro, explanation_uz, rules,
                        formulas, structures, examples, mistakes, exercises)


def skill_lesson(lesson_id, unit_id, course_id, level, title, title_uz, skill,
                 order, xp, intro, explanation_uz, rules, formulas, structures,
                 examples, mistakes, exercises):
    """Build a non-grammar lesson with useful sentence frames."""
    return _make_lesson(lesson_id, unit_id, course_id, level, title, title_uz,
                        skill, order, xp, intro, explanation_uz, rules,
                        formulas, structures, examples, mistakes, exercises)


def _ex(course, unit, num):
    return "ex-%s-u%d-l%d" % (course, unit, num)


# ---------------------------------------------------------------------------
# Grammar lessons (19 topics)
# ---------------------------------------------------------------------------

GRAMMAR_LESSONS = [
    grammar_lesson(
        "a1-basic-grammar-u1-l1", "a1-basic-grammar-u1", "a1-basic-grammar", "A1",
        "Present Simple", "Hozirgi oddiy zamon", 1, 20,
        "Use the present simple for routines, facts and repeated actions.",
        "Present Simple odatlar, faktlar va takrorlanadigan harakatlar uchun ishlatiladi. Uchinchi shaxs birlikda fe'lga -s yoki -es qo'shiladi, inkor va savolda do/does yordam beradi.",
        ["Use the base verb with I, you, we and they.", "Add -s or -es with he, she and it.", "Use do not/does not for negatives and Do/Does for questions."],
        ["I/You/We/They + base verb", "He/She/It + verb + -s/-es", "Do/Does + subject + base verb?"],
        {"positive": "I work at a school every day.", "negative": "She does not work on Sundays.", "question": "Do you work near here?"},
        [{"en": "He lives in Tashkent.", "uz": "U Toshkentda yashaydi."}, {"en": "They do not like coffee.", "uz": "Ular kofe yoqtirmaydi."}, {"en": "Does your sister study English?", "uz": "Singlingiz ingliz tilini o'qiydimi?"}],
        [{"wrong": "He work in a bank.", "right": "He works in a bank.", "why_uz": "Uchinchi shaxs birlikda fe'lga -s qo'shiladi."}, {"wrong": "She don't like tea.", "right": "She does not like tea.", "why_uz": "She bilan does not ishlatiladi."}, {"wrong": "Does he likes music?", "right": "Does he like music?", "why_uz": "Doesdan keyin fe'l asosiy shaklda bo'ladi."}],
        [_ex("a1-basic-grammar", 1, 1), _ex("a1-basic-grammar", 1, 2)],
    ),
    grammar_lesson(
        "a1-basic-grammar-u1-l2", "a1-basic-grammar-u1", "a1-basic-grammar", "A1",
        "Present Continuous", "Hozirgi davomli zamon", 2, 20,
        "Use the present continuous for actions happening now or around now.",
        "Present Continuous hozir yoki shu davrda sodir bo'layotgan harakatlar uchun ishlatiladi. U am/is/are va fe'lning -ing shaklidan tashkil topadi.",
        ["Use am/is/are + verb-ing.", "Use it for temporary situations and changing situations.", "Put not after the auxiliary: She is not sleeping."],
        ["Subject + am/is/are + verb-ing", "Subject + am/is/are + not + verb-ing", "Am/Is/Are + subject + verb-ing?"],
        {"positive": "They are watching a film now.", "negative": "I am not working today.", "question": "Is it raining outside?"},
        [{"en": "She is reading a book at the moment.", "uz": "U hozir kitob o'qiyapti."}, {"en": "We are staying with friends this week.", "uz": "Bu hafta biz do'stlarimiznikida qolayapmiz."}, {"en": "Are you listening to me?", "uz": "Sen meni tinglayapsanmi?"}],
        [{"wrong": "He is play football.", "right": "He is playing football.", "why_uz": "Auxiliarydan keyin fe'l -ing shaklida bo'ladi."}, {"wrong": "They are not play now.", "right": "They are not playing now.", "why_uz": "Inkor shaklda ham fe'l -ing bilan keladi."}, {"wrong": "Is she sleeps?", "right": "Is she sleeping?", "why_uz": "Savol shaklida ham -ing shakli saqlanadi."}],
        [_ex("a1-basic-grammar", 1, 1).replace("l1", "l2"), _ex("a1-basic-grammar", 1, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "a2-past-u1-l1", "a2-past-u1", "a2-past", "A2",
        "Past Simple", "O'tgan oddiy zamon", 1, 25,
        "Use the past simple for finished actions at a specific time in the past.",
        "Past Simple o'tganda aniq vaqt ichida tugagan harakatlar uchun ishlatiladi. Muntazam fe'llarga -ed, nomuntazam fe'llar o'ziga xos shakl oladi.",
        ["Regular verbs add -ed; irregular verbs use their second form.", "Use did not + base verb for negatives.", "Use Did + subject + base verb for questions."],
        ["Subject + verb-ed / irregular", "Subject + did not + base verb", "Did + subject + base verb?"],
        {"positive": "We visited the museum yesterday.", "negative": "He did not call me last night.", "question": "Did you see the film?"},
        [{"en": "I went to the park on Saturday.", "uz": "Shanba kuni bog'ga bordim."}, {"en": "She watched a documentary last night.", "uz": "U kecha hujjatli film tomosha qildi."}, {"en": "Did they arrive before noon?", "uz": "Ular tushdan oldin yetib keldimi?"}],
        [{"wrong": "I go to the cinema yesterday.", "right": "I went to the cinema yesterday.", "why_uz": "Aniq o'tgan vaqt bilan o'tgan zamon kerak."}, {"wrong": "He didn't went home.", "right": "He did not go home.", "why_uz": "Did not dan keyin fe'l asosiy shaklda bo'ladi."}, {"wrong": "Did you watched TV?", "right": "Did you watch TV?", "why_uz": "Did savolida fe'l -ed olmaydi."}],
        [_ex("a2-past", 1, 1), _ex("a2-past", 1, 2)],
    ),
    grammar_lesson(
        "a2-past-u1-l2", "a2-past-u1", "a2-past", "A2",
        "Past Continuous", "O'tgan davomli zamon", 2, 25,
        "Use the past continuous for an action in progress around a past time.",
        "Past Continuous o'tgan bir paytda davom etayotgan harakatni bildiradi. Ko'pincha u Past Simple bilan birga kelib, uzilgan harakatni ko'rsatadi.",
        ["Use was/were + verb-ing.", "Use it for background actions and interruptions.", "Combine with Past Simple: was reading when the phone rang."],
        ["Subject + was/were + verb-ing", "Subject + was/were + not + verb-ing", "Was/Were + subject + verb-ing?"],
        {"positive": "I was cooking when the lights went out.", "negative": "They were not waiting for us.", "question": "Were you working at six?"},
        [{"en": "She was walking home when it started to rain.", "uz": "U uyga qaytayotganda yomg'ir yog'a boshladi."}, {"en": "The children were playing in the garden.", "uz": "Bolalar bog'da o'ynayotgan edi."}, {"en": "Was he driving too fast?", "uz": "U juda tez mashina haydayotgan edimi?"}],
        [{"wrong": "I was cook when he called.", "right": "I was cooking when he called.", "why_uz": "was dan keyin -ing shakli kerak."}, {"wrong": "They was sleeping.", "right": "They were sleeping.", "why_uz": "They bilan were ishlatiladi."}, {"wrong": "While I watched TV, he arrived.", "right": "While I was watching TV, he arrived.", "why_uz": "Davom etayotgan fon harakati uchun Past Continuous kerak."}],
        [_ex("a2-past", 1, 1).replace("l1", "l2"), _ex("a2-past", 1, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "b1-experience-u1-l1", "b1-experience-u1", "b1-experience", "B1",
        "Present Perfect", "Hozirgi tugallangan zamon", 1, 30,
        "Use the present perfect to connect past experience with the present.",
        "Present Perfect o'tgan tajribani hozirgi bilan bog'laydi. U have/has va o'tgan participle shaklidan tashkil topadi; aniq o'tgan vaqt bilan ishlatilmaydi.",
        ["Use have/has + past participle.", "Use ever, never, already, yet and just for experience and results.", "Do not use it with finished time expressions such as yesterday."],
        ["Subject + have/has + past participle", "Subject + have/has + not + past participle", "Have/Has + subject + past participle?"],
        {"positive": "I have visited three countries.", "negative": "She has never tried sushi.", "question": "Have you finished the report yet?"},
        [{"en": "We have already booked the tickets.", "uz": "Biz chiptalarni allaqachon bron qildik."}, {"en": "He has worked here since 2020.", "uz": "U bu yerda 2020-yildan beri ishlaydi."}, {"en": "Have you ever ridden a horse?", "uz": "Siz hech qachon ot minib ko'rganmisiz?"}],
        [{"wrong": "I have seen him yesterday.", "right": "I saw him yesterday.", "why_uz": "Yesterday kabi aniq vaqt bilan Past Simple ishlatiladi."}, {"wrong": "She have gone home.", "right": "She has gone home.", "why_uz": "She bilan has keladi."}, {"wrong": "Have you ever went there?", "right": "Have you ever been there?", "why_uz": "Have dan keyin past participle kerak."}],
        [_ex("b1-experience", 1, 1), _ex("b1-experience", 1, 2)],
    ),
    grammar_lesson(
        "b1-experience-u1-l2", "b1-experience-u1", "b1-experience", "B1",
        "Present Perfect Continuous", "Hozirgi tugallangan davomli zamon", 2, 30,
        "Use the present perfect continuous to emphasise duration up to now.",
        "Present Perfect Continuous have/has been va -ing shaklidan tashkil topib, bir harakatning o'tmishdan hozirgacha davom etganligini ta'kidlaydi.",
        ["Use have/has been + verb-ing.", "Use for + period and since + starting point.", "Use it for temporary repeated actions and visible results."],
        ["Subject + have/has been + verb-ing", "Subject + have/has not been + verb-ing", "Have/Has + subject + been + verb-ing?"],
        {"positive": "She has been studying all morning.", "negative": "They have not been waiting long.", "question": "How long have you been learning English?"},
        [{"en": "I have been working here for six months.", "uz": "Men bu yerda olti oydan beri ishlayapman."}, {"en": "It has been raining since early morning.", "uz": "Ertalabdan beri yomg'ir yog'ib kelmoqda."}, {"en": "Have you been sleeping well lately?", "uz": "So'nggi paytlarda yaxshi uxlayapsizmi?"}],
        [{"wrong": "I have been study for two hours.", "right": "I have been studying for two hours.", "why_uz": "been dan keyin -ing shakli kerak."}, {"wrong": "He has been knowing her for years.", "right": "He has known her for years.", "why_uz": "know kabi holat fe'llari odatda continuous shaklda ishlatilmaydi."}, {"wrong": "I am studying English since 2021.", "right": "I have been studying English since 2021.", "why_uz": "since bilan boshlangan davomli harakat uchun Present Perfect Continuous kerak."}],
        [_ex("b1-experience", 1, 1).replace("l1", "l2"), _ex("b1-experience", 1, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "b1-future-u1-l1", "b1-future-u1", "b1-future", "B1",
        "Future forms", "Kelajak shakllari", 1, 30,
        "Choose the future form that matches your intention: plan, arrangement or prediction.",
        "Kelajakni ifodalashning bir necha usuli bor. Going to reja va niyatni, Present Continuous shaxsiy kelishuvni, will esa qaror va bashoratni bildiradi.",
        ["Use will for instant decisions, predictions and promises.", "Use going to for plans and intentions.", "Use the present continuous for fixed arrangements and the present simple for timetables."],
        ["will + base verb", "am/is/are going to + base verb", "am/is/are + verb-ing (arrangement)"],
        {"positive": "We are going to move next month.", "negative": "I will not be late.", "question": "What will the weather be like tomorrow?"},
        [{"en": "I think it will rain this evening.", "uz": "Oqshom yomg'ir yog'adi deb o'ylayman."}, {"en": "The train leaves at 8:15 tomorrow.", "uz": "Poezda ertaga soat 8:15 da jo'naydi."}, {"en": "Are you meeting the manager today?", "uz": "Bugun menejer bilan uchrashyapsizmi?"}],
        [{"wrong": "I will go to London next week, I already bought the ticket.", "right": "I am going to London next week, I already bought the ticket.", "why_uz": "Chipta sotib olingan bo'lsa, bu qat'iy kelishuv."}, {"wrong": "Look at the clouds! It is going to rain probably.", "right": "Look at the clouds! It is going to rain.", "why_uz": "going to ko'rinib turgan dalilga asoslanadi; probably bilan will mos keladi."}, {"wrong": "I think she is going to be late. I just decided.", "right": "I think she will be late. I just decided.", "why_uz": "Shu daqiqada qilingan qaror uchun will ishlatiladi."}],
        [_ex("b1-future", 1, 1), _ex("b1-future", 1, 2)],
    ),
    grammar_lesson(
        "a2-travel-u1-l2", "a2-travel-u1", "a2-travel", "A2",
        "Modal verbs", "Modal fe'llar", 2, 25,
        "Use modal verbs to talk about ability, obligation, advice and permission.",
        "Modal fe'llar qobiliyat, majburiyat, maslahat va ruxsatni ifodalaydi. Ulardan keyin fe'l asosiy shaklda keladi va uchinchi shaxsga -s qo'shilmaydi.",
        ["Use can for ability and may/can for permission.", "Use must for strong obligation and have to for external rules.", "Use should for advice; modals are followed by the base verb."],
        ["can/must/should/may + base verb", "Subject + cannot/can not + base verb", "Can/Must/Should + subject + base verb?"],
        {"positive": "You should take an umbrella.", "negative": "You must not miss the last train.", "question": "Can I borrow your map?"},
        [{"en": "Passengers must show their tickets.", "uz": "Yo'lovchilar chiptalarini ko'rsatishlari shart."}, {"en": "You can buy a ticket at the station.", "uz": "Chiptani bekatdan xarid qilishingiz mumkin."}, {"en": "Should we book a hotel in advance?", "uz": "Mehmonxonani oldindan bron qilsak bo'ladimi?"}],
        [{"wrong": "She can speaks three languages.", "right": "She can speak three languages.", "why_uz": "Modal fe'ldan keyin fe'l asosiy shaklda bo'ladi."}, {"wrong": "You must to go now.", "right": "You must go now.", "why_uz": "must dan keyin to kerak emas."}, {"wrong": "Can you to help me?", "right": "Can you help me?", "why_uz": "Savolda ham modal fe'ldan keyin asosiy fe'l keladi."}],
        [_ex("a2-travel", 1, 1).replace("l1", "l2"), _ex("a2-travel", 1, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "b2-advanced-grammar-u2-l1", "b2-advanced-grammar-u2", "b2-advanced-grammar", "B2",
        "Passive Voice", "Passiv sifat", 1, 35,
        "Use the passive when the action is more important than the person doing it.",
        "Passiv sifat harakat bajaruvchisi muhim bo'lmaganda yoki noma'lum bo'lganda ishlatiladi. U be fe'li va o'tgan participle shaklidan tashkil topadi.",
        ["Use be + past participle in all tenses.", "Add by + agent when the doer is important.", "The object of the active sentence becomes the subject of the passive."],
        ["Subject + be + past participle", "Subject + be + not + past participle", "Be + subject + past participle?"],
        {"positive": "The bridge was built in 1995.", "negative": "The documents were not signed.", "question": "Was the meeting cancelled?"},
        [{"en": "English is spoken in many countries.", "uz": "Ingliz tili ko'p mamlakatlarda gapiriladi."}, {"en": "The report will be finished tomorrow.", "uz": "Hisobot ertaga tugatiladi."}, {"en": "The window was broken by the wind.", "uz": "Deraza shamol tomonidan sindirilgan."}],
        [{"wrong": "The letter was wrote by him.", "right": "The letter was written by him.", "why_uz": "Passivda past participle shakli kerak."}, {"wrong": "The room is clean every day.", "right": "The room is cleaned every day.", "why_uz": "Harakat uchun be + past participle kerak."}, {"wrong": "The book was written by she.", "right": "The book was written by her.", "why_uz": "by dan keyin ob'ekt shakli ishlatiladi."}],
        [_ex("b2-advanced-grammar", 2, 1), _ex("b2-advanced-grammar", 2, 2)],
    ),
    grammar_lesson(
        "b1-future-u1-l2", "b1-future-u1", "b1-future", "B1",
        "Conditionals", "Shartli gaplar", 2, 30,
        "Use conditionals to link a condition with a possible or imaginary result.",
        "Shartli gaplar shart va natijani bog'laydi. Nol shartli faktlarni, birinchi shartli real kelajakni, ikkinchi shartli xayoliy hozirgi holatni, uchinchi shartli esa o'tgandagi xayoliy natijani bildiradi.",
        ["Zero: If + present, present.", "First: If + present, will + base verb.", "Second: If + past, would + base verb; Third: If + had done, would have done."],
        ["If + present, will + base verb", "If + past, would + base verb", "If + past perfect, would have + past participle"],
        {"positive": "If it rains, we will stay at home.", "negative": "If I had known, I would not have come.", "question": "What would you do if you won a prize?"},
        [{"en": "If you heat water to 100 degrees, it boils.", "uz": "Suvni 100 darajagacha qizdirsangiz, u qaynaydi."}, {"en": "If we leave now, we will catch the train.", "uz": "Agar hozir chiqsak, poyezdga ulguramiz."}, {"en": "If I were you, I would accept the offer.", "uz": "Sening o'rningda bo'lsam, taklifni qabul qilardim."}],
        [{"wrong": "If it will rain, we will stay home.", "right": "If it rains, we will stay home.", "why_uz": "If bandida odatda hozirgi zamon ishlatiladi."}, {"wrong": "If I would have time, I would come.", "right": "If I had time, I would come.", "why_uz": "Ikkinchi shartli shart qismida o'tgan zamon kerak."}, {"wrong": "If I had known, I would came.", "right": "If I had known, I would have come.", "why_uz": "Uchinchi shartli natijada would have + participle kerak."}],
        [_ex("b1-future", 1, 1).replace("l1", "l2"), _ex("b1-future", 1, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "b2-advanced-grammar-u2-l2", "b2-advanced-grammar-u2", "b2-advanced-grammar", "B2",
        "Reported Speech", "Bilvosita nutq", 2, 35,
        "Use reported speech to say what someone said without quoting them exactly.",
        "Bilvosita nutqda so'zlar vaqt va joy bo'yicha o'zgaradi. Hozirgi zamon odatda o'tgan zamonlarga, olmoshlar va vaqt iboralari esa mos ravishda almashinadi.",
        ["Shift present to past when the reporting verb is past.", "Change pronouns and time expressions: today -> that day, here -> there.", "Use ask/wonder for questions and told/asked for instructions."],
        ["He said (that) + clause", "She asked if/whether + clause", "He told me to + base verb"],
        {"positive": "She said that she was tired.", "negative": "He said he had not finished.", "question": "They asked where we lived."},
        [{"en": "'I am busy,' he said. -> He said he was busy.", "uz": "U: 'Men bandaman,' dedi. -> U banda ekanligini aytdi."}, {"en": "'Do you like tea?' she asked. -> She asked if I liked tea.", "uz": "U: 'Choy yoqtirasizmi?' deb so'radi. -> U mendan choy yoqtirishimni so'radi."}, {"en": "'Close the door,' he said. -> He told me to close the door.", "uz": "U: 'Eshikni yop,' dedi. -> U menga eshikni yopishni buyurdi."}],
        [{"wrong": "He said that he is tired.", "right": "He said that he was tired.", "why_uz": "Asosiy fe'l o'tgan zamon bo'lsa, zamon siljiydi."}, {"wrong": "She asked where do I live.", "right": "She asked where I lived.", "why_uz": "Bilvosita savolda so'roq tartibi bo'lmaydi."}, {"wrong": "He told me close the window.", "right": "He told me to close the window.", "why_uz": "tell + object + to infinitive kerak."}],
        [_ex("b2-advanced-grammar", 2, 1).replace("l1", "l2"), _ex("b2-advanced-grammar", 2, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "a1-foundations-u1-l2", "a1-foundations-u1", "a1-foundations", "A1",
        "Articles", "Artikllar", 2, 15,
        "Use a, an and the to show whether a noun is new or already known.",
        "Artikllar otning yangi yoki ma'lum ekanligini ko'rsatadi. a/an bitta yangi narsa uchun, the esa ma'lum yoki yagona narsa uchun ishlatiladi.",
        ["Use a before consonant sounds and an before vowel sounds.", "Use the for specific, known or unique nouns.", "Use no article with plural nouns in general statements."],
        ["a/an + singular count noun", "the + specific noun", "zero article + plural/general noun"],
        {"positive": "I have a pen. The pen is blue.", "negative": "There is no article before 'music' in 'I like music'.", "question": "Is there a bank near here?"},
        [{"en": "She is an engineer.", "uz": "U muhandis."}, {"en": "The sun rises in the east.", "uz": "Quyosh sharqdan chiqadi."}, {"en": "I need a chair and a desk.", "uz": "Menga stul va stol kerak."}],
        [{"wrong": "He is a engineer.", "right": "He is an engineer.", "why_uz": "Unli tovush oldidan an ishlatiladi."}, {"wrong": "I bought a book. Book is interesting.", "right": "I bought a book. The book is interesting.", "why_uz": "Ikkinchi marta tilga olinganda the kerak."}, {"wrong": "The water is important for life.", "right": "Water is important for life.", "why_uz": "Umumiy ma'noda artikel kerak emas."}],
        [_ex("a1-foundations", 1, 1).replace("l1", "l2"), _ex("a1-foundations", 1, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "a1-foundations-u2-l2", "a1-foundations-u2", "a1-foundations", "A1",
        "Prepositions", "Predloglar", 2, 15,
        "Use prepositions of place and time to show where and when things happen.",
        "Predloglar joy va vaqt munosabatini bildiradi. in keng joylar va oylar, on yuzalar va kunlar, at aniq nuqtalar va soatlar uchun ishlatiladi.",
        ["Use in for months, years, large places and enclosed spaces.", "Use on for days, dates and surfaces.", "Use at for clock times and precise points."],
        ["in + month/year/place", "on + day/date/surface", "at + time/point"],
        {"positive": "The cat is under the table.", "negative": "We do not meet on Sundays.", "question": "Is the station near the park?"},
        [{"en": "The book is on the desk.", "uz": "Kitob stol ustida."}, {"en": "We arrive at 6 o'clock.", "uz": "Biz soat oltida yetib kelamiz."}, {"en": "My birthday is in May.", "uz": "Mening tug'ilgan kunim may oyida."}],
        [{"wrong": "We meet in 5 o'clock.", "right": "We meet at 5 o'clock.", "why_uz": "Aniq soat uchun at ishlatiladi."}, {"wrong": "The picture is in the wall.", "right": "The picture is on the wall.", "why_uz": "Yuzada joylashgan narsa uchun on kerak."}, {"wrong": "I was born in 12 March.", "right": "I was born on 12 March.", "why_uz": "Sana va kunlar bilan on ishlatiladi."}],
        [_ex("a1-foundations", 2, 1).replace("l1", "l2"), _ex("a1-foundations", 2, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "a2-food-u1-l2", "a2-food-u1", "a2-food", "A2",
        "Comparatives and Superlatives", "Solishtirish va eng yuqori daraja", 2, 25,
        "Compare two things with comparatives and three or more with superlatives.",
        "Solishtirish shakli ikki narsani taqqoslaydi: -er yoki more + than. Eng yuqori daraja the -est yoki the most bilan ifodalanadi.",
        ["Use -er than for short adjectives and more than for long adjectives.", "Use the -est / the most for the highest degree.", "Use as + adjective + as for equal comparison."],
        ["adjective-er + than", "more + adjective + than", "the + adjective-est / the most + adjective"],
        {"positive": "This soup is saltier than that one.", "negative": "The blue dress is not as cheap as the red one.", "question": "Which dish is the most popular?"},
        [{"en": "This cafe is more expensive than the market.", "uz": "Bu kafe bozordan qimmatroq."}, {"en": "It is the best bread in the shop.", "uz": "Bu do'kondagi eng yaxshi non."}, {"en": "My brother is taller than me.", "uz": "Akam mendan balandroq."}],
        [{"wrong": "He is more taller than me.", "right": "He is taller than me.", "why_uz": "Qisqa sifatlovchiga -er qo'shiladi, more kerak emas."}, {"wrong": "This is the most cheap shirt.", "right": "This is the cheapest shirt.", "why_uz": "Qisqa sifatlovchining eng yuqori shakli -est bilan yasaladi."}, {"wrong": "She is as taller as her sister.", "right": "She is as tall as her sister.", "why_uz": "as ... as orasida sifatlovchi asosiy shaklda bo'ladi."}],
        [_ex("a2-food", 1, 1).replace("l1", "l2"), _ex("a2-food", 1, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "b1-work-u2-l2", "b1-work-u2", "b1-work", "B1",
        "Gerunds and Infinitives", "Gerund va infinitiv", 2, 30,
        "Learn which verbs are followed by -ing forms and which by to + verb.",
        "Ba'zi fe'llardan keyin -ing shakli, ba'zilaridan keyin to + fe'l keladi. enjoy, avoid, suggest gerundni; decide, hope, want infinitivni talab qiladi.",
        ["Use gerunds after enjoy, avoid, mind, suggest and practice.", "Use infinitives after want, decide, hope, plan and agree.", "Some verbs, such as start and like, allow both forms."],
        ["enjoy/avoid/suggest + verb-ing", "want/decide/hope + to + verb", "It is + adjective + to + verb"],
        {"positive": "I enjoy reading reports.", "negative": "He decided not to attend the meeting.", "question": "Would you mind sending the file?"},
        [{"en": "She suggested taking a short break.", "uz": "U qisqa tanaffus olishni taklif qildi."}, {"en": "We hope to finish the project soon.", "uz": "Biz loyihani tez orada tugatishni umid qilamiz."}, {"en": "He is used to working late.", "uz": "U kech ishlashga odatlangan."}],
        [{"wrong": "I enjoy to read.", "right": "I enjoy reading.", "why_uz": "enjoy dan keyin gerund keladi."}, {"wrong": "She decided buying a new laptop.", "right": "She decided to buy a new laptop.", "why_uz": "decide dan keyin infinitiv keladi."}, {"wrong": "He avoided to answer the question.", "right": "He avoided answering the question.", "why_uz": "avoid dan keyin -ing shakli kerak."}],
        [_ex("b1-work", 2, 1).replace("l1", "l2"), _ex("b1-work", 2, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "b2-culture-u2-l2", "b2-culture-u2", "b2-culture", "B2",
        "Relative Clauses", "Nisbiy gaplar", 2, 35,
        "Use relative clauses to add information about a noun without starting a new sentence.",
        "Nisbiy gaplar ot haqida qo'shimcha ma'lumot beradi. who odamlar, which narsalar, that ikkalasi uchun, whose esa egalik uchun ishlatiladi.",
        ["Use who/that for people and which/that for things.", "Use whose for possession and where for places.", "Use commas for non-defining clauses and no commas for defining clauses."],
        ["The man who/that lives next door is a doctor.", "The book which/that I bought is useful.", "The house where she was born is old."],
        {"positive": "The writer who won the prize is from Uzbekistan.", "negative": "The film that we watched was not very good.", "question": "Do you know anyone whose English is excellent?"},
        [{"en": "The teacher who helped me was very kind.", "uz": "Menga yordam bergan o'qituvchi juda mehribon edi."}, {"en": "This is the cafe where we first met.", "uz": "Bu biz birinchi marta uchrashgan kafe."}, {"en": "My friend, who lives in London, is visiting me.", "uz": "Londonda yashaydigan do'stim menga tashrif buyuryapti."}],
        [{"wrong": "The man which called you is my uncle.", "right": "The man who called you is my uncle.", "why_uz": "Odamlar uchun who ishlatiladi."}, {"wrong": "The book who I read was long.", "right": "The book which I read was long.", "why_uz": "Narsalar uchun which yoki that kerak."}, {"wrong": "This is the house that I was born.", "right": "This is the house where I was born.", "why_uz": "Joy uchun where ishlatiladi."}],
        [_ex("b2-culture", 2, 1).replace("l1", "l2"), _ex("b2-culture", 2, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "b2-advanced-grammar-u1-l1", "b2-advanced-grammar-u1", "b2-advanced-grammar", "B2",
        "Past Perfect", "O'tgan tugallangan zamon", 1, 35,
        "Use the past perfect to show that one past action happened before another.",
        "Past Perfect had va past participle shaklidan tashkil topadi. U o'tganda bir harakat ikkinchi harakatdan oldin tugaganligini ko'rsatadi.",
        ["Use had + past participle.", "Combine with Past Simple for the later action.", "Use already, never and just to clarify the order."],
        ["Subject + had + past participle", "Subject + had not + past participle", "Had + subject + past participle?"],
        {"positive": "She had left before I arrived.", "negative": "They had not seen the message.", "question": "Had you finished dinner when he called?"},
        [{"en": "When we got to the station, the train had already gone.", "uz": "Biz bekatga yetib kelganimizda poyezd allaqachon ketgan edi."}, {"en": "I realised that I had lost my keys.", "uz": "Kalitlarimni yo'qotganimni angladim."}, {"en": "Had she told you about the change?", "uz": "U o'zgarish haqida senga aytganmidi?"}],
        [{"wrong": "When I arrived, the film already started.", "right": "When I arrived, the film had already started.", "why_uz": "Oldin tugagan harakat uchun Past Perfect kerak."}, {"wrong": "He had finish his work.", "right": "He had finished his work.", "why_uz": "had dan keyin past participle kerak."}, {"wrong": "Did you had seen him before?", "right": "Had you seen him before?", "why_uz": "Past Perfect savolida had boshlovchi bo'ladi."}],
        [_ex("b2-advanced-grammar", 1, 1), _ex("b2-advanced-grammar", 1, 2)],
    ),
    grammar_lesson(
        "b2-advanced-grammar-u1-l2", "b2-advanced-grammar-u1", "b2-advanced-grammar", "B2",
        "Past Perfect Continuous", "O'tgan tugallangan davomli zamon", 2, 35,
        "Use the past perfect continuous for duration before a past moment.",
        "Past Perfect Continuous had been va -ing shaklidan tashkil topadi. U o'tgan bir nuqtagacha davom etgan harakatning uzunligini yoki natijasini ta'kidlaydi.",
        ["Use had been + verb-ing.", "Use for and since to show duration.", "Use it for causes and visible results in a past context."],
        ["Subject + had been + verb-ing", "Subject + had not been + verb-ing", "Had + subject + been + verb-ing?"],
        {"positive": "She had been waiting for an hour when the bus came.", "negative": "They had not been working there long.", "question": "Had you been sleeping before the call?"},
        [{"en": "He was tired because he had been studying all night.", "uz": "U charchagan edi, chunki butun oqshom o'qigan edi."}, {"en": "It had been raining for hours when we left.", "uz": "Biz chiqqanimizda bir necha soat yomg'ir yog'ayotgan edi."}, {"en": "How long had you been waiting there?", "uz": "U yerda qancha vaqt kutgandingiz?"}],
        [{"wrong": "She had waiting for an hour.", "right": "She had been waiting for an hour.", "why_uz": "had dan keyin been va -ing shakli kerak."}, {"wrong": "They had been work since morning.", "right": "They had been working since morning.", "why_uz": "been dan keyin -ing shakli keladi."}, {"wrong": "When I arrived he was waiting for two hours.", "right": "When I arrived he had been waiting for two hours.", "why_uz": "O'tgan nuqtagacha davom etgan harakat uchun Past Perfect Continuous kerak."}],
        [_ex("b2-advanced-grammar", 1, 1).replace("l1", "l2"), _ex("b2-advanced-grammar", 1, 2).replace("l1", "l2")],
    ),
    grammar_lesson(
        "c1-mastery-u1-l1", "c1-mastery-u1", "c1-mastery", "C1",
        "Sentence Structure", "Gap tuzilishi", 1, 40,
        "Build clear, balanced sentences with correct clause order and parallelism.",
        "Gap tuzilishi sub'ekt, fe'l va to'ldiruvchining tartibini hamda bog'lovchilarning to'g'ri ishlatilishini o'z ichiga oladi. Murakkab gaplarda asosiy va bog'liq gaplar mantiqiy bog'lanishi kerak.",
        ["Keep the core order subject + verb + object.", "Use subordinators such as although, because and while to link clauses.", "Keep parallel items in the same grammatical form."],
        ["Subject + verb + object", "Subordinator + clause, main clause", "Not only + auxiliary + subject ... but also ..."],
        {"positive": "Although the task was difficult, we completed it on time.", "negative": "The report was neither clear nor concise.", "question": "Could you explain why the decision was delayed?"},
        [{"en": "The team worked carefully and checked every detail.", "uz": "Jamoa ehtiyotkorlik bilan ishladi va har bir tafsilotni tekshirdi."}, {"en": "Not only did the plan save money, but it also reduced waste.", "uz": "Reja nafaqat pulni tejadi, balki chiqindini ham kamaytirdi."}, {"en": "Because the data was incomplete, we repeated the survey.", "uz": "Ma'lumot to'liq bo'lmagani uchun so'rovnomani qaytadan o'tkazdik."}],
        [{"wrong": "Although it was raining, but we went out.", "right": "Although it was raining, we went out.", "why_uz": "Although va but birga ishlatilmaydi."}, {"wrong": "She likes reading and to write.", "right": "She likes reading and writing.", "why_uz": "Parallel tuzilma uchun ikkala harakat ham gerund bo'lishi kerak."}, {"wrong": "The manager asked that could we finish early.", "right": "The manager asked whether we could finish early.", "why_uz": "Bilvosita savolda whether va to'g'ri tartib kerak."}],
        [_ex("c1-mastery", 1, 1), _ex("c1-mastery", 1, 2)],
    ),
]

SKILL_LESSONS = [
    skill_lesson(
        "a1-foundations-u1-l1", "a1-foundations-u1", "a1-foundations", "A1",
        "Greetings and Introductions", "Salomlashish va tanishtirish", "vocabulary", 1, 15,
        "Learn the words you need for a first conversation in English.",
        "Dastlabki muloqotda ishlatiladigan salomlashish va o'zini tanishtirish iboralarini o'rganing.",
        ["Hello and Hi are both informal greetings.", "Use 'My name is...' or 'I am...' to introduce yourself.", "Say 'Nice to meet you' when you meet someone for the first time."],
        ["Hello / Hi + name", "My name is + name", "Nice to meet you."],
        {"positive": "Hi, my name is Ali.", "negative": "I am not Sara, I am Amina.", "question": "What is your name?"},
        [{"en": "Good morning! I am Dilshod.", "uz": "Xayrli tong! Men Dilshodman."}, {"en": "Nice to meet you, Laylo.", "uz": "Siz bilan tanishganimdan xursandman, Laylo."}],
        [{"wrong": "I am name Ali.", "right": "My name is Ali.", "why_uz": "O'z ismini bildirish uchun 'My name is' kerak."}, {"wrong": "Nice to meet yours.", "right": "Nice to meet you.", "why_uz": "To'g'ri shakl 'meet you'."}],
        [_ex("a1-foundations", 1, 1), _ex("a1-foundations", 1, 2)],
    ),
    skill_lesson(
        "a1-foundations-u2-l1", "a1-foundations-u2", "a1-foundations", "A1",
        "Numbers and Sounds", "Raqamlar va tovushlar", "pronunciation", 1, 15,
        "Practise saying numbers clearly and hearing final consonant sounds.",
        "Raqamlarni aniq talaffuz qilish va so'z oxiridagi undosh tovushlarni ajratib eshitish mashqi.",
        ["Say thirteen and thirty with different stress: thir-TEEN vs THIR-ty.", "Final -s has three sounds: /s/, /z/ and /ɪz/.", "The /θ/ sound in 'think' is different from /s/ in 'sink'."],
        ["thirTEEN / THIRty", "cats /s/, dogs /z/, buses /ɪz/"],
        {"positive": "I have thirteen apples.", "negative": "This is not thirty, it is thirteen.", "question": "Can you say the number after nineteen?"},
        [{"en": "My phone number is 555-0134.", "uz": "Mening telefon raqamim 555-0134."}, {"en": "Think, thank, three all begin with /θ/.", "uz": "think, thank, three so'zlari /θ/ bilan boshlanadi."}],
        [{"wrong": "Saying 'sink' instead of 'think'.", "right": "Say 'think' with /θ/.", "why_uz": "Til uchidagi /θ/ tovushi /s/ dan farq qiladi."}, {"wrong": "Confusing thirteen and thirty.", "right": "Stress the second syllable in thirteen.", "why_uz": "thirteen da urg'i ikkinchi, thirty da birinchi bo'g'inga tushadi."}],
        [_ex("a1-foundations", 2, 1), _ex("a1-foundations", 2, 2)],
    ),
    skill_lesson(
        "a1-daily-life-u1-l1", "a1-daily-life-u1", "a1-daily-life", "A1",
        "A Day at School", "Maktabda bir kun", "reading", 1, 20,
        "Read a short text about a school day and find specific information.",
        "Maktab kuni haqidagi qisqa matnni o'qib, kerakli ma'lumotni topishni mashq qiling.",
        ["Read the first sentence to find the main idea.", "Look for time words such as 'at eight' and 'then'.", "Do not translate every word; guess from context."],
        ["The writer + verb + time", "Then / After that + action"],
        {"positive": "The writer gets up at seven.", "negative": "The text does not mention lunchtime.", "question": "What time does the school start?"},
        [{"en": "The passage describes a student's morning routine.", "uz": "Matn o'quvchining ertalabki tartibini tasvirlaydi."}, {"en": "Scanning helps you find a name or a time quickly.", "uz": "Skimming va scanning ma'lumotni tez topishga yordam beradi."}],
        [{"wrong": "Reading every word slowly before answering.", "right": "Scan for the key word first.", "why_uz": "O'qishda asosiy ma'lumotni izlash samaraliroq."}, {"wrong": "Guessing the answer without evidence from the text.", "right": "Find the exact sentence that supports your answer.", "why_uz": "Javob matndagi dalilga asoslanishi kerak."}],
        [_ex("a1-daily-life", 1, 1), _ex("a1-daily-life", 1, 2)],
    ),
    skill_lesson(
        "a1-daily-life-u1-l2", "a1-daily-life-u1", "a1-daily-life", "A1",
        "Telling the Time", "Vaqtni aytish", "practical", 2, 20,
        "Ask for and tell the time in everyday situations.",
        "Kundalik vaziyatlarda vaqtni so'rash va aytish usullarini o'rganing.",
        ["Use 'It is + number + o'clock' for exact hours.", "Use 'half past' for 30 minutes and 'a quarter past/to' for 15 minutes.", "Use 'What time is it?' to ask."],
        ["It is + hour + o'clock", "half past + hour", "a quarter to + hour"],
        {"positive": "It is half past seven.", "negative": "It is not eight yet.", "question": "What time does the bus leave?"},
        [{"en": "The lesson starts at a quarter past nine.", "uz": "Dars soat to'qqizdan chorak o'tganda boshlanadi."}, {"en": "It is ten to five.", "uz": "Soat beshga o'n daqiqa qoldi."}],
        [{"wrong": "It is seven and thirty.", "right": "It is half past seven.", "why_uz": "Ingliz tilida yarim soat uchun 'half past' ishlatiladi."}, {"wrong": "It is a quarter past to eight.", "right": "It is a quarter to eight.", "why_uz": "past va to birga kelmaydi."}],
        [_ex("a1-daily-life", 1, 1).replace("l1", "l2"), _ex("a1-daily-life", 1, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "a1-daily-life-u2-l1", "a1-daily-life-u2", "a1-daily-life", "A1",
        "Family Members", "Oila a'zolari", "vocabulary", 1, 15,
        "Learn the words for close and extended family members.",
        "Yaqin va keng oila a'zolarini ifodalovchi so'zlarni o'rganing.",
        ["Use mother/father for parents and grandparents for grandparents.", "Aunt is your mother's or father's sister; uncle is their brother.", "Cousin is the child of your aunt or uncle."],
        ["This is my + family member", "My mother's brother is my uncle."],
        {"positive": "This is my grandmother.", "negative": "She is not my sister; she is my cousin.", "question": "How many people are there in your family?"},
        [{"en": "My uncle lives in Samarkand.", "uz": "Amakim Samarqandda yashaydi."}, {"en": "I have two brothers and one sister.", "uz": "Mening ikki akam va bir singlim bor."}],
        [{"wrong": "My father's sister is my uncle.", "right": "My father's sister is my aunt.", "why_uz": "Erkak aka-uka uchun uncle, ayol uchun aunt."}, {"wrong": "I have four person in my family.", "right": "There are four people in my family.", "why_uz": "Ko'plik shakli people, person emas."}],
        [_ex("a1-daily-life", 2, 1), _ex("a1-daily-life", 2, 2)],
    ),
    skill_lesson(
        "a1-daily-life-u2-l2", "a1-daily-life-u2", "a1-daily-life", "A1",
        "My Family", "Mening oilam", "writing", 2, 20,
        "Write a short paragraph describing your family.",
        "Oilangizni tasvirlaydigan qisqa matn yozing va oddiy gap tuzilmalarini mashq qiling.",
        ["Start with 'There are ... people in my family.'", "Describe each person with 'He/She is ...' and 'He/She works ...'.", "End with one sentence about what you like doing together."],
        ["There are + number + people in my family.", "My father is a + job.", "We like + verb-ing together."],
        {"positive": "There are four people in my family.", "negative": "My sister does not live with us.", "question": "Who is the oldest person in your family?"},
        [{"en": "My mother is a doctor. She works at a hospital.", "uz": "Onam shifokor. U kasalxonada ishlaydi."}, {"en": "We enjoy having dinner together.", "uz": "Biz birgalikda ovqatlanishni yoqtiramiz."}],
        [{"wrong": "There is four people in my family.", "right": "There are four people in my family.", "why_uz": "Ko'plik uchun there are kerak."}, {"wrong": "My father work in a bank.", "right": "My father works in a bank.", "why_uz": "Uchinchi shaxs birlikda fe'lga -s qo'shiladi."}],
        [_ex("a1-daily-life", 2, 1).replace("l1", "l2"), _ex("a1-daily-life", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "a1-basic-grammar-u2-l1", "a1-basic-grammar-u2", "a1-basic-grammar", "A1",
        "Introducing Yourself", "O'zingizni tanishtirish", "speaking", 1, 20,
        "Give a short, clear self-introduction in a friendly conversation.",
        "Do'stona muloqotda o'zingizni qisqa va aniq tanishtirishni mashq qiling.",
        ["Start with your name and where you are from.", "Add your job or studies and one interest.", "Ask a question back to keep the conversation going."],
        ["Hi, I am + name and I am from + place.", "I work as a ... / I study ...", "What about you?"],
        {"positive": "Hi, I am Anvar and I am from Bukhara.", "negative": "I am not a teacher; I am a student.", "question": "Where are you from?"},
        [{"en": "Hello, my name is Sevara. I am from Andijan.", "uz": "Assalomu alaykum, ismim Sevara. Men Andijondanman."}, {"en": "I study English and I like reading.", "uz": "Men ingliz tilini o'qiyman va kitob o'qishni yoqtiraman."}],
        [{"wrong": "I am from Uzbekistan, you?", "right": "I am from Uzbekistan. What about you?", "why_uz": "To'liq savol muloqotni davom ettiradi."}, {"wrong": "My name I am John.", "right": "My name is John.", "why_uz": "To'g'ri tuzilma 'My name is'."}],
        [_ex("a1-basic-grammar", 2, 1), _ex("a1-basic-grammar", 2, 2)],
    ),
    skill_lesson(
        "a1-basic-grammar-u2-l2", "a1-basic-grammar-u2", "a1-basic-grammar", "A1",
        "A Short Introduction", "Qisqa tanishtiruv", "listening", 2, 20,
        "Listen to a short introduction and identify basic personal details.",
        "Qisqa tanishtiruvni tinglab, ism, shahar va kasb kabi asosiy ma'lumotlarni ajratib oling.",
        ["Listen first for the name, then for the place.", "Listen for verbs such as 'live', 'work' and 'study'.", "Do not panic if you miss a word; focus on the next sentence."],
        ["The speaker is from + place", "The speaker works as a + job"],
        {"positive": "The speaker says her name is Emma.", "negative": "She does not say she is a doctor.", "question": "Where does the speaker live?"},
        [{"en": "I heard the name and the city in the first sentence.", "uz": "Birinchi gapda ism va shaharni eshitdim."}, {"en": "The speaker studies at a language school.", "uz": "Ma'ruzachi til maktabida o'qiydi."}],
        [{"wrong": "Trying to write every word while listening.", "right": "Write only the key details.", "why_uz": "Tinglashda asosiy ma'lumotga e'tibor qaratish kerak."}, {"wrong": "Answering from memory instead of the transcript.", "right": "Check your answer against the transcript.", "why_uz": "Javob matnga asoslanishi kerak."}],
        [_ex("a1-basic-grammar", 2, 1).replace("l1", "l2"), _ex("a1-basic-grammar", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "a2-travel-u1-l1", "a2-travel-u1", "a2-travel", "A2",
        "Transport and Directions", "Transport va yo'l ko'rsatish", "vocabulary", 1, 25,
        "Learn transport words and simple phrases for asking the way.",
        "Transport turlari va yo'l so'rash uchun oddiy iboralarni o'rganing.",
        ["Use 'take the bus/train' for transport and 'get off at' for stopping.", "Use 'turn left/right' and 'go straight' for directions.", "Use 'It is two stops from here' to describe distance."],
        ["Take the + transport", "Turn left at the + place", "It is near / next to the + place"],
        {"positive": "Take the number 5 bus.", "negative": "Do not turn right at the lights.", "question": "How can I get to the station?"},
        [{"en": "Go straight and turn left at the bank.", "uz": "To'g'ri boring va bank oldida chapga buriling."}, {"en": "The museum is opposite the park.", "uz": "Muzey bog'ning qarshisida."}],
        [{"wrong": "Go in the left.", "right": "Turn left.", "why_uz": "Yo'l ko'rsatishda 'turn left' iborasi ishlatiladi."}, {"wrong": "I take the train to home.", "right": "I take the train home.", "why_uz": "home oldida to kerak emas."}],
        [_ex("a2-travel", 1, 1), _ex("a2-travel", 1, 2)],
    ),
    skill_lesson(
        "a2-travel-u2-l1", "a2-travel-u2", "a2-travel", "A2",
        "A Hotel Booking Email", "Mehmonxona bronlash xati", "reading", 1, 25,
        "Read a short booking email and extract dates, room type and requests.",
        "Bronlash xatini o'qib, sana, xona turi va talablarni ajratib olishni mashq qiling.",
        ["Check the subject line for the purpose of the email.", "Look for numbers, dates and room types.", "Notice polite requests such as 'I would like...'."],
        ["I would like to book + room", "from + date / to + date", "Could you please + verb?"],
        {"positive": "The guest wants a double room.", "negative": "The email does not ask for airport transport.", "question": "How many nights does the guest want?"},
        [{"en": "I would like to book a single room for two nights.", "uz": "Ikki kechaga bir kishilik xona bron qilmoqchiman."}, {"en": "Could you send the confirmation by email?", "uz": "Tasdiqlashni elektron pochtaga yuborsangiz bo'ladimi?"}],
        [{"wrong": "I want booking a room.", "right": "I would like to book a room.", "why_uz": "would like dan keyin to + fe'l keladi."}, {"wrong": "Reading only the first line to answer all questions.", "right": "Scan the whole message for details.", "why_uz": "Ma'lumot xatning turli qismlarida bo'lishi mumkin."}],
        [_ex("a2-travel", 2, 1), _ex("a2-travel", 2, 2)],
    ),
    skill_lesson(
        "a2-travel-u2-l2", "a2-travel-u2", "a2-travel", "A2",
        "Checking In", "Mehmonxonaga ro'yxatdan o'tish", "speaking", 2, 25,
        "Take part in a short hotel check-in conversation.",
        "Mehmonxonaga kelganda ro'yxatdan o'tish suhbatida ishtirok eting.",
        ["Start with 'I have a reservation under the name...'.", "Answer questions about your stay and room type.", "Ask about breakfast and check-out time politely."],
        ["I have a reservation under + name", "Could I have + object, please?", "What time is check-out?"],
        {"positive": "I have a reservation under the name Karimov.", "negative": "I do not have a reservation.", "question": "Could I have a quiet room, please?"},
        [{"en": "Here is my passport.", "uz": "Mana mening pasportim."}, {"en": "Breakfast is included in the price.", "uz": "Nashto narxga kiritilgan."}],
        [{"wrong": "I am have a reservation.", "right": "I have a reservation.", "why_uz": "am va have birga ishlatilmaydi."}, {"wrong": "Give me the key.", "right": "Could I have the key, please?", "why_uz": "Xushmuomala so'roq shakli mosroq."}],
        [_ex("a2-travel", 2, 1).replace("l1", "l2"), _ex("a2-travel", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "a2-food-u1-l1", "a2-food-u1", "a2-food", "A2",
        "Food and Prices", "Oziq-ovqat va narxlar", "vocabulary", 1, 25,
        "Learn food vocabulary and phrases for asking about prices.",
        "Oziq-ovqat so'zlari va narxni so'rash iboralarini o'rganing.",
        ["Use countable words with a/an: an apple, a loaf of bread.", "Use 'How much is/are...?' to ask about price.", "Use 'a kilo of', 'a litre of' and 'a packet of' for quantities."],
        ["How much is + singular?", "How much are + plural?", "a kilo/litre/packet of + noun"],
        {"positive": "How much is this cheese?", "negative": "These tomatoes are not cheap.", "question": "How much are the apples?"},
        [{"en": "A litre of milk costs two dollars.", "uz": "Bir litr sut ikki dollar turadi."}, {"en": "I would like a packet of rice.", "uz": "Bir paket guruch olmoqchiman."}],
        [{"wrong": "How much is these apples?", "right": "How much are these apples?", "why_uz": "Ko'plik uchun are kerak."}, {"wrong": "I want three bread.", "right": "I want three loaves of bread.", "why_uz": "Non uchun 'loaf of' o'lchov iborasi kerak."}],
        [_ex("a2-food", 1, 1), _ex("a2-food", 1, 2)],
    ),
    skill_lesson(
        "a2-food-u2-l1", "a2-food-u2", "a2-food", "A2",
        "A Recipe Conversation", "Retsept haqida suhbat", "listening", 1, 25,
        "Listen to a cook explaining a recipe and note the ingredients and steps.",
        "Oshpaz retseptni tushuntirayotgan suhbatni tinglab, masalliqlar va bosqichlarni yozib oling.",
        ["Listen for numbers and quantities first.", "Notice sequence words: first, then, after that, finally.", "Imperatives such as 'add', 'mix' and 'cook' show the steps."],
        ["First + imperative", "Then + imperative", "Add + quantity + of + ingredient"],
        {"positive": "The cook adds two cups of flour.", "negative": "The recipe does not include sugar.", "question": "What does the cook add first?"},
        [{"en": "First, add the onions and a little oil.", "uz": "Avval piyoz va ozgina yog' qo'shing."}, {"en": "Then mix the flour with water.", "uz": "Keyin unni suv bilan aralashtiring."}],
        [{"wrong": "Listening only for ingredients and ignoring the order.", "right": "Write the sequence words too.", "why_uz": "Retsept bosqichlari tartib bilan muhim."}, {"wrong": "Confusing 'a spoon' and 'a cup'.", "right": "Listen carefully to the quantity noun.", "why_uz": "Miqdor birligi retsept ma'nosini o'zgartiradi."}],
        [_ex("a2-food", 2, 1), _ex("a2-food", 2, 2)],
    ),
    skill_lesson(
        "a2-food-u2-l2", "a2-food-u2", "a2-food", "A2",
        "A Shopping List", "Xarid ro'yxati", "writing", 2, 25,
        "Write a clear shopping list with quantities and prices.",
        "Miqdor va narxlarni o'z ichiga olgan aniq xarid ro'yxati tuzing.",
        ["List items in groups, for example fruit, dairy and bread.", "Write quantities next to each item.", "Add the total price at the end."],
        ["I need + quantity + of + noun", "The total is + amount", "I would like to buy + item"],
        {"positive": "I need one litre of milk.", "negative": "We do not need any sugar.", "question": "How much does the bread cost?"},
        [{"en": "Two loaves of bread and a kilo of apples.", "uz": "Ikki non va bir kilo olma."}, {"en": "The total price is twelve dollars.", "uz": "Umumiy narx o'n ikki dollar."}],
        [{"wrong": "I need two milk.", "right": "I need two bottles of milk.", "why_uz": "Sut uchun o'lchov iborasi kerak."}, {"wrong": "I need many rice.", "right": "I need a kilo of rice.", "why_uz": "Guruch sanalmaydigan ot, o'lchov bilan ishlatiladi."}],
        [_ex("a2-food", 2, 1).replace("l1", "l2"), _ex("a2-food", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "a2-past-u2-l1", "a2-past-u2", "a2-past", "A2",
        "A Trip to the Coast", "Sohilga sayohat", "reading", 1, 25,
        "Read a short travel story and identify the sequence of events.",
        "Qisqa sayohat hikoyasini o'qib, voqealar ketma-ketligini aniqlang.",
        ["Look for time expressions: in the morning, after lunch, later.", "Identify who did what and where.", "Use context to guess unfamiliar words."],
        ["First, we + verb-ed", "After that, we + verb-ed", "In the evening, we + verb-ed"],
        {"positive": "The family travelled by train.", "negative": "They did not swim in the sea.", "question": "What did they do after lunch?"},
        [{"en": "We arrived at the coast early in the morning.", "uz": "Biz ertalab erta sohilda yetib keldik."}, {"en": "The children collected shells on the beach.", "uz": "Bolalar sohilda chig'anoq yig'di."}],
        [{"wrong": "Guessing the order without reading time words.", "right": "Underline time expressions as you read.", "why_uz": "Vaqt iboralari voqealar tartibini ko'rsatadi."}, {"wrong": "Translating the whole text word by word.", "right": "Focus on the main events.", "why_uz": "O'qish tezligi va tushunish samaraliroq bo'ladi."}],
        [_ex("a2-past", 2, 1), _ex("a2-past", 2, 2)],
    ),
    skill_lesson(
        "a2-past-u2-l2", "a2-past-u2", "a2-past", "A2",
        "Describing Yesterday", "Kechani tasvirlash", "practical", 2, 25,
        "Produce a short spoken or written account of yesterday.",
        "O'tgan kun haqida qisqa og'zaki yoki yozma hikoya tayyorlang.",
        ["Use Past Simple for completed actions.", "Add time expressions such as 'yesterday morning'.", "Include one negative sentence for variety."],
        ["Yesterday I + verb-ed", "I did not + base verb", "In the evening, I + verb-ed"],
        {"positive": "Yesterday I visited my grandparents.", "negative": "I did not watch TV.", "question": "What did you do in the afternoon?"},
        [{"en": "I got up at seven and had breakfast.", "uz": "Yettida turib nonushta qildim."}, {"en": "I did not go out because it rained.", "uz": "Yomg'ir yog'gani uchun tashqariga chiqmadingman."}],
        [{"wrong": "Yesterday I go to the park.", "right": "Yesterday I went to the park.", "why_uz": "Aniq o'tgan vaqt bilan o'tgan zamon kerak."}, {"wrong": "I didn't went to school.", "right": "I did not go to school.", "why_uz": "did not dan keyin asosiy fe'l keladi."}],
        [_ex("a2-past", 2, 1).replace("l1", "l2"), _ex("a2-past", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "b1-experience-u2-l1", "b1-experience-u2", "b1-experience", "B1",
        "A Conversation About Hobbies", "Hobbi haqida suhbat", "listening", 1, 30,
        "Listen to two people discussing hobbies and identify details and opinions.",
        "Ikki kishining hobbi haqidagi suhbatini tinglab, tafsilotlar va fikrlarni aniqlang.",
        ["Listen for frequency words such as 'twice a week'.", "Identify reasons: 'because it helps me relax'.", "Notice agreement phrases like 'So do I'."],
        ["I have been + verb-ing for + period", "I started + verb-ing when + clause", "I find it + adjective"],
        {"positive": "The woman started swimming two years ago.", "negative": "The man does not enjoy cooking.", "question": "Why does the woman like her hobby?"},
        [{"en": "I go swimming twice a week because it helps me relax.", "uz": "Haftada ikki marta suzaman, chunki bu menga dam beradi."}, {"en": "I have been collecting stamps since school.", "uz": "Maktabdan beri marka yig'ib kelaman."}],
        [{"wrong": "Missing the reason while focusing only on the hobby name.", "right": "Listen for 'because' and 'so'.", "why_uz": "Sabab va natija tinglashda muhim."}, {"wrong": "Confusing who started the hobby first.", "right": "Track each speaker separately.", "why_uz": "Suhbatda ikki ishtirokchi bor, ularni ajratish kerak."}],
        [_ex("b1-experience", 2, 1), _ex("b1-experience", 2, 2)],
    ),
    skill_lesson(
        "b1-experience-u2-l2", "b1-experience-u2", "b1-experience", "B1",
        "Sharing Experiences", "Tajribalar bilan bo'lishish", "speaking", 2, 30,
        "Tell a partner about an experience and respond to their story.",
        "Hamkor bilan o'z tajribangiz bilan bo'lishib, uning hikoyasiga munosabat bildiring.",
        ["Use Present Perfect to introduce experience and Past Simple for details.", "Add a reaction such as 'That sounds interesting.'", "Ask a follow-up question to continue."],
        ["I have + past participle", "When did you + base verb?", "That sounds + adjective"],
        {"positive": "I have tried kayaking once.", "negative": "I have never been to a concert.", "question": "Have you ever travelled by plane?"},
        [{"en": "I have visited the museum twice. It was excellent.", "uz": "Muzeyda ikki marta bo'lganman. U juda yaxshi edi."}, {"en": "That sounds fun! How long did you stay?", "uz": "Bu qiziqarli tuyuladi! Qancha qoldingiz?"}],
        [{"wrong": "Using only short yes/no answers.", "right": "Add one detail and a question.", "why_uz": "Suhbatni davom ettirish uchun qo'shimcha ma'lumot kerak."}, {"wrong": "I have seen him yesterday.", "right": "I saw him yesterday.", "why_uz": "Aniq vaqt bilan Past Simple ishlatiladi."}],
        [_ex("b1-experience", 2, 1).replace("l1", "l2"), _ex("b1-experience", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "b1-work-u1-l1", "b1-work-u1", "b1-work", "B1",
        "Workplace Vocabulary", "Ish joyi lugati", "vocabulary", 1, 30,
        "Learn common words for jobs, tasks and workplace tools.",
        "Kasblar, vazifalar va ish vositalari bilan bog'liq keng tarqalgan so'zlarni o'rganing.",
        ["A colleague is a person you work with.", "A deadline is the final date for completing something.", "Use 'apply for a job' and 'attend a meeting' as fixed phrases."],
        ["apply for + a job", "attend + a meeting", "meet + a deadline"],
        {"positive": "My colleague sends the report.", "negative": "The deadline is not Friday.", "question": "Which skills does the job require?"},
        [{"en": "We have a team meeting at ten.", "uz": "Soat o'nda jamoa yig'ilishi bor."}, {"en": "She applied for a manager position.", "uz": "U menejer lavozimiga ariza topshirdi."}],
        [{"wrong": "I work with many colleague.", "right": "I work with many colleagues.", "why_uz": "many dan keyin ko'plik shakli kerak."}, {"wrong": "I participate a meeting.", "right": "I attend a meeting.", "why_uz": "Yig'ilishda qatnashish uchun 'attend' ishlatiladi."}],
        [_ex("b1-work", 1, 1), _ex("b1-work", 1, 2)],
    ),
    skill_lesson(
        "b1-work-u1-l2", "b1-work-u1", "b1-work", "B1",
        "A Job Advertisement", "Ish e'loni", "reading", 2, 30,
        "Read a job advertisement and identify requirements and responsibilities.",
        "Ish e'lonini o'qib, talablar va majburiyatlarni ajratib oling.",
        ["Look for headings such as 'Requirements' and 'Responsibilities'.", "Distinguish essential skills from desirable ones.", "Notice action verbs like 'manage', 'prepare' and 'report'."],
        ["The candidate must + verb", "Experience of + noun is required", "You will be responsible for + noun"],
        {"positive": "The job requires good communication skills.", "negative": "The advertisement does not mention a driving licence.", "question": "What will the successful candidate do?"},
        [{"en": "Applicants should have two years of experience.", "uz": "Arizachilarning ikki yillik tajribasi bo'lishi kerak."}, {"en": "You will report to the department manager.", "uz": "Bo'lim menejeriga hisobot berasiz."}],
        [{"wrong": "Assuming every listed skill is essential.", "right": "Check words like 'desirable' and 'essential'.", "why_uz": "E'lon talablarning ahamiyatini farqlaydi."}, {"wrong": "Ignoring the application deadline.", "right": "Scan the end of the advert for dates.", "why_uz": "Ariza topshirish muddati e'lon oxirida bo'lishi mumkin."}],
        [_ex("b1-work", 1, 1).replace("l1", "l2"), _ex("b1-work", 1, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "b1-work-u2-l1", "b1-work-u2", "b1-work", "B1",
        "A Formal Email", "Rasmiy elektron xat", "writing", 1, 30,
        "Write a short formal email asking for information.",
        "Ma'lumot so'rab qisqa rasmiy elektron xat yozing.",
        ["Use a clear subject line.", "Start with 'Dear Mr Smith' or 'Dear Sir/Madam'.", "Finish with 'Yours sincerely' or 'Yours faithfully'."],
        ["I am writing to ask about + noun", "Could you please + verb?", "Thank you for your help."],
        {"positive": "I am writing to ask about the course dates.", "negative": "I am not able to attend the meeting.", "question": "Could you send me the schedule?"},
        [{"en": "Dear Ms Azizova, I am writing to ask about the training course.", "uz": "Hurmatli ms. Azizova, men o'quv kursi haqida ma'lumot so'rab yozayapman."}, {"en": "I would be grateful for an early reply.", "uz": "Tez javob bersangiz minnatdor bo'laman."}],
        [{"wrong": "Hi guys, I want some information.", "right": "Dear Sir/Madam, I am writing to ask for information.", "why_uz": "Rasmiy xatda mos salomlashish kerak."}, {"wrong": "Please send informations.", "right": "Please send information.", "why_uz": "information sanalmaydigan ot, ko'plik shakli yo'q."}],
        [_ex("b1-work", 2, 1), _ex("b1-work", 2, 2)],
    ),
    skill_lesson(
        "b1-future-u2-l1", "b1-future-u2", "b1-future", "B1",
        "Talking About Plans", "Rejalar haqida gapirish", "speaking", 1, 30,
        "Discuss weekend and holiday plans using future forms.",
        "Dam olish kuni va ta'til rejalari haqida kelajak shakllari bilan gapiring.",
        ["Use 'going to' for plans you have already made.", "Use present continuous for fixed arrangements with another person.", "Give a reason: 'because I want to relax'."],
        ["I am going to + verb", "We are meeting + time", "What are you doing + time?"],
        {"positive": "We are going to visit my grandparents.", "negative": "I am not staying at home this weekend.", "question": "What are you doing on Saturday?"},
        [{"en": "I am going to learn driving this summer.", "uz": "Bu yoz haydashni o'rganmoqchiman."}, {"en": "We are meeting friends at six.", "uz": "Soat o'nda do'stlar bilan uchrashamiz."}],
        [{"wrong": "I will visit my grandparents, it is planned.", "right": "I am going to visit my grandparents.", "why_uz": "Oldindan tuzilgan reja uchun going to mos."}, {"wrong": "What you are doing tomorrow?", "right": "What are you doing tomorrow?", "why_uz": "Savolda auxiliary oldin keladi."}],
        [_ex("b1-future", 2, 1), _ex("b1-future", 2, 2)],
    ),
    skill_lesson(
        "b1-future-u2-l2", "b1-future-u2", "b1-future", "B1",
        "Word Stress in Predictions", "Bashoratlarda so'z urg'isi", "pronunciation", 2, 25,
        "Practise stress patterns in common prediction phrases.",
        "Bashorat iboralaridagi urg'i naqshlarini mashq qiling.",
        ["The stress in 'tomorrow' is on the second syllable.", "In 'probably', the stress is usually on the first syllable.", "Stressed words carry the main meaning in a sentence."],
        ["toMORrow", "PRObably", "I think it will RAIN."],
        {"positive": "It will probably rain tomorrow.", "negative": "I do not think it will snow.", "question": "Which word is stressed in 'tomorrow'?"},
        [{"en": "I think the price will increase.", "uz": "Narx oshadi deb o'ylayman."}, {"en": "There will probably be more traffic.", "uz": "Ehtimol, ko'proq tirbandlik bo'ladi."}],
        [{"wrong": "Stressing every word equally.", "right": "Stress the key content words.", "why_uz": "Notiqlikda asosiy so'zlarga urg'i beriladi."}, {"wrong": "Saying toMORrow as TOMorrow.", "right": "Stress the second syllable: toMORrow.", "why_uz": "Bu so'zda urg'i ikkinchi bo'g'inga tushadi."}],
        [_ex("b1-future", 2, 1).replace("l1", "l2"), _ex("b1-future", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "b2-opinions-u1-l1", "b2-opinions-u1", "b2-opinions", "B2",
        "Opinion Vocabulary", "Fikr lugati", "vocabulary", 1, 35,
        "Learn phrases for giving opinions and supporting them.",
        "Fikr bildirish va uni dalillar bilan mustahkamlash iboralarini o'rganing.",
        ["Use 'In my view' and 'As far as I am concerned' to give an opinion.", "Use 'Moreover' and 'Furthermore' to add support.", "Use 'However' to introduce a contrasting idea."],
        ["In my view, + clause", "It could be argued that + clause", "However, + contrasting clause"],
        {"positive": "In my view, public transport should be cheaper.", "negative": "I do not agree with that argument.", "question": "What is your view on online learning?"},
        [{"en": "It could be argued that homework improves discipline.", "uz": "Uy vazifasi intizomni rivojlantiradi deb aytish mumkin."}, {"en": "Moreover, it gives students extra practice.", "uz": "Bundan tashqari, talabalarga qo'shimcha mashq beradi."}],
        [{"wrong": "In my opinion, I think that...", "right": "In my opinion, ...", "why_uz": "Bu iboralar ma'nosi takrorlanadi, birini tanlang."}, {"wrong": "Despite of this opinion.", "right": "Despite this opinion.", "why_uz": "despite dan keyin of kerak emas."}],
        [_ex("b2-opinions", 1, 1), _ex("b2-opinions", 1, 2)],
    ),
    skill_lesson(
        "b2-opinions-u1-l2", "b2-opinions-u1", "b2-opinions", "B2",
        "An Opinion Paragraph", "Fikr parchasi", "writing", 2, 35,
        "Write a balanced opinion paragraph with a clear topic sentence.",
        "Aniq bosh gap va muvozanatli fikr bilan fikr parchasi yozing.",
        ["Start with a topic sentence that states your position.", "Give at least two reasons with examples.", "End with a concluding sentence."],
        ["In my view, + statement", "One reason is that + clause", "Therefore, + conclusion"],
        {"positive": "In my view, students should have less homework.", "negative": "This argument does not consider the cost.", "question": "What evidence supports your opinion?"},
        [{"en": "One reason is that homework reduces free time for reading.", "uz": "Sabablardan biri shuki, uy vazifasi kitob o'qishga qoldiradigan vaqtni kamaytiradi."}, {"en": "Therefore, a balanced approach is better.", "uz": "Shuning uchun muvozanatli yondashuv yaxshiroq."}],
        [{"wrong": "Listing opinions without reasons.", "right": "Support each opinion with a reason.", "why_uz": "Fikr dalil bilan asoslanishi kerak."}, {"wrong": "Using informal phrases such as 'I reckon' in an essay.", "right": "Use 'In my view' or 'It seems to me'.", "why_uz": "Yozma uslub rasmiyroq bo'lishi kerak."}],
        [_ex("b2-opinions", 1, 1).replace("l1", "l2"), _ex("b2-opinions", 1, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "b2-opinions-u2-l1", "b2-opinions-u2", "b2-opinions", "B2",
        "A Discussion", "Muhokama", "speaking", 1, 35,
        "Take part in a discussion, agree politely and disagree constructively.",
        "Muhokamada ishtirok etib, xushmuomala rozilik va asosli norozilik bildiring.",
        ["Use 'I see your point, but...' before disagreeing.", "Refer to your partner's idea to show you are listening.", "Invite others: 'What do you think, Amina?'"],
        ["I agree that + clause", "I see your point, but + clause", "What do you think about + noun?"],
        {"positive": "I agree that the plan is useful.", "negative": "I am not sure I agree with that.", "question": "How would you respond to this idea?"},
        [{"en": "I see your point, but the cost may be too high.", "uz": "Fikringizni tushunaman, ammo xarajat juda yuqori bo'lishi mumkin."}, {"en": "What do you think about working in teams?", "uz": "Jamoada ishlash haqida nima deb o'ylaysiz?"}],
        [{"wrong": "Interrupting with 'No, you are wrong.'", "right": "I am not sure I agree, because...", "why_uz": "Muhokamada xushmuomala norozilik mos keladi."}, {"wrong": "Giving a long monologue.", "right": "Invite other speakers to contribute.", "why_uz": "Muhokama o'zaro almashinuvni talab qiladi."}],
        [_ex("b2-opinions", 2, 1), _ex("b2-opinions", 2, 2)],
    ),
    skill_lesson(
        "b2-opinions-u2-l2", "b2-opinions-u2", "b2-opinions", "B2",
        "A Debate Clip", "Bahs yozuvi", "listening", 2, 35,
        "Listen to a short debate extract and identify each speaker's position.",
        "Qisqa bahs parchasini tinglab, har bir so'zlovchining pozitsiyasini aniqlang.",
        ["Listen for contrast signals: 'on the other hand'.", "Identify the strongest argument for each side.", "Note hedging language such as 'it may be true that'."],
        ["The first speaker argues that + clause", "The second speaker disagrees because + clause", "On the other hand, + clause"],
        {"positive": "The first speaker supports the proposal.", "negative": "The second speaker does not reject it completely.", "question": "What is the main concern of the second speaker?"},
        [{"en": "On the other hand, the plan may be expensive.", "uz": "Boshqa tomondan, reja qimmatga tushishi mumkin."}, {"en": "It may be true that fewer cars reduce pollution.", "uz": "Kamroq mashina ifloslanishni kamaytirishi rost bo'lishi mumkin."}],
        [{"wrong": "Mixing up the two speakers' opinions.", "right": "Write a short label for each voice.", "why_uz": "Bahsda ikki tomonni ajratib tinglash kerak."}, {"wrong": "Missing hedged statements.", "right": "Notice 'may', 'might' and 'perhaps'.", "why_uz": "Ehtimol iboralari fikrning kuchini bildiradi."}],
        [_ex("b2-opinions", 2, 1).replace("l1", "l2"), _ex("b2-opinions", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "b2-culture-u1-l1", "b2-culture-u1", "b2-culture", "B2",
        "A Film Review", "Film sharhi", "reading", 1, 35,
        "Read a film review and identify the reviewer's overall judgement.",
        "Film sharhini o'qib, muallifning umumiy bahosini va asosiy dalillarini aniqlang.",
        ["Read the last paragraph for the final recommendation.", "Look for evaluative adjectives such as 'moving' and 'predictable'.", "Distinguish facts about the film from opinions."],
        ["The reviewer describes + noun", "What stands out is + noun", "I would recommend it to + audience"],
        {"positive": "The reviewer praises the acting.", "negative": "The review criticises the ending.", "question": "Who would enjoy this film?"},
        [{"en": "The story is moving without being sentimental.", "uz": "Hikoya ta'sirli, lekin haddan tashqari hisobli emas."}, {"en": "The ending feels predictable.", "uz": "Oxiri oldindan ma'lum bo'lib tuyuladi."}],
        [{"wrong": "Confusing a plot fact with an opinion.", "right": "Ask whether the sentence judges or reports.", "why_uz": "Sharhda fakt va fikr farqlanadi."}, {"wrong": "Ignoring the final recommendation.", "right": "Read the last lines carefully.", "why_uz": "Umumiy baho ko'pincha oxirida beriladi."}],
        [_ex("b2-culture", 1, 1), _ex("b2-culture", 1, 2)],
    ),
    skill_lesson(
        "b2-culture-u1-l2", "b2-culture-u1", "b2-culture", "B2",
        "Writing a Review", "Sharh yozish", "practical", 2, 35,
        "Write a short balanced review of a film, book or place.",
        "Film, kitob yoki joy haqida qisqa va muvozanatli sharh yozing.",
        ["Give a brief description without revealing every detail.", "Mention both strengths and weaknesses.", "Finish with a clear recommendation."],
        ["The story follows + noun", "The strongest part is + noun", "I would recommend it to + audience"],
        {"positive": "The acting is excellent.", "negative": "The second half is slower.", "question": "Would you recommend this book?"},
        [{"en": "The film follows a young teacher in a rural village.", "uz": "Film qishloqdagi yosh o'qituvchi haqida."}, {"en": "I would recommend it to anyone who enjoys realistic drama.", "uz": "Haqiy drama yoqtiradigan har kimga tavsiya qilaman."}],
        [{"wrong": "Retelling the whole plot instead of evaluating it.", "right": "Include your judgement and reasons.", "why_uz": "Sharhda baho muhim, faqat hikoya emas."}, {"wrong": "Using only negative comments.", "right": "Give a balanced view.", "why_uz": "Muvozanatli sharh ishonchliroq."}],
        [_ex("b2-culture", 1, 1).replace("l1", "l2"), _ex("b2-culture", 1, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "b2-culture-u2-l1", "b2-culture-u2", "b2-culture", "B2",
        "Media Vocabulary", "Ommaviy axborot lugati", "vocabulary", 1, 35,
        "Learn vocabulary for news, journalism and audience response.",
        "Yangiliklar, jurnalistika va tomoshabinlar munosabati bilan bog'liq so'zlarni o'rganing.",
        ["A headline is the title of a newspaper article.", "A review gives an opinion about a film, book or performance.", "The audience is the group of people watching or listening."],
        ["according to the + source", "the headline says that + clause", "the article reports + noun"],
        {"positive": "According to the report, sales increased.", "negative": "The headline does not mention the cause.", "question": "Who is the intended audience?"},
        [{"en": "The article appeared on the front page.", "uz": "Maqola birinchi sahifada chop etildi."}, {"en": "The broadcast reached a wide audience.", "uz": "Eshittiruv keng tomoshabinlarga yetdi."}],
        [{"wrong": "The news are interesting.", "right": "The news is interesting.", "why_uz": "news ko'plik ko'rinishiga qaramay, birlik fe'l oladi."}, {"wrong": "I read a news about the election.", "right": "I read an article about the election.", "why_uz": "news sanalmaydigan ot; 'a news' deyilmaydi."}],
        [_ex("b2-culture", 2, 1), _ex("b2-culture", 2, 2)],
    ),
    skill_lesson(
        "c1-fluency-u1-l1", "c1-fluency-u1", "c1-fluency", "C1",
        "Advanced Vocabulary", "Yuqori daraja lugati", "vocabulary", 1, 40,
        "Use precise linking words and nuanced adjectives in advanced texts.",
        "Murakkab matnlarda aniq bog'lovchilar va nozik ma'noli sifatlovchilardan foydalaning.",
        ["Despite is followed by a noun or gerund, not a finite clause.", "Nevertheless is a sentence adverb and often starts a sentence.", "Consequently shows a result; however shows a contrast."],
        ["Despite + noun/-ing, main clause", "Nevertheless, + clause", "As a result, + clause"],
        {"positive": "Despite the delay, the event was a success.", "negative": "Nevertheless does not mean 'therefore'.", "question": "Which linker shows a contrast?"},
        [{"en": "The plan was ambitious; nevertheless, it succeeded.", "uz": "Reja ulug'vor edi; shunga qaramay, u amalga oshdi."}, {"en": "Consequently, the company changed its policy.", "uz": "Natijada kompaniya siyosatini o'zgartirdi."}],
        [{"wrong": "Despite of the rain, we continued.", "right": "Despite the rain, we continued.", "why_uz": "despite dan keyin of ishlatilmaydi."}, {"wrong": "However the cost was high, we bought it.", "right": "Although the cost was high, we bought it.", "why_uz": "however bog'lovchi sifatida ishlatilmaydi."}],
        [_ex("c1-fluency", 1, 1), _ex("c1-fluency", 1, 2)],
    ),
    skill_lesson(
        "c1-fluency-u1-l2", "c1-fluency-u1", "c1-fluency", "C1",
        "An Opinion Article", "Fikr maqolasi", "reading", 2, 40,
        "Read an advanced opinion article and evaluate the writer's argument.",
        "Yuqori darajadagi fikr maqolasini o'qib, muallifning dalil va xulosalarini baholang.",
        ["Identify the thesis in the introduction.", "Notice concessions before the writer's counter-argument.", "Distinguish evidence from rhetorical questions."],
        ["Admittedly, + concession", "However, + counter-argument", "The evidence suggests that + clause"],
        {"positive": "The writer acknowledges an opposing view.", "negative": "The article does not provide statistics.", "question": "What is the writer's main conclusion?"},
        [{"en": "Admittedly, the policy has short-term costs.", "uz": "To'g'ri, siyosat qisqa muddatda xarajat keltiradi."}, {"en": "The evidence suggests a long-term benefit.", "uz": "Dalillar uzoq muddatli foyda borligini ko'rsatadi."}],
        [{"wrong": "Accepting a rhetorical question as evidence.", "right": "Look for data or examples.", "why_uz": "Savol dalil bo'la olmaydi."}, {"wrong": "Ignoring the concession paragraph.", "right": "Note how the writer answers opponents.", "why_uz": "Qarshi fikrga javob argumentni kuchaytiradi."}],
        [_ex("c1-fluency", 1, 1).replace("l1", "l2"), _ex("c1-fluency", 1, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "c1-fluency-u2-l1", "c1-fluency-u2", "c1-fluency", "C1",
        "A Persuasive Letter", "Ishontirish xati", "writing", 1, 40,
        "Write a formal persuasive letter with a clear call to action.",
        "Aniq harakatga chaqiruv bilan rasmiy ishontirish xati yozing.",
        ["State the purpose in the first sentence.", "Use evidence and formal linkers to build the argument.", "End with a specific request and a polite closing."],
        ["I am writing to urge + noun", "The evidence indicates that + clause", "I would appreciate your support."],
        {"positive": "I am writing to urge the council to act.", "negative": "Despite of the cost, the plan continued.", "question": "What action do you want the reader to take?"},
        [{"en": "The evidence indicates that early action reduces costs.", "uz": "Dalillar erta chora ko'rish xarajatlarni kamaytirishini ko'rsatadi."}, {"en": "I would appreciate a response by the end of the month.", "uz": "Oy oxirigacha javob olsam minnatdor bo'laman."}],
        [{"wrong": "Using slang in a formal letter.", "right": "Choose formal linking phrases.", "why_uz": "Rasmiy xat uslubi sog'lom bo'lishi kerak."}, {"wrong": "Making a request without evidence.", "right": "Support your request with facts.", "why_uz": "Ishontirish dalilga tayanadi."}],
        [_ex("c1-fluency", 2, 1), _ex("c1-fluency", 2, 2)],
    ),
    skill_lesson(
        "c1-fluency-u2-l2", "c1-fluency-u2", "c1-fluency", "C1",
        "A Formal Discussion", "Rasmiy muhokama", "speaking", 2, 40,
        "Contribute to a formal discussion with hedged and precise language.",
        "Rasmiy muhokamada ehtiyotkor va aniq iboralar bilan ishtirok eting.",
        ["Hedge claims with 'it could be argued that'.", "Refer politely to another speaker's point.", "Use precise verbs such as 'suggest', 'indicate' and 'imply'."],
        ["It could be argued that + clause", "Building on your point, + clause", "The data suggests that + clause"],
        {"positive": "It could be argued that the policy is too rigid.", "negative": "I would not go so far as to say that.", "question": "How would you soften a strong claim?"},
        [{"en": "Building on your point, the data suggests a wider effect.", "uz": "Sizning fikringizga asoslanib aytganda, ma'lumotlar kengroq ta'sirni ko'rsatadi."}, {"en": "I would not go so far as to say it failed completely.", "uz": "Buni butunlay muvaffaqiyatsiz bo'ldi deb aytmayman."}],
        [{"wrong": "Making absolute claims without hedging.", "right": "Use 'may', 'might' or 'could'.", "why_uz": "Rasmiy muhokamada ehtiyotkorlik qadrlanadi."}, {"wrong": "Using 'Yeah, sure' in a formal setting.", "right": "I agree with that point.", "why_uz": "Oddiy iboralar rasmiy uslubga mos kelmaydi."}],
        [_ex("c1-fluency", 2, 1).replace("l1", "l2"), _ex("c1-fluency", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "c1-professional-u1-l1", "c1-professional-u1", "c1-professional", "C1",
        "A Negotiation Meeting", "Muzokara yig'ilishi", "listening", 1, 40,
        "Listen to a negotiation and identify offers, conditions and responses.",
        "Muzokarani tinglab, takliflar, shartlar va javob reaktsiyalarini aniqlang.",
        ["Listen for conditional sentences with 'if'.", "Notice concession phrases: 'provided that', 'on condition that'.", "Identify who makes the final concession."],
        ["If you + verb, we will + verb", "Provided that + clause, + main clause", "We could agree on + noun"],
        {"positive": "The buyer asks for a lower price.", "negative": "The seller does not accept the first offer.", "question": "What condition does the seller propose?"},
        [{"en": "If you lower the price, we will sign today.", "uz": "Narxni pasaytirsangiz, bugun imzolaymiz."}, {"en": "Provided that delivery is included, we can agree.", "uz": "Yetkazib berish kiritilsa, rozimiz."}],
        [{"wrong": "Missing the condition attached to an offer.", "right": "Write down every 'if' clause.", "why_uz": "Shart taklif ma'nosini o'zgartiradi."}, {"wrong": "Confusing the two negotiators' roles.", "right": "Track each speaker's offers separately.", "why_uz": "Muzokarada tomonlarning takliflari farq qiladi."}],
        [_ex("c1-professional", 1, 1), _ex("c1-professional", 1, 2)],
    ),
    skill_lesson(
        "c1-professional-u1-l2", "c1-professional-u1", "c1-professional", "C1",
        "Negotiating Terms", "Shartlarni muhokama qilish", "practical", 2, 40,
        "Practise making offers, asking for concessions and closing a deal.",
        "Taklif qilish, imtiyoz so'rash va kelishuvga erishish amaliyotini bajaring.",
        ["Start with a clear offer and a reason.", "Use conditionals to link concessions.", "Close with a summary of agreed terms."],
        ["We can offer + noun", "Provided that + clause, we will + verb", "Let us summarise what we have agreed."],
        {"positive": "We can offer a discount of five percent.", "negative": "We cannot accept that deadline.", "question": "What would you ask for in return?"},
        [{"en": "We can offer a discount if you extend the contract.", "uz": "Shartnomani uzaytirsangiz, besh foiz chegirma beramiz."}, {"en": "Let us summarise the agreed delivery dates.", "uz": "Kelishilgan yetkazib berish sanalarini xulosa qilaylik."}],
        [{"wrong": "Making demands without a reason.", "right": "Link your request to a benefit.", "why_uz": "Asoslangan taklif muzokarada samaraliroq."}, {"wrong": "Forgetting to confirm the final terms.", "right": "Summarise before closing.", "why_uz": "Xulosa tushunmovchiliklarning oldini oladi."}],
        [_ex("c1-professional", 1, 1).replace("l1", "l2"), _ex("c1-professional", 1, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "c1-professional-u2-l1", "c1-professional-u2", "c1-professional", "C1",
        "Intonation in Presentations", "Taqdimotlarda ohang", "pronunciation", 1, 40,
        "Use pitch and pausing to make a presentation sound clear and confident.",
        "Taqdimotni aniq va ishonchli qilish uchun ohang va pauzalardan foydalaning.",
        ["A falling tone signals completeness and certainty.", "A rising tone can invite a response or show uncertainty.", "Pause after a key point to let the audience absorb it."],
        ["Falling tone: The results are clear.", "Rising tone: Any questions?", "Pause, then continue."],
        {"positive": "Use a falling tone for your main conclusion.", "negative": "A rising tone may sound uncertain.", "question": "Where should the speaker pause?"},
        [{"en": "Today I will discuss three points.", "uz": "Bugun uch masalani muhokama qilaman."}, {"en": "First, let us look at the data.", "uz": "Avval ma'lumotlarga qaraymiz."}],
        [{"wrong": "Reading slides with a flat voice.", "right": "Vary pitch and pause at key points.", "why_uz": "Ohang o'zgarishi tinglovchini jalb qiladi."}, {"wrong": "Ending a firm conclusion with rising intonation.", "right": "Use a falling tone.", "why_uz": "Rising ohang ishonchsizlik tuyg'usini beradi."}],
        [_ex("c1-professional", 2, 1), _ex("c1-professional", 2, 2)],
    ),
    skill_lesson(
        "c1-professional-u2-l2", "c1-professional-u2", "c1-professional", "C1",
        "Giving a Presentation", "Taqdimot berish", "speaking", 2, 40,
        "Deliver a short professional presentation with a clear structure.",
        "Aniq tuzilma bilan qisqa kasbiy taqdimot o'tkazishni mashq qiling.",
        ["Announce the structure at the beginning.", "Use signposting phrases between sections.", "Finish with a short summary and an invitation for questions."],
        ["Today I will outline + noun", "Turning to + noun", "To summarise, + clause"],
        {"positive": "Today I will outline the main results.", "negative": "I will not discuss the budget today.", "question": "What is your final message?"},
        [{"en": "Turning to the second point, costs fell by ten percent.", "uz": "Ikkinchi masalaga o'tsak, xarajatlar o'n foizga kamaydi."}, {"en": "To summarise, the project is on schedule.", "uz": "Xulosa qilib aytganda, loyiha jadval bo'yicha ketmoqda."}],
        [{"wrong": "Starting with details before the overview.", "right": "Outline the structure first.", "why_uz": "Tinglovchi oldidan reja berilsa, ma'lumot oson tushuniladi."}, {"wrong": "Ending abruptly without a summary.", "right": "Finish with a clear conclusion.", "why_uz": "Xulosa asosiy xabarni mustahkamlaydi."}],
        [_ex("c1-professional", 2, 1).replace("l1", "l2"), _ex("c1-professional", 2, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "c1-mastery-u1-l2", "c1-mastery-u1", "c1-mastery", "C1",
        "Editing for Style", "Uslub ustida ishlash", "writing", 2, 40,
        "Revise a paragraph for clarity, parallelism and precise word choice.",
        "Parchani aniqlik, parallel tuzilma va aniq so'z tanlash jihatidan tahrir qiling.",
        ["Remove redundant pairs such as 'each and every'.", "Keep parallel elements in the same grammatical form.", "Replace vague verbs with precise ones."],
        ["Not only + auxiliary + subject ..., but also ...", "The report indicates, not 'says very much'.", "Delete repeated meaning."],
        {"positive": "The plan is concise and effective.", "negative": "The sentence is not parallel.", "question": "Which words can be removed?"},
        [{"en": "Not only did the plan save money, but it also reduced delays.", "uz": "Reja nafaqat pul tejadi, balki kechikishlarni ham kamaytirdi."}, {"en": "The data indicates a clear trend.", "uz": "Ma'lumotlar aniq tendentsiyani ko'rsatadi."}],
        [{"wrong": "Not only he came late, but also forgot the file.", "right": "Not only did he come late, but he also forgot the file.", "why_uz": "Not only boshida inverted tuzilma kerak."}, {"wrong": "She likes reading and to write.", "right": "She likes reading and writing.", "why_uz": "Parallel elementlar bir xil shaklda bo'lishi kerak."}],
        [_ex("c1-mastery", 1, 1).replace("l1", "l2"), _ex("c1-mastery", 1, 2).replace("l1", "l2")],
    ),
    skill_lesson(
        "c1-mastery-u2-l1", "c1-mastery-u2", "c1-mastery", "C1",
        "Idioms and Phrasal Verbs", "Iboralar va fe'l qo'shimchalari", "vocabulary", 1, 40,
        "Learn common advanced idioms and phrasal verbs with their precise meanings.",
        "Keng tarqalgan yuqori daraja iboralari va fe'l qo'shimchalarining aniq ma'nolarini o'rganing.",
        ["Put off means to postpone.", "Come up with means to think of an idea.", "On the same page means in agreement."],
        ["put off + noun/-ing", "come up with + idea", "We are on the same page."],
        {"positive": "They put off the meeting until Friday.", "negative": "The plan did not come up with a solution.", "question": "What does 'figure out' mean?"},
        [{"en": "She came up with a clever solution.", "uz": "U aqlli yechim topdi."}, {"en": "Let us put off the discussion until tomorrow.", "uz": "Muhokamani ertaga qoldiraylik."}],
        [{"wrong": "We are in the same page.", "right": "We are on the same page.", "why_uz": "To'g'ri ibora 'on the same page'."}, {"wrong": "He put off to call her.", "right": "He put off calling her.", "why_uz": "put off dan keyin gerund keladi."}],
        [_ex("c1-mastery", 2, 1), _ex("c1-mastery", 2, 2)],
    ),
    skill_lesson(
        "c1-mastery-u2-l2", "c1-mastery-u2", "c1-mastery", "C1",
        "Translation Nuances", "Tarjima nozikliklari", "practical", 2, 40,
        "Practise translating ideas while preserving tone and emphasis.",
        "Ohang va urg'ini saqlab, fikrlarni tarjima qilishni mashq qiling.",
        ["Translate the meaning, not word by word.", "Choose formal or informal register to match the source.", "Check collocations after translating."],
        ["He expressed his idea clearly.", "The tone is formal / informal.", "A natural equivalent is + phrase"],
        {"positive": "She explained the decision convincingly.", "negative": "The word-for-word version sounds unnatural.", "question": "Which translation keeps the emphasis?"},
        [{"en": "He expressed his view clearly and confidently.", "uz": "U o'z fikrini aniq va ishonchli ifoda etdi."}, {"en": "The proposal met with mixed reactions.", "uz": "Taklifga turli xil munosabat bildirildi."}],
        [{"wrong": "Translating each word separately.", "right": "Find a natural equivalent in the target language.", "why_uz": "So'zma-so'z tarjima ma'noni buzishi mumkin."}, {"wrong": "Ignoring the level of formality.", "right": "Match the register of the original.", "why_uz": "Uslub darajasi xabarning bir qismidir."}],
        [_ex("c1-mastery", 2, 1).replace("l1", "l2"), _ex("c1-mastery", 2, 2).replace("l1", "l2")],
    ),
]

_COURSE_ORDER = {course["id"]: course["order"] for course in COURSES}

LESSONS = sorted(
    GRAMMAR_LESSONS + SKILL_LESSONS,
    key=lambda item: (
        int(item["level"][1]),
        _COURSE_ORDER[item["course_id"]],
        int(item["unit_id"].rsplit("-u", 1)[1]),
        item["order"],
    ),
)

# ---------------------------------------------------------------------------
# Exercise builders
# ---------------------------------------------------------------------------

_FEEDBACK_CORRECT = "Correct. Well done."
_FEEDBACK_INCORRECT = "Not quite. Review the lesson and try again."


def _base_exercise(ex_id, lesson_id, kind, skill, prompt, prompt_uz, points):
    return {
        "id": ex_id,
        "lesson_id": lesson_id,
        "type": kind,
        "skill": skill,
        "prompt": prompt,
        "prompt_uz": prompt_uz,
        "points": points,
    }


def _add_feedback(exercise, correct=None, incorrect=None):
    exercise["feedback_correct"] = correct or _FEEDBACK_CORRECT
    exercise["feedback_incorrect"] = incorrect or _FEEDBACK_INCORRECT
    return exercise


def _options(pairs):
    return [{"value": value, "label": label} for value, label in pairs]


def mc(ex_id, lesson_id, skill, prompt, prompt_uz, options, answer, points=10, **extra):
    ex = _base_exercise(ex_id, lesson_id, "multiple_choice", skill, prompt, prompt_uz, points)
    ex["options"] = _options(options)
    ex["answer"] = answer
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def fill(ex_id, lesson_id, skill, prompt, prompt_uz, answer, acceptable=None, points=10, **extra):
    ex = _base_exercise(ex_id, lesson_id, "fill_blanks", skill, prompt, prompt_uz, points)
    ex["answer"] = answer
    ex["acceptable"] = acceptable or []
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def order(ex_id, lesson_id, skill, prompt, prompt_uz, tokens, answer, points=10, **extra):
    ex = _base_exercise(ex_id, lesson_id, "sentence_ordering", skill, prompt, prompt_uz, points)
    ex["tokens"] = [{"value": token, "label": token} for token in tokens]
    ex["answer"] = list(answer)
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def translate(ex_id, lesson_id, skill, prompt, prompt_uz, answer, acceptable=None, points=15, **extra):
    ex = _base_exercise(ex_id, lesson_id, "translation", skill, prompt, prompt_uz, points)
    ex["answer"] = answer
    ex["acceptable"] = acceptable or []
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def tf(ex_id, lesson_id, skill, prompt, prompt_uz, answer, points=10, **extra):
    ex = _base_exercise(ex_id, lesson_id, "true_false", skill, prompt, prompt_uz, points)
    ex["answer"] = bool(answer)
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def match(ex_id, lesson_id, skill, prompt, prompt_uz, pairs, points=15, **extra):
    ex = _base_exercise(ex_id, lesson_id, "matching", skill, prompt, prompt_uz, points)
    ex["pairs"] = [{"left": left, "right": right} for left, right in pairs]
    ex["answer"] = {left: right for left, right in pairs}
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def rc(ex_id, lesson_id, skill, prompt, prompt_uz, passage_id, options, answer, points=10, **extra):
    ex = _base_exercise(ex_id, lesson_id, "reading_comprehension", skill, prompt, prompt_uz, points)
    ex["passage_id"] = passage_id
    ex["options"] = _options(options)
    ex["answer"] = answer
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def gc(ex_id, lesson_id, skill, prompt, prompt_uz, answer, acceptable=None, points=10, **extra):
    ex = _base_exercise(ex_id, lesson_id, "grammar_correction", skill, prompt, prompt_uz, points)
    ex["answer"] = answer
    ex["acceptable"] = acceptable or []
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def vt(ex_id, lesson_id, skill, prompt, prompt_uz, options, answer, points=10, **extra):
    ex = _base_exercise(ex_id, lesson_id, "vocabulary_test", skill, prompt, prompt_uz, points)
    ex["options"] = _options(options)
    ex["answer"] = answer
    return _add_feedback(ex, extra.pop("feedback_correct", None), extra.pop("feedback_incorrect", None)) | extra


def ws(ex_id, lesson_id, skill, prompt, prompt_uz, model_answer, checklist, points=20, **extra):
    ex = _base_exercise(ex_id, lesson_id, "writing_self", skill, prompt, prompt_uz, points)
    ex["model_answer"] = model_answer
    ex["checklist"] = list(checklist)
    ex["guidance_uz"] = extra.pop("guidance_uz", "O'z javobingizni namuna bilan solishtiring va har bir bandni tekshiring.")
    return ex


def ss(ex_id, lesson_id, skill, prompt, prompt_uz, model_answer, checklist, points=20, **extra):
    ex = _base_exercise(ex_id, lesson_id, "speaking_self", skill, prompt, prompt_uz, points)
    ex["model_answer"] = model_answer
    ex["checklist"] = list(checklist)
    ex["guidance_uz"] = extra.pop("guidance_uz", "Ovozingizni yozib oling va namuna bilan solishtiring.")
    return ex


EXERCISES = [
    # A1 / a1-foundations
    vt("ex-a1-foundations-u1-l1-1", "a1-foundations-u1-l1", "vocabulary", "Which word is a greeting?", "Qaysi so'z salomlashish iborasidir?", [("hello", "Hello"), ("chair", "Chair"), ("window", "Window"), ("book", "Book")], "hello"),
    match("ex-a1-foundations-u1-l1-2", "a1-foundations-u1-l1", "vocabulary", "Match each greeting with a suitable response.", "Har bir salomlashishga mos javobni ulang.", [("Hello", "Hi"), ("How are you?", "I am fine, thanks."), ("Goodbye", "See you soon."), ("Thank you", "You are welcome.")]),
    fill("ex-a1-foundations-u1-l2-1", "a1-foundations-u1-l2", "grammar", "Fill in the articles: I have ___ brother and ___ sister. ___ brother is a teacher.", "Artikllarni to'ldiring: I have ___ brother and ___ sister. ___ brother is a teacher.", ["a", "a", "The"], acceptable=[["A", "A", "The"]]),
    mc("ex-a1-foundations-u1-l2-2", "a1-foundations-u1-l2", "grammar", "Choose the correct article: She is ___ engineer.", "To'g'ri artiklni tanlang: She is ___ engineer.", [("an", "an"), ("a", "a"), ("the", "the"), ("zero", "no article")], "an"),
    mc("ex-a1-foundations-u2-l1-1", "a1-foundations-u2-l1", "pronunciation", "Which word begins with the /θ/ sound?", "Qaysi so'z /θ/ tovushi bilan boshlanadi?", [("think", "think"), ("sink", "sink"), ("this", "this"), ("zoo", "zoo")], "think"),
    fill("ex-a1-foundations-u2-l1-2", "a1-foundations-u2-l1", "pronunciation", "Write the English word for the number 13.", "13 raqamining inglizcha so'zini yozing.", "thirteen", acceptable=["Thirteen"]),
    fill("ex-a1-foundations-u2-l2-1", "a1-foundations-u2-l2", "grammar", "Fill in the prepositions: The book is ___ the table. We meet ___ 5 o'clock.", "Predloglarni to'ldiring: The book is ___ the table. We meet ___ 5 o'clock.", ["on", "at"]),
    mc("ex-a1-foundations-u2-l2-2", "a1-foundations-u2-l2", "grammar", "Choose the correct preposition: My birthday is ___ May.", "To'g'ri predlogni tanlang: My birthday is ___ May.", [("in", "in"), ("on", "on"), ("at", "at"), ("by", "by")], "in"),

    # A1 / a1-daily-life
    rc("ex-a1-daily-life-u1-l1-1", "a1-daily-life-u1-l1", "reading", "What time does Ali go to school?", "Ali maktabga soat nechada boradi?", "p01", [("at seven", "At seven"), ("at eight", "At eight"), ("at nine", "At nine"), ("at six", "At six")], "at eight"),
    tf("ex-a1-daily-life-u1-l1-2", "a1-daily-life-u1-l1", "reading", "According to the passage, Ali gets up at seven.", "Matnga ko'ra, Ali yettida turadi.", True),
    mc("ex-a1-daily-life-u1-l2-1", "a1-daily-life-u1-l2", "practical", "It is 7:30. Choose the correct phrase.", "Soat 7:30. To'g'ri iborni tanlang.", [("half past seven", "half past seven"), ("seven and thirty", "seven and thirty"), ("half to seven", "half to seven"), ("thirty past eight", "thirty past eight")], "half past seven"),
    fill("ex-a1-daily-life-u1-l2-2", "a1-daily-life-u1-l2", "practical", "Write the missing word: It is a quarter ___ nine (9:15).", "Kerakli so'zni yozing: It is a quarter ___ nine (9:15).", "past", acceptable=["Past"]),
    vt("ex-a1-daily-life-u2-l1-1", "a1-daily-life-u2-l1", "vocabulary", "Your mother's brother is your ...", "Onangizning akasi sizning ... bo'ladi.", [("uncle", "uncle"), ("aunt", "aunt"), ("cousin", "cousin"), ("grandfather", "grandfather")], "uncle"),
    fill("ex-a1-daily-life-u2-l1-2", "a1-daily-life-u2-l1", "vocabulary", "Complete: My father's sister is my ____.", "To'ldiring: My father's sister is my ____.", "aunt", acceptable=["Aunt"]),
    ws("ex-a1-daily-life-u2-l2-1", "a1-daily-life-u2-l2", "writing", "Write five sentences about your family. Use 'There are...' and 'He/She is...'.", "Oilangiz haqida besh gap yozing. 'There are...' va 'He/She is...' tuzilmalaridan foydalaning.", "There are four people in my family. My father is a driver. My mother is a nurse. My sister is a student. We live in a small house.", ["Mentions the number of people", "Describes at least two family members", "Uses correct He/She forms"]),
    translate("ex-a1-daily-life-u2-l2-2", "a1-daily-life-u2-l2", "writing", "Translate into English: Mening oilamda to'rt kishi bor.", "Ingliz tiliga tarjima qiling: Mening oilamda to'rt kishi bor.", "There are four people in my family.", acceptable=["My family has four people."]),

    # A1 / a1-basic-grammar
    fill("ex-a1-basic-grammar-u1-l1-1", "a1-basic-grammar-u1-l1", "grammar", "Complete: He ___ (work) in a bank. They ___ (not like) coffee.", "To'ldiring: He ___ (work) in a bank. They ___ (not like) coffee.", ["works", "do not like"], acceptable=[["works", "don't like"]]),
    gc("ex-a1-basic-grammar-u1-l1-2", "a1-basic-grammar-u1-l1", "grammar", "Correct the mistake: She don't like tea.", "Xatoni tuzating: She don't like tea.", "She does not like tea.", acceptable=["She doesn't like tea."]),
    mc("ex-a1-basic-grammar-u1-l2-1", "a1-basic-grammar-u1-l2", "grammar", "Choose the correct form: She ___ a book now.", "To'g'ri shaklni tanlang: She ___ a book now.", [("is reading", "is reading"), ("reads", "reads"), ("read", "read"), ("will read", "will read")], "is reading"),
    order("ex-a1-basic-grammar-u1-l2-2", "a1-basic-grammar-u1-l2", "grammar", "Put the words in order: reading / She / book / is / a / now.", "So'zlarni tartibga soling: reading / She / book / is / a / now.", ["She", "is", "reading", "a", "book", "now"], ["She", "is", "reading", "a", "book", "now"]),
    ss("ex-a1-basic-grammar-u2-l1-1", "a1-basic-grammar-u2-l1", "speaking", "Record a 30-second self-introduction: name, country and one interest.", "30 soniyaliq o'zini tanishtiruv yozib oling: ism, mamlakat va bitta qiziqish.", "Hi, I am Anvar and I am from Uzbekistan. I study English and I like football.", ["Says their name", "Says where they are from", "Adds one interest", "Speaks clearly"]),
    fill("ex-a1-basic-grammar-u2-l1-2", "a1-basic-grammar-u2-l1", "speaking", "Complete: My name ___ Ali and I ___ from Uzbekistan.", "To'ldiring: My name ___ Ali and I ___ from Uzbekistan.", ["is", "am"]),
    tf("ex-a1-basic-grammar-u2-l2-1", "a1-basic-grammar-u2-l2", "listening", "The speaker says she is from Tashkent.", "Ma'ruzachi Toshkentdan ekanligini aytadi.", True, script_id="s01"),
    fill("ex-a1-basic-grammar-u2-l2-2", "a1-basic-grammar-u2-l2", "listening", "Complete from the script: She studies at a ____ school.", "Matn asosida to'ldiring: She studies at a ____ school.", "language", acceptable=["Language"], script_id="s01"),

    # A2 / a2-travel
    vt("ex-a2-travel-u1-l1-1", "a2-travel-u1-l1", "vocabulary", "Which vehicle travels on tracks?", "Qaysi transport rels bo'ylab harakatlanadi?", [("train", "train"), ("bus", "bus"), ("taxi", "taxi"), ("bicycle", "bicycle")], "train"),
    fill("ex-a2-travel-u1-l1-2", "a2-travel-u1-l1", "vocabulary", "Listen and complete: The train leaves from platform ____.", "Tinglab to'ldiring: The train leaves from platform ____.", "three", acceptable=["3", "Three"], script_id="s05"),
    mc("ex-a2-travel-u1-l2-1", "a2-travel-u1-l2", "grammar", "Choose the correct modal: Passengers ___ show their tickets.", "To'g'ri modal fe'lni tanlang: Passengers ___ show their tickets.", [("must", "must"), ("must to", "must to"), ("can to", "can to"), ("are", "are")], "must"),
    fill("ex-a2-travel-u1-l2-2", "a2-travel-u1-l2", "grammar", "Complete: You ___ (not) miss the last train.", "To'ldiring: You ___ (not) miss the last train.", "must not", acceptable=["mustn't"]),
    rc("ex-a2-travel-u2-l1-1", "a2-travel-u2-l1", "reading", "How many nights does the guest want to stay?", "Mehmon necha kech qolmoqchi?", "p03", [("one", "One"), ("two", "Two"), ("three", "Three"), ("four", "Four")], "two"),
    translate("ex-a2-travel-u2-l1-2", "a2-travel-u2-l1", "reading", "Translate: Men ikki kechaga xona bron qilmoqchiman.", "Tarjima qiling: Men ikki kechaga xona bron qilmoqchiman.", "I would like to book a room for two nights.", acceptable=["I want to book a room for two nights."]),
    ss("ex-a2-travel-u2-l2-1", "a2-travel-u2-l2", "speaking", "Role-play a hotel check-in: reservation, passport and breakfast question.", "Mehmonxona ro'yxatdan o'tishni rol o'ynang: bron, pasport va nashto haqida savol.", "I have a reservation under the name Karimov. Here is my passport. Is breakfast included?", ["Mentions the reservation", "Shows the passport", "Asks a question about the stay"]),
    tf("ex-a2-travel-u2-l2-2", "a2-travel-u2-l2", "speaking", "In the conversation, breakfast is included in the room price.", "Suhbatda nashto xona narxiga kiritilgan.", True, script_id="s04"),

    # A2 / a2-food
    vt("ex-a2-food-u1-l1-1", "a2-food-u1-l1", "vocabulary", "Which word means the money you pay for something?", "Qaysi so'z biror narsa uchun to'lanadigan pulni bildiradi?", [("price", "price"), ("recipe", "recipe"), ("market", "market"), ("plate", "plate")], "price"),
    match("ex-a2-food-u1-l1-2", "a2-food-u1-l1", "vocabulary", "Match the quantity phrase with the food item.", "Miqdor iborasini oziq-ovqat bilan ulang.", [("a litre of", "milk"), ("a loaf of", "bread"), ("a packet of", "rice"), ("a kilo of", "apples")]),
    fill("ex-a2-food-u1-l2-1", "a2-food-u1-l2", "grammar", "Complete: This soup is ___ (salty) than that one. It is ___ (good) soup on the menu.", "To'ldiring: This soup is ___ (salty) than that one. It is ___ (good) soup on the menu.", ["saltier", "the best"]),
    gc("ex-a2-food-u1-l2-2", "a2-food-u1-l2", "grammar", "Correct the mistake: She is as taller as her sister.", "Xatoni tuzating: She is as taller as her sister.", "She is as tall as her sister."),
    fill("ex-a2-food-u2-l1-1", "a2-food-u2-l1", "listening", "Listen and complete: Add two ____ of flour.", "Tinglab to'ldiring: Add two ____ of flour.", "cups", acceptable=["Cups"], script_id="s03"),
    mc("ex-a2-food-u2-l1-2", "a2-food-u2-l1", "listening", "What does the cook add first?", "Oshpaz avval nima qo'shadi?", [("onions and oil", "Onions and oil"), ("flour", "Flour"), ("eggs", "Eggs"), ("milk", "Milk")], "onions and oil", script_id="s03"),
    ws("ex-a2-food-u2-l2-1", "a2-food-u2-l2", "writing", "Write a shopping list with five items, quantities and the total price.", "Besh mahsulot, miqdor va umumiy narx bilan xarid ro'yxati yozing.", "I need one litre of milk, two loaves of bread, a kilo of apples, a packet of rice and three tomatoes. The total price is eighteen dollars.", ["Lists five items", "Includes quantities", "Includes a total price"]),
    translate("ex-a2-food-u2-l2-2", "a2-food-u2-l2", "writing", "Translate: Menga bir litr sut va ikki non kerak.", "Tarjima qiling: Menga bir litr sut va ikki non kerak.", "I need one litre of milk and two loaves of bread."),

    # A2 / a2-past
    fill("ex-a2-past-u1-l1-1", "a2-past-u1-l1", "grammar", "Complete: I ___ (go) to the park yesterday. She ___ (not call) me.", "To'ldiring: I ___ (go) to the park yesterday. She ___ (not call) me.", ["went", "did not call"], acceptable=[["went", "didn't call"]]),
    gc("ex-a2-past-u1-l1-2", "a2-past-u1-l1", "grammar", "Correct the mistake: Did you watched TV last night?", "Xatoni tuzating: Did you watched TV last night?", "Did you watch TV last night?"),
    order("ex-a2-past-u1-l2-1", "a2-past-u1-l2", "grammar", "Put the words in order: walking / was / She / home / when / it / rained.", "So'zlarni tartibga soling: walking / was / She / home / when / it / rained.", ["She", "was", "walking", "home", "when", "it", "rained"], ["She", "was", "walking", "home", "when", "it", "rained"]),
    mc("ex-a2-past-u1-l2-2", "a2-past-u1-l2", "grammar", "Choose the correct form: I ___ cooking when the lights went out.", "To'g'ri shaklni tanlang: I ___ cooking when the lights went out.", [("was", "was"), ("were", "were"), ("am", "am"), ("is", "is")], "was"),
    rc("ex-a2-past-u2-l1-1", "a2-past-u2-l1", "reading", "How did the family travel to the coast?", "Oila sohilga qanday borgan?", "p02", [("by train", "By train"), ("by plane", "By plane"), ("by bus", "By bus"), ("by car", "By car")], "by train"),
    tf("ex-a2-past-u2-l1-2", "a2-past-u2-l1", "reading", "The children collected shells on the beach.", "Bolalar sohilda chig'anoq yig'ishgan.", True),
    fill("ex-a2-past-u2-l2-1", "a2-past-u2-l2", "practical", "Complete: Yesterday I ___ (visit) my grandparents.", "To'ldiring: Yesterday I ___ (visit) my grandparents.", "visited"),
    ss("ex-a2-past-u2-l2-2", "a2-past-u2-l2", "practical", "Tell a partner three things you did yesterday, in order.", "Hamkoringizga kecha qilgan uch ishingizni tartib bilan ayting.", "Yesterday I got up at seven, went to the market and visited my grandmother in the evening.", ["Uses past tense verbs", "Gives three actions", "Uses a time expression"]),

    # B1 / b1-experience
    fill("ex-b1-experience-u1-l1-1", "b1-experience-u1-l1", "grammar", "Complete: I ___ (visit) three countries. She ___ (never try) sushi.", "To'ldiring: I ___ (visit) three countries. She ___ (never try) sushi.", ["have visited", "has never tried"]),
    mc("ex-b1-experience-u1-l1-2", "b1-experience-u1-l1", "grammar", "Choose the correct form: Have you ever ___ a horse?", "To'g'ri shaklni tanlang: Have you ever ___ a horse?", [("ridden", "ridden"), ("ride", "ride"), ("rode", "rode"), ("riding", "riding")], "ridden"),
    gc("ex-b1-experience-u1-l2-1", "b1-experience-u1-l2", "grammar", "Correct the mistake: I have been study for two hours.", "Xatoni tuzating: I have been study for two hours.", "I have been studying for two hours."),
    order("ex-b1-experience-u1-l2-2", "b1-experience-u1-l2", "grammar", "Put the words in order: been / She / has / studying / all / morning.", "So'zlarni tartibga soling: been / She / has / studying / all / morning.", ["She", "has", "been", "studying", "all", "morning"], ["She", "has", "been", "studying", "all", "morning"]),
    fill("ex-b1-experience-u2-l1-1", "b1-experience-u2-l1", "listening", "Listen and complete: She goes swimming ____ a week.", "Tinglab to'ldiring: She goes swimming ____ a week.", "twice", acceptable=["Twice"], script_id="s06"),
    tf("ex-b1-experience-u2-l1-2", "b1-experience-u2-l1", "listening", "The man in the conversation enjoys cooking.", "Suhbatdagi erkak ovqat qilishni yoqtiradi.", False, script_id="s06"),
    ss("ex-b1-experience-u2-l2-1", "b1-experience-u2-l2", "speaking", "Describe one experience you have had and add two details with Past Simple.", "Boshdan kechirgan bir tajribangizni ayting va ikki tafsilot qo'shing.", "I have visited Istanbul twice. I went there last year with my sister and we stayed for five days.", ["Uses Present Perfect to introduce", "Adds Past Simple details", "Speaks for at least 30 seconds"]),
    rc("ex-b1-experience-u2-l2-2", "b1-experience-u2-l2", "reading", "What does the library offer in the evening?", "Kutubxona oqshomda nima taklif qiladi?", "p05", [("reading clubs", "Reading clubs"), ("free meals", "Free meals"), ("sports classes", "Sports classes"), ("travel tickets", "Travel tickets")], "reading clubs"),

    # B1 / b1-work
    vt("ex-b1-work-u1-l1-1", "b1-work-u1-l1", "vocabulary", "A person you work with is a ...", "Birga ishlaydigan odam sizning ... bo'ladi.", [("colleague", "colleague"), ("customer", "customer"), ("neighbour", "neighbour"), ("relative", "relative")], "colleague"),
    match("ex-b1-work-u1-l1-2", "b1-work-u1-l1", "vocabulary", "Match the verb with the correct workplace phrase.", "Fe'lni ish iborasi bilan ulang.", [("apply for", "a job"), ("attend", "a meeting"), ("meet", "a deadline"), ("write", "a report")]),
    rc("ex-b1-work-u1-l2-1", "b1-work-u1-l2", "reading", "Which skill is required for the job?", "Ish uchun qaysi ko'nikma talab qilinadi?", "p04", [("communication", "Communication"), ("cooking", "Cooking"), ("sailing", "Sailing"), ("gardening", "Gardening")], "communication"),
    mc("ex-b1-work-u1-l2-2", "b1-work-u1-l2", "reading", "What should applicants send with their CV?", "Arizachilar CV bilan birga nima yuborishlari kerak?", [("a short cover letter", "A short cover letter"), ("a photo album", "A photo album"), ("a map", "A map"), ("a recipe", "A recipe")], "a short cover letter"),
    ws("ex-b1-work-u2-l1-1", "b1-work-u2-l1", "writing", "Write a formal email asking about a training course: dates, price and certificate.", "O'quv kursi haqida sana, narx va sertifikatni so'rab rasmiy xat yozing.", "Dear Sir/Madam, I am writing to ask about the training course. Could you please send me the dates, the price and information about the certificate? Thank you for your help. Yours faithfully, Aziz Karimov", ["Has a clear subject or purpose", "Uses a formal greeting", "Asks at least two questions"]),
    gc("ex-b1-work-u2-l1-2", "b1-work-u2-l1", "writing", "Correct the mistake: Please send informations about the course.", "Xatoni tuzating: Please send informations about the course.", "Please send information about the course."),
    mc("ex-b1-work-u2-l2-1", "b1-work-u2-l2", "grammar", "Choose the correct form: I enjoy ___ reports.", "To'g'ri shaklni tanlang: I enjoy ___ reports.", [("reading", "reading"), ("to read", "to read"), ("read", "read"), ("reads", "reads")], "reading"),
    fill("ex-b1-work-u2-l2-2", "b1-work-u2-l2", "grammar", "Complete: She decided ___ (buy) a new laptop.", "To'ldiring: She decided ___ (buy) a new laptop.", "to buy"),

    # B1 / b1-future
    mc("ex-b1-future-u1-l1-1", "b1-future-u1-l1", "grammar", "Choose the best form: I think it ___ rain tonight.", "Eng mos shaklni tanlang: I think it ___ rain tonight.", [("will", "will"), ("is going to", "is going to"), ("going to", "going to"), ("would", "would")], "will"),
    fill("ex-b1-future-u1-l1-2", "b1-future-u1-l1", "grammar", "Complete: The train ___ (leave) at 8:15 tomorrow. We ___ (meet) friends at six.", "To'ldiring: The train ___ (leave) at 8:15 tomorrow. We ___ (meet) friends at six.", ["leaves", "are meeting"]),
    fill("ex-b1-future-u1-l2-1", "b1-future-u1-l2", "grammar", "Complete the first conditional: If it ___ (rain), we will stay at home.", "Birinchi shartli gapni to'ldiring: If it ___ (rain), we will stay at home.", "rains"),
    gc("ex-b1-future-u1-l2-2", "b1-future-u1-l2", "grammar", "Correct the mistake: If I would have time, I would come.", "Xatoni tuzating: If I would have time, I would come.", "If I had time, I would come."),
    ss("ex-b1-future-u2-l1-1", "b1-future-u2-l1", "speaking", "Talk about your plans for next weekend using going to and present continuous.", "Kelasi dam olish kunlari rejalaringizni going to va Present Continuous bilan ayting.", "I am going to visit my grandparents on Saturday. On Sunday, I am meeting friends at a cafe.", ["Uses going to for a plan", "Uses present continuous for an arrangement", "Gives times or days"]),
    fill("ex-b1-future-u2-l1-2", "b1-future-u2-l1", "speaking", "Complete: We ___ going to visit my grandparents tomorrow.", "To'ldiring: We ___ going to visit my grandparents tomorrow.", "are"),
    mc("ex-b1-future-u2-l2-1", "b1-future-u2-l2", "pronunciation", "Which syllable is stressed in 'tomorrow'?", "'tomorrow' so'zining qaysi bo'g'ini urg'uli?", [("second", "Second"), ("first", "First"), ("third", "Third"), ("fourth", "Fourth")], "second"),
    fill("ex-b1-future-u2-l2-2", "b1-future-u2-l2", "pronunciation", "In the word 'probably', the stress falls on the ____ syllable.", "'probably' so'zida urg'i qaysi bo'g'inga tushadi?", "first", acceptable=["First"]),

    # B2 / b2-opinions
    vt("ex-b2-opinions-u1-l1-1", "b2-opinions-u1-l1", "vocabulary", "Which linker introduces a contrasting idea?", "Qaysi bog'lovchi qarama-qarshi fikrni kiritadi?", [("However", "However"), ("Moreover", "Moreover"), ("Therefore", "Therefore"), ("Also", "Also")], "However"),
    match("ex-b2-opinions-u1-l1-2", "b2-opinions-u1-l1", "vocabulary", "Match each phrase with its function.", "Har bir iborani vazifasi bilan ulang.", [("In my view", "giving an opinion"), ("Moreover", "adding support"), ("However", "contrast"), ("Therefore", "result")]),
    ws("ex-b2-opinions-u1-l2-1", "b2-opinions-u1-l2", "writing", "Write a 120-word opinion paragraph about online learning with two reasons.", "Onlayn ta'lim haqida ikki sabab bilan 120 so'zlik fikr parchasi yozing.", "In my view, online learning is useful when it is combined with classroom teaching. One reason is that students can review lessons at their own pace. Moreover, recorded classes help people who miss a session. However, online courses require strong self-discipline. Therefore, schools should offer a balanced approach.", ["States an opinion clearly", "Gives two reasons", "Includes a concluding sentence"]),
    rc("ex-b2-opinions-u1-l2-2", "b2-opinions-u1-l2", "reading", "What does the writer recommend about school uniforms?", "Muallif maktab formasi haqida nima tavsiya qiladi?", "p07", [("allowing choice", "Allowing choice"), ("banning all uniforms", "Banning all uniforms"), ("making them free", "Making them free"), ("ending school", "Ending school")], "allowing choice"),
    ss("ex-b2-opinions-u2-l1-1", "b2-opinions-u2-l1", "speaking", "Give your opinion on a topic and respond politely to a different view.", "Bir mavzu bo'yicha fikr bildiring va boshqa fikrga xushmuomala javob bering.", "I agree that teamwork is important. I see your point, but individual work also builds responsibility.", ["States an opinion", "Uses a polite disagreement phrase", "Gives a reason"]),
    fill("ex-b2-opinions-u2-l1-2", "b2-opinions-u2-l1", "speaking", "Complete the phrase: In my ___, this policy is too strict.", "Iboralni to'ldiring: In my ___, this policy is too strict.", "opinion", acceptable=["view"]),
    mc("ex-b2-opinions-u2-l2-1", "b2-opinions-u2-l2", "listening", "What is the main concern in the debate clip?", "Bahs yozuvidagi asosiy tashvish nima?", [("cost", "Cost"), ("weather", "Weather"), ("transport", "Transport"), ("music", "Music")], "cost", script_id="s08"),
    tf("ex-b2-opinions-u2-l2-2", "b2-opinions-u2-l2", "listening", "The second speaker completely rejects the proposal.", "Ikkinchi so'zlovchi taklifni butunlay rad etadi.", False, script_id="s08"),

    # B2 / b2-culture
    rc("ex-b2-culture-u1-l1-1", "b2-culture-u1-l1", "reading", "What does the reviewer praise in the film?", "Sharh muallifi filmda nimani maqtaydi?", "p06", [("the acting", "The acting"), ("the length", "The length"), ("the ticket price", "The ticket price"), ("the soundtrack only", "The soundtrack only")], "the acting"),
    vt("ex-b2-culture-u1-l1-2", "b2-culture-u1-l1", "vocabulary", "A review usually gives ...", "Sharh odatda nima beradi?", [("an opinion", "An opinion"), ("a recipe", "A recipe"), ("a map", "A map"), ("a ticket", "A ticket")], "an opinion"),
    ws("ex-b2-culture-u1-l2-1", "b2-culture-u1-l2", "writing", "Write a 120-word review of a film or book: description, one strength, one weakness, recommendation.", "Film yoki kitob haqida 120 so'zlik sharh yozing: tavsif, bir kuchli va bir zaif tomon, tavsiya.", "The story follows a young teacher who moves to a rural village. The acting is natural and the photography is beautiful. The first half moves quickly, but the ending feels predictable. Overall, it is a thoughtful film and I would recommend it to viewers who enjoy realistic drama.", ["Gives a brief description", "Mentions a strength and a weakness", "Ends with a recommendation"]),
    translate("ex-b2-culture-u1-l2-2", "b2-culture-u1-l2", "writing", "Translate: Film juda ta'sirli va qiziqarli edi.", "Tarjima qiling: Film juda ta'sirli va qiziqarli edi.", "The film was very moving and interesting."),
    vt("ex-b2-culture-u2-l1-1", "b2-culture-u2-l1", "vocabulary", "A headline is ...", "Sarlavha nima?", [("the title of a newspaper article", "The title of a newspaper article"), ("the last paragraph", "The last paragraph"), ("a type of camera", "A type of camera"), ("the price of a paper", "The price of a paper")], "the title of a newspaper article"),
    match("ex-b2-culture-u2-l1-2", "b2-culture-u2-l1", "vocabulary", "Match the media word with its meaning.", "Axborot so'zini ma'nosi bilan ulang.", [("headline", "title of an article"), ("audience", "people watching"), ("broadcast", "TV or radio programme"), ("journalist", "writer of news")]),
    mc("ex-b2-culture-u2-l2-1", "b2-culture-u2-l2", "grammar", "Choose the correct relative pronoun: The writer ___ won the prize is from Uzbekistan.", "To'g'ri nisbiy olmoshni tanlang: The writer ___ won the prize is from Uzbekistan.", [("who", "who"), ("which", "which"), ("what", "what"), ("where", "where")], "who"),
    gc("ex-b2-culture-u2-l2-2", "b2-culture-u2-l2", "grammar", "Correct the mistake: The man which called you is my uncle.", "Xatoni tuzating: The man which called you is my uncle.", "The man who called you is my uncle."),

    # B2 / b2-advanced-grammar
    fill("ex-b2-advanced-grammar-u1-l1-1", "b2-advanced-grammar-u1-l1", "grammar", "Complete: When we arrived, the film ___ already ___ (start). They ___ (not finish) the report.", "To'ldiring: When we arrived, the film ___ already ___ (start). They ___ (not finish) the report.", ["had", "started", "had not finished"]),
    gc("ex-b2-advanced-grammar-u1-l1-2", "b2-advanced-grammar-u1-l1", "grammar", "Correct the mistake: When I arrived, the film already started.", "Xatoni tuzating: When I arrived, the film already started.", "When I arrived, the film had already started."),
    order("ex-b2-advanced-grammar-u1-l2-1", "b2-advanced-grammar-u1-l2", "grammar", "Put the words in order: been / waiting / She / had / for / an / hour.", "So'zlarni tartibga soling: been / waiting / She / had / for / an / hour.", ["She", "had", "been", "waiting", "for", "an", "hour"], ["She", "had", "been", "waiting", "for", "an", "hour"]),
    mc("ex-b2-advanced-grammar-u1-l2-2", "b2-advanced-grammar-u1-l2", "grammar", "Choose the correct form: He was tired because he ___ all night.", "To'g'ri shaklni tanlang: He was tired because he ___ all night.", [("had been studying", "had been studying"), ("has studied", "has studied"), ("is studying", "is studying"), ("studies", "studies")], "had been studying"),
    gc("ex-b2-advanced-grammar-u2-l1-1", "b2-advanced-grammar-u2-l1", "grammar", "Correct the mistake: The letter was wrote by him.", "Xatoni tuzating: The letter was wrote by him.", "The letter was written by him."),
    fill("ex-b2-advanced-grammar-u2-l1-2", "b2-advanced-grammar-u2-l1", "grammar", "Complete: English ___ (speak) in many countries. The bridge ___ (build) in 1995.", "To'ldiring: English ___ (speak) in many countries. The bridge ___ (build) in 1995.", ["is spoken", "was built"]),
    fill("ex-b2-advanced-grammar-u2-l2-1", "b2-advanced-grammar-u2-l2", "grammar", "Complete the reported speech: She said that she ___ tired. They asked where we ___.", "Bilvosita nutqni to'ldiring: She said that she ___ tired. They asked where we ___.", ["was", "lived"]),
    order("ex-b2-advanced-grammar-u2-l2-2", "b2-advanced-grammar-u2-l2", "grammar", "Put the words in order: told / He / me / to / close / the / door.", "So'zlarni tartibga soling: told / He / me / to / close / the / door.", ["He", "told", "me", "to", "close", "the", "door"], ["He", "told", "me", "to", "close", "the", "door"]),

    # C1 / c1-fluency
    vt("ex-c1-fluency-u1-l1-1", "c1-fluency-u1-l1", "vocabulary", "Which word means 'in spite of'?", "Qaysi so'z 'qaramay' degan ma'noni bildiradi?", [("despite", "despite"), ("therefore", "therefore"), ("moreover", "moreover"), ("besides", "besides")], "despite"),
    fill("ex-c1-fluency-u1-l1-2", "c1-fluency-u1-l1", "vocabulary", "Complete: ___ the rain, the match continued. The plan was ambitious; ___, it succeeded.", "To'ldiring: ___ the rain, the match continued. The plan was ambitious; ___, it succeeded.", ["Despite", "nevertheless"]),
    rc("ex-c1-fluency-u1-l2-1", "c1-fluency-u1-l2", "reading", "What is the writer's main conclusion about the policy?", "Muallif siyosat bo'yicha asosiy xulosasi nima?", "p09", [("long-term benefit", "Long-term benefit"), ("immediate failure", "Immediate failure"), ("no change", "No change"), ("higher costs only", "Higher costs only")], "long-term benefit"),
    tf("ex-c1-fluency-u1-l2-2", "c1-fluency-u1-l2", "reading", "The writer acknowledges an opposing view before answering it.", "Muallif qarshi fikrni tan olib, keyin unga javob beradi.", True),
    ws("ex-c1-fluency-u2-l1-1", "c1-fluency-u2-l1", "writing", "Write a 150-word persuasive letter asking the council to improve a public park, with evidence and a specific request.", "Hokimiyatdan bog'ni yaxshilashni so'rab, dalil va aniq talab bilan 150 so'zlik xat yozing.", "Dear Sir/Madam, I am writing to urge the council to improve the equipment in our local park. The evidence indicates that safe play areas encourage children to exercise regularly. Last year, two of the old machines were closed for repairs. A small investment would benefit many families. I would appreciate a response by the end of the month. Yours faithfully, Dilshod Rahimov", ["States the purpose in the first sentence", "Includes evidence", "Ends with a specific request"]),
    gc("ex-c1-fluency-u2-l1-2", "c1-fluency-u2-l1", "writing", "Correct the mistake: Despite of the cost, we decided to invest.", "Xatoni tuzating: Despite of the cost, we decided to invest.", "Despite the cost, we decided to invest."),
    ss("ex-c1-fluency-u2-l2-1", "c1-fluency-u2-l2", "speaking", "Give a formal opinion on a proposal and hedge your claim.", "Taklif haqida rasmiy fikr bildiring va da'voni yumshating.", "It could be argued that the proposal is useful, although the cost may be significant.", ["Uses a hedging phrase", "Uses formal vocabulary", "Gives a balanced view"]),
    mc("ex-c1-fluency-u2-l2-2", "c1-fluency-u2-l2", "speaking", "Which phrase is the most formal?", "Qaysi ibora eng rasmiy?", [("It could be argued that...", "It could be argued that..."), ("I reckon...", "I reckon..."), ("Yeah, sure", "Yeah, sure"), ("I guess", "I guess")], "It could be argued that..."),

    # C1 / c1-professional
    mc("ex-c1-professional-u1-l1-1", "c1-professional-u1-l1", "listening", "What does the buyer ask for in the negotiation?", "Muzokarada xaridor nima talab qiladi?", [("a lower price", "A lower price"), ("a longer holiday", "A longer holiday"), ("new offices", "New offices"), ("free training", "Free training")], "a lower price", script_id="s09"),
    fill("ex-c1-professional-u1-l1-2", "c1-professional-u1-l1", "listening", "Complete from the script: If you lower the price, we will sign the ____ today.", "Matn asosida to'ldiring: If you lower the price, we will sign the ____ today.", "contract", acceptable=["Contract"], script_id="s09"),
    ss("ex-c1-professional-u1-l2-1", "c1-professional-u1-l2", "practical", "Make an offer with a condition and summarise the agreed terms.", "Shart bilan taklif qiling va kelishilgan shartlarni xulosa qiling.", "We can offer a five percent discount if you extend the contract for two years. Let us summarise the agreed delivery dates.", ["Makes a clear offer", "Includes a conditional clause", "Summarises the agreement"]),
    translate("ex-c1-professional-u1-l2-2", "c1-professional-u1-l2", "practical", "Translate: Agar narxni pasaytirsangiz, biz darhol shartnoma imzolaymiz.", "Tarjima qiling: Agar narxni pasaytirsangiz, biz darhol shartnoma imzolaymiz.", "If you lower the price, we will sign the contract immediately."),
    mc("ex-c1-professional-u2-l1-1", "c1-professional-u2-l1", "pronunciation", "What does a rising tone at the end of a question often signal?", "Savol oxiridagi ko'tarilgan ohang ko'pincha nimani bildiradi?", [("an invitation to respond", "An invitation to respond"), ("complete certainty", "Complete certainty"), ("the end of the topic", "The end of the topic"), ("a statement of fact", "A statement of fact")], "an invitation to respond"),
    fill("ex-c1-professional-u2-l1-2", "c1-professional-u2-l1", "pronunciation", "A falling tone at the end of a statement usually shows ____.", "Gap oxiridagi pasayuvchi ohang odatda nimani ko'rsatadi?", "certainty", acceptable=["completeness", "certainty and completeness"]),
    ss("ex-c1-professional-u2-l2-1", "c1-professional-u2-l2", "speaking", "Deliver a one-minute presentation with an outline, two points and a conclusion.", "Reja, ikki asosiy nuqta va xulosa bilan bir daqiqaliq taqdimot bering.", "Today I will outline two results. First, costs fell by ten percent. Second, delivery time improved. To summarise, the project is on schedule.", ["Announces the structure", "Presents two points", "Ends with a summary"]),
    tf("ex-c1-professional-u2-l2-2", "c1-professional-u2-l2", "speaking", "In the recording, the speaker outlines three main points.", "Yozuvda ma'ruzachi uch asosiy nuqtani e'lon qiladi.", True, script_id="s10"),

    # C1 / c1-mastery
    order("ex-c1-mastery-u1-l1-1", "c1-mastery-u1-l1", "grammar", "Put the words in order: difficult / Although / was / the / task / we / it / completed / on / time.", "So'zlarni tartibga soling: difficult / Although / was / the / task / we / it / completed / on / time.", ["Although", "the", "task", "was", "difficult", "we", "completed", "it", "on", "time"], ["Although", "the", "task", "was", "difficult", "we", "completed", "it", "on", "time"]),
    gc("ex-c1-mastery-u1-l1-2", "c1-mastery-u1-l1", "grammar", "Correct the mistake: Although it was raining, but we went out.", "Xatoni tuzating: Although it was raining, but we went out.", "Although it was raining, we went out."),
    ws("ex-c1-mastery-u1-l2-1", "c1-mastery-u1-l2", "writing", "Rewrite a short paragraph to remove repetition and make parallel structures consistent.", "Qisqa parchani takrorlardan tozalab, parallel tuzilmalarni izchil qiling.", "The plan was concise and effective. It saved money and reduced delays, and the team welcomed it.", ["Removes repeated wording", "Uses parallel structures", "Keeps the original meaning"]),
    gc("ex-c1-mastery-u1-l2-2", "c1-mastery-u1-l2", "writing", "Correct the mistake: Not only he came late, but also forgot the file.", "Xatoni tuzating: Not only he came late, but also forgot the file.", "Not only did he come late, but he also forgot the file."),
    vt("ex-c1-mastery-u2-l1-1", "c1-mastery-u2-l1", "vocabulary", "What does 'to put off' mean?", "'to put off' nimani anglatadi?", [("to postpone", "To postpone"), ("to start quickly", "To start quickly"), ("to finish", "To finish"), ("to remember", "To remember")], "to postpone"),
    match("ex-c1-mastery-u2-l1-2", "c1-mastery-u2-l1", "vocabulary", "Match the idiom or phrasal verb with its meaning.", "Ibora yoki fe'l qo'shimchasini ma'nosi bilan ulang.", [("put off", "postpone"), ("come up with", "think of"), ("figure out", "understand"), ("on the same page", "in agreement")]),
    rc("ex-c1-mastery-u2-l2-1", "c1-mastery-u2-l2", "reading", "What is the main idea of the museum passage?", "Muzey haqidagi matnning asosiy g'oyasi nima?", "p10", [("a new exhibition of local history", "A new exhibition of local history"), ("a ticket price increase", "A ticket price increase"), ("a closed building", "A closed building"), ("a sports competition", "A sports competition")], "a new exhibition of local history"),
    translate("ex-c1-mastery-u2-l2-2", "c1-mastery-u2-l2", "practical", "Translate: U o'z fikrini aniq va ishonchli tarzda ifoda etdi.", "Tarjima qiling: U o'z fikrini aniq va ishonchli tarzda ifoda etdi.", "He expressed his idea clearly and confidently."),
]

# ---------------------------------------------------------------------------
# Vocabulary
# ---------------------------------------------------------------------------

VOCAB_CATEGORIES = [
    {"id": "greetings", "title": "Greetings and Introductions", "title_uz": "Salomlashish va tanishtirish", "description": "Words for meeting people and starting a conversation.", "description_uz": "Odamlar bilan uchrashish va suhbat boshlash so'zlari.", "icon": "handshake"},
    {"id": "family", "title": "Family", "title_uz": "Oila", "description": "Names for close and extended family members.", "description_uz": "Yaqin va keng oila a'zolarining nomlari.", "icon": "users"},
    {"id": "daily-routines", "title": "Daily Routines", "title_uz": "Kundalik tartib", "description": "Verbs and nouns for everyday activities.", "description_uz": "Kundalik harakatlarning fe'l va otlari.", "icon": "sun"},
    {"id": "food", "title": "Food and Drink", "title_uz": "Oziq-ovqat va ichimlik", "description": "Common food items, quantities and prices.", "description_uz": "Keng tarqalgan oziq-ovqat, miqdor va narx so'zlari.", "icon": "utensils"},
    {"id": "travel", "title": "Travel and Transport", "title_uz": "Sayohat va transport", "description": "Transport, stations, hotels and directions.", "description_uz": "Transport, bekatlar, mehmonxonalar va yo'l ko'rsatish.", "icon": "plane"},
    {"id": "work", "title": "Work and Study", "title_uz": "Ish va o'qish", "description": "Jobs, colleagues, meetings and deadlines.", "description_uz": "Kasblar, hamkasblar, yig'ilishlar va muddatlar.", "icon": "briefcase"},
    {"id": "education", "title": "Education", "title_uz": "Ta'lim", "description": "Classroom, study and assessment vocabulary.", "description_uz": "Sinf, o'qish va baholash lugati.", "icon": "book"},
    {"id": "media", "title": "Media", "title_uz": "Ommaviy axborot", "description": "News, reviews, broadcasts and audience words.", "description_uz": "Yangiliklar, sharhlar, eshittirishlar va tomoshabinlar.", "icon": "newspaper"},
    {"id": "emotions", "title": "Emotions", "title_uz": "His-tuyg'ular", "description": "Adjectives for feelings and reactions.", "description_uz": "Hislar va reaktsiyalar uchun sifatlovchilar.", "icon": "heart"},
    {"id": "advanced-phrases", "title": "Advanced Linking Phrases", "title_uz": "Yuqori daraja bog'lovchi iboralar", "description": "Linkers for contrast, result and concession.", "description_uz": "Qarama-qarshilik, natija va tan olish uchun bog'lovchilar.", "icon": "link"},
]


def _word(word_id, word, translation, example, example_translation, category, level, pronunciation, part_of_speech):
    return {
        "id": word_id,
        "word": word,
        "translation": translation,
        "example": example,
        "example_translation": example_translation,
        "category": category,
        "level": level,
        "pronunciation": pronunciation,
        "part_of_speech": part_of_speech,
        "audio_url": None,
    }


_WORD_ROWS = [
    ("hello", "salom", "Hello, my name is Aziz.", "Assalomu alaykum, ismim Aziz.", "greetings", "A1", "/həˈləʊ/", "interjection"),
    ("goodbye", "xayr", "Goodbye, see you tomorrow.", "Xayr, ertaga ko'rishamiz.", "greetings", "A1", "/ˌɡʊdˈbaɪ/", "interjection"),
    ("thanks", "rahmat", "Thanks for your help.", "Yordamingiz uchun rahmat.", "greetings", "A1", "/θæŋks/", "noun"),
    ("please", "iltimos", "Please sit down.", "Iltimos, o'tiring.", "greetings", "A1", "/pliːz/", "adverb"),
    ("sorry", "kechirasiz", "Sorry, I am late.", "Kechirasiz, kechikdim.", "greetings", "A1", "/ˈsɒri/", "adjective"),
    ("name", "ism", "My name is Laylo.", "Ismim Laylo.", "greetings", "A1", "/neɪm/", "noun"),
    ("friend", "do'st", "He is my best friend.", "U mening eng yaqin do'stim.", "greetings", "A1", "/frend/", "noun"),
    ("teacher", "o'qituvchi", "Our teacher is very patient.", "O'qituvchimiz juda sabrli.", "greetings", "A1", "/ˈtiːtʃə/", "noun"),
    ("student", "talaba", "She is a first-year student.", "U birinchi bosqich talabasi.", "greetings", "A1", "/ˈstjuːdnt/", "noun"),
    ("welcome", "xush kelibsiz", "Welcome to our school.", "Maktabimizga xush kelibsiz.", "greetings", "A1", "/ˈwelkəm/", "interjection"),
    ("mother", "ona", "My mother works at a hospital.", "Onam kasalxonada ishlaydi.", "family", "A1", "/ˈmʌðə/", "noun"),
    ("father", "ota", "My father likes reading.", "Otam kitob o'qishni yoqtiradi.", "family", "A1", "/ˈfɑːðə/", "noun"),
    ("sister", "singil", "My sister is two years younger.", "Singlim mendan ikki yosh kichik.", "family", "A1", "/ˈsɪstə/", "noun"),
    ("brother", "aka", "My brother studies at university.", "Akam universitetda o'qiydi.", "family", "A1", "/ˈbrʌðə/", "noun"),
    ("grandmother", "buvi", "My grandmother lives in Bukhara.", "Buvim Buxoroda yashaydi.", "family", "A1", "/ˈɡrænmʌðə/", "noun"),
    ("grandfather", "bobo", "My grandfather tells good stories.", "Bobom yaxshi hikoyalar aytadi.", "family", "A1", "/ˈɡrænfɑːðə/", "noun"),
    ("cousin", "amakivachcha", "My cousin is visiting us.", "Amakivachcham biznikiga keldi.", "family", "A2", "/ˈkʌzn/", "noun"),
    ("uncle", "amaki", "My uncle has a small shop.", "Amakimning kichik do'koni bor.", "family", "A1", "/ˈʌŋkl/", "noun"),
    ("aunt", "opaxola", "My aunt makes excellent bread.", "Opaxolam juda yaxshi non yopadi.", "family", "A1", "/ɑːnt/", "noun"),
    ("child", "bola", "The child is playing outside.", "Bola tashqarida o'ynayapti.", "family", "A1", "/tʃaɪld/", "noun"),
    ("wake", "uygonmoq", "I wake up at six every day.", "Men har kuni soat oltida turaman.", "daily-routines", "A1", "/weɪk/", "verb"),
    ("breakfast", "nonushta", "We have breakfast at seven.", "Biz yettida nonushta qilamiz.", "daily-routines", "A1", "/ˈbrekfəst/", "noun"),
    ("commute", "ishga qatnamoq", "She commutes by train.", "U poyezda ishga qatnaydi.", "daily-routines", "B1", "/kəˈmjuːt/", "verb"),
    ("lunch", "tushlik", "Lunch is at one o'clock.", "Tushlik soat birda.", "daily-routines", "A1", "/lʌntʃ/", "noun"),
    ("homework", "uy vazifasi", "I do my homework after dinner.", "Men kechki ovqatdan keyin uy vazifasini qilaman.", "daily-routines", "A1", "/ˈhəʊmwɜːk/", "noun"),
    ("dinner", "kechki ovqat", "Dinner is ready.", "Kechki ovqat tayyor.", "daily-routines", "A1", "/ˈdɪnə/", "noun"),
    ("sleep", "uxlamoq", "I sleep eight hours a night.", "Men kechasiga sakkiz soat uxlayman.", "daily-routines", "A1", "/sliːp/", "verb"),
    ("shower", "dush", "He takes a shower before breakfast.", "U nonushtadan oldin dush qabul qiladi.", "daily-routines", "A1", "/ˈʃaʊə/", "noun"),
    ("schedule", "jadval", "The schedule changes every week.", "Jadval har hafta o'zgaradi.", "daily-routines", "B1", "/ˈʃedjuːl/", "noun"),
    ("walk", "yurmoq", "We walk to school together.", "Biz birga maktabga yurib boramiz.", "daily-routines", "A1", "/wɔːk/", "verb"),
    ("bread", "non", "I buy fresh bread every morning.", "Men har ertalab yangi non olaman.", "food", "A1", "/bred/", "noun"),
    ("rice", "guruch", "Rice is cheap in this market.", "Bozorda guruch arzon.", "food", "A1", "/raɪs/", "noun"),
    ("vegetables", "sabzavotlar", "Vegetables are good for health.", "Sabzavotlar sog'liq uchun foydali.", "food", "A2", "/ˈvedʒtəblz/", "noun"),
    ("fruit", "meva", "Fruit is sold near the entrance.", "Meva kirish joyi yaqinida sotiladi.", "food", "A1", "/fruːt/", "noun"),
    ("milk", "sut", "A litre of milk, please.", "Bir litr sut, iltimos.", "food", "A1", "/mɪlk/", "noun"),
    ("cheese", "pishloq", "This cheese is expensive.", "Bu pishloq qimmat.", "food", "A2", "/tʃiːz/", "noun"),
    ("soup", "sho'rva", "The soup is too salty.", "Sho'rva juda sho'r.", "food", "A2", "/suːp/", "noun"),
    ("salad", "salat", "She ordered a green salad.", "U yashil salat buyurtma qildi.", "food", "A2", "/ˈsæləd/", "noun"),
    ("price", "narx", "The price includes delivery.", "Narx yetkazib berishni o'z ichiga oladi.", "food", "A2", "/praɪs/", "noun"),
    ("recipe", "retsept", "Can you send me the recipe?", "Retseptni menga yubora olasizmi?", "food", "A2", "/ˈresəpi/", "noun"),
    ("ticket", "chipta", "I bought a train ticket.", "Men poyezd chiptasi oldim.", "travel", "A1", "/ˈtɪkɪt/", "noun"),
    ("train", "poyezd", "The train leaves at eight.", "Poyezd soat sakkizda jo'naydi.", "travel", "A1", "/treɪn/", "noun"),
    ("station", "stansiya", "Meet me at the station.", "Stansiyada uchrashaylik.", "travel", "A1", "/ˈsteɪʃn/", "noun"),
    ("hotel", "mehmonxona", "We stayed in a quiet hotel.", "Biz tinch mehmonxonada qoldik.", "travel", "A1", "/həʊˈtel/", "noun"),
    ("luggage", "yuk", "My luggage is heavy.", "Yukim og'ir.", "travel", "B1", "/ˈlʌɡɪdʒ/", "noun"),
    ("platform", "platforma", "The train is on platform three.", "Poyezd uchinchi platformada.", "travel", "A2", "/ˈplætfɔːm/", "noun"),
    ("journey", "sayohat", "The journey took six hours.", "Sayohat olti soat davom etdi.", "travel", "B1", "/ˈdʒɜːni/", "noun"),
    ("map", "xarita", "This map shows the old town.", "Bu xaritada eski shahar ko'rsatilgan.", "travel", "A1", "/mæp/", "noun"),
    ("passport", "pasport", "Show your passport at the desk.", "Stolda pasportingizni ko'rsating.", "travel", "A2", "/ˈpɑːspɔːt/", "noun"),
    ("flight", "parvoz", "The flight was delayed.", "Parvoz kechiktirildi.", "travel", "A2", "/flaɪt/", "noun"),
    ("job", "ish", "She has a new job.", "Uning yangi ishi bor.", "work", "A2", "/dʒɒb/", "noun"),
    ("manager", "menejer", "The manager approved the plan.", "Menejer rejani tasdiqladi.", "work", "B1", "/ˈmænɪdʒə/", "noun"),
    ("colleague", "hamkasb", "My colleague sends the report.", "Hamkasbim hisobotni yuboradi.", "work", "B1", "/ˈkɒliːɡ/", "noun"),
    ("meeting", "yig'ilish", "The meeting starts at ten.", "Yig'ilish soat o'nda boshlanadi.", "work", "A2", "/ˈmiːtɪŋ/", "noun"),
    ("email", "elektron xat", "I sent an email this morning.", "Men ertalab elektron xat yubordim.", "work", "A2", "/ˈiːmeɪl/", "noun"),
    ("deadline", "muddat", "The deadline is on Friday.", "Muddat juma kuni.", "work", "B1", "/ˈdedlaɪn/", "noun"),
    ("salary", "maosh", "The salary is paid monthly.", "Maosh oyda bir marta to'lanadi.", "work", "B1", "/ˈsæləri/", "noun"),
    ("interview", "suhbat", "He has an interview tomorrow.", "U ertaga suhbatga boradi.", "work", "B1", "/ˈɪntəvjuː/", "noun"),
    ("skills", "ko'nikmalar", "The job needs communication skills.", "Ish muloqot ko'nikmalarini talab qiladi.", "work", "B1", "/skɪlz/", "noun"),
    ("project", "loyiha", "The project is nearly finished.", "Loyiha deyarli tugadi.", "work", "B1", "/ˈprɒdʒekt/", "noun"),
    ("lesson", "dars", "The lesson lasts forty minutes.", "Dars qirq daqiqa davom etadi.", "education", "A1", "/ˈlesn/", "noun"),
    ("notebook", "daftar", "Write the new words in your notebook.", "Yangi so'zlarni daftaringizga yozing.", "education", "A1", "/ˈnəʊtbʊk/", "noun"),
    ("exam", "imtihon", "The exam is in June.", "Imtihon iyun oyida.", "education", "A2", "/ɪɡˈzæm/", "noun"),
    ("library", "kutubxona", "The library opens at nine.", "Kutubxona soat to'qqizda ochiladi.", "education", "A2", "/ˈlaɪbrəri/", "noun"),
    ("course", "kurs", "This course has twelve units.", "Bu kursda o'n ikki bo'lim bor.", "education", "A2", "/kɔːs/", "noun"),
    ("study", "o'qimoq", "I study English every evening.", "Men har oqshom ingliz tilini o'qiyman.", "education", "A1", "/ˈstʌdi/", "verb"),
    ("question", "savol", "Ask a question if you are unsure.", "Ishonchingiz bo'lmasa, savol bering.", "education", "A1", "/ˈkwestʃən/", "noun"),
    ("answer", "javob", "Her answer was correct.", "Uning javobi to'g'ri edi.", "education", "A1", "/ˈɑːnsə/", "noun"),
    ("dictionary", "lug'at", "Look up the word in a dictionary.", "So'zni lug'atdan qidirib toping.", "education", "A2", "/ˈdɪkʃənri/", "noun"),
    ("grade", "baho", "He got a good grade.", "U yaxshi baho oldi.", "education", "A2", "/ɡreɪd/", "noun"),
    ("news", "yangiliklar", "The news is on at seven.", "Yangiliklar soat yettida.", "media", "A2", "/njuːz/", "noun"),
    ("article", "maqola", "I read an interesting article.", "Men qiziqarli maqola o'qidim.", "media", "B1", "/ˈɑːtɪkl/", "noun"),
    ("film", "film", "The film starts at eight.", "Film soat sakkizda boshlanadi.", "media", "A1", "/fɪlm/", "noun"),
    ("review", "sharh", "The review was fair.", "Sharh adolatli edi.", "media", "B2", "/rɪˈvjuː/", "noun"),
    ("headline", "sarlavha", "The headline caught my eye.", "Sarlavha e'tiborimni tortdi.", "media", "B2", "/ˈhedlaɪn/", "noun"),
    ("magazine", "jurnal", "This magazine is published monthly.", "Bu jurnal oyda bir marta chop etiladi.", "media", "B1", "/ˌmæɡəˈziːn/", "noun"),
    ("podcast", "podkast", "I listen to a podcast on the train.", "Men poyezdda podkast tinglayman.", "media", "B1", "/ˈpɒdkɑːst/", "noun"),
    ("photographer", "fotograf", "The photographer took a portrait.", "Fotograf portret oldi.", "media", "B1", "/fəˈtɒɡrəfə/", "noun"),
    ("audience", "tomoshabinlar", "The audience enjoyed the show.", "Tomoshabinlar tomoshadan zavq oldi.", "media", "B2", "/ˈɔːdiəns/", "noun"),
    ("broadcast", "eshittirish", "The broadcast reached many homes.", "Eshittirish ko'p uylarga yetdi.", "media", "B2", "/ˈbrɔːdkɑːst/", "noun"),
    ("happy", "baxtli", "She is happy with the result.", "U natijadan baxtli.", "emotions", "A1", "/ˈhæpi/", "adjective"),
    ("nervous", "asabiy", "I feel nervous before exams.", "Imtihon oldidan asabiylashaman.", "emotions", "A2", "/ˈnɜːvəs/", "adjective"),
    ("excited", "hayajonli", "The children are excited about the trip.", "Bolalar sayohatdan hayajonlanishmoqda.", "emotions", "A2", "/ɪkˈsaɪtɪd/", "adjective"),
    ("worried", "tashvishli", "He is worried about his father.", "U otasi haqida tashvishlanadi.", "emotions", "A2", "/ˈwʌrid/", "adjective"),
    ("calm", "tinch", "The sea was calm.", "Dengiz tinch edi.", "emotions", "B1", "/kɑːm/", "adjective"),
    ("proud", "faxrli", "We are proud of our team.", "Biz jamoamiz bilan faxrlanamiz.", "emotions", "B1", "/praʊd/", "adjective"),
    ("disappointed", "hafsalasi pir bo'lgan", "He was disappointed by the news.", "U yangilikdan hafsalasi pir bo'ldi.", "emotions", "B2", "/ˌdɪsəˈpɔɪntɪd/", "adjective"),
    ("grateful", "minnatdor", "I am grateful for your support.", "Yordamingiz uchun minnatdorman.", "emotions", "B2", "/ˈɡreɪtfl/", "adjective"),
    ("confident", "ishonchli", "She feels confident about the presentation.", "U taqdimotga ishonchi komil.", "emotions", "B2", "/ˈkɒnfɪdənt/", "adjective"),
    ("relieved", "yengil tortgan", "We were relieved to hear the good news.", "Yaxshi xabarni eshitib yengil tortdik.", "emotions", "B2", "/rɪˈliːvd/", "adjective"),
    ("regardless", "qaramay", "Regardless of the cost, we continued.", "Xarajatga qaramay, biz davom etdik.", "advanced-phrases", "C1", "/rɪˈɡɑːdləs/", "adverb"),
    ("however", "biroq", "However, the plan was risky.", "Biroq, reja xavfli edi.", "advanced-phrases", "B2", "/haʊˈevə/", "adverb"),
    ("therefore", "shuning uchun", "Therefore, we changed our approach.", "Shuning uchun yondashuvimizni o'zgartirdik.", "advanced-phrases", "B2", "/ˈðeəfɔː/", "adverb"),
    ("nevertheless", "shunga qaramay", "It rained; nevertheless, we went out.", "Yomg'ir yog'di; shunga qaramay, chiqdik.", "advanced-phrases", "C1", "/ˌnevəðəˈles/", "adverb"),
    ("in addition", "bundan tashqari", "In addition, the service is fast.", "Bundan tashqari, xizmat tez.", "advanced-phrases", "B2", "/ɪn əˈdɪʃn/", "phrase"),
    ("as a result", "natijada", "As a result, sales increased.", "Natijada savdo oshdi.", "advanced-phrases", "B2", "/əz ə rɪˈzʌlt/", "phrase"),
    ("on the other hand", "boshqa tomondan", "On the other hand, the plan is costly.", "Boshqa tomondan, reja qimmat.", "advanced-phrases", "B2", "/ɒn ðə ˈʌðə hænd/", "phrase"),
    ("consequently", "shuning uchun", "Consequently, the policy changed.", "Shuning uchun siyosat o'zgardi.", "advanced-phrases", "C1", "/ˈkɒnsɪkwəntli/", "adverb"),
    ("despite", "qaramay", "Despite the delay, we arrived on time.", "Kechikishga qaramay, o'z vaqtida yetib keldik.", "advanced-phrases", "C1", "/dɪˈspaɪt/", "preposition"),
    ("in contrast", "farqli o'laroq", "In contrast, the second plan is cheaper.", "Farqli o'laroq, ikkinchi reja arzonroq.", "advanced-phrases", "C1", "/ɪn ˈkɒntrɑːst/", "phrase"),
]

VOCAB_WORDS = [
    _word("%s-%02d" % (category, index), word, translation, example, example_translation, category, level, pronunciation, part_of_speech)
    for index, (word, translation, example, example_translation, category, level, pronunciation, part_of_speech) in enumerate(_WORD_ROWS, start=1)
]


# ---------------------------------------------------------------------------
# Reading passages, listening scripts and free-response prompts
# ---------------------------------------------------------------------------

def _q(q_id, prompt, prompt_uz, options, answer):
    return {"id": q_id, "prompt": prompt, "prompt_uz": prompt_uz, "options": _options(options), "answer": answer}


def _passage(passage_id, level, title, title_uz, text, questions):
    return {"id": passage_id, "level": level, "title": title, "title_uz": title_uz, "text": text, "word_count": len(text.split()), "questions": questions}


def _script(script_id, level, title, title_uz, transcript, questions):
    return {"id": script_id, "level": level, "title": title, "title_uz": title_uz, "transcript": transcript, "tts_text": transcript, "word_count": len(transcript.split()), "questions": questions}


READING_PASSAGES = [
    _passage("p01", "A1", "My School Day", "Mening maktab kunim",
        "My name is Ali. I get up at seven o'clock every morning. I have breakfast with my family and then I brush my teeth. I go to school at eight. My first lesson is English. I like it because my teacher is funny. At one o'clock I have lunch with my friends. In the afternoon I have maths and history. I get home at five and do my homework. After dinner, I read a book for twenty minutes. I go to bed at ten.",
        [_q("p01-q1", "What time does Ali go to school?", "Ali maktabga soat nechada boradi?", [("at seven", "At seven"), ("at eight", "At eight"), ("at nine", "At nine"), ("at six", "At six")], "at eight"),
         _q("p01-q2", "What does Ali do after dinner?", "Ali kechki ovqatdan keyin nima qiladi?", [("reads a book", "Reads a book"), ("plays football", "Plays football"), ("watches TV", "Watches TV"), ("cooks", "Cooks")], "reads a book")]),
    _passage("p02", "A2", "A Trip to the Coast", "Sohilga sayohat",
        "Last summer my family travelled to the coast by train. We left early in the morning and arrived at noon. The children collected shells on the beach while my parents unpacked the car. After lunch we swam in the sea and played ball. In the evening we walked along the promenade and ate ice cream. The next day it rained, so we visited a small museum. We returned home on Sunday tired but happy.",
        [_q("p02-q1", "How did the family travel to the coast?", "Oila sohilga qanday borgan?", [("by train", "By train"), ("by plane", "By plane"), ("by bus", "By bus"), ("by car", "By car")], "by train"),
         _q("p02-q2", "Why did they visit a museum?", "Nega ular muzeyga bordilar?", [("because it rained", "Because it rained"), ("because it was free", "Because it was free"), ("because the beach was closed", "Because the beach was closed"), ("because they were bored", "Because they were bored")], "because it rained")]),
    _passage("p03", "A2", "A Hotel Booking Email", "Mehmonxona bronlash xati",
        "Dear Sir/Madam, I would like to book a room for two nights, from 12 May to 14 May. I am travelling with my wife, so I need a double room. Could you please tell me the price of breakfast? Also, is there a train station near the hotel? I will arrive in the evening, around seven o'clock. Could you send the confirmation by email? Thank you for your help. Yours faithfully, Aziz Karimov",
        [_q("p03-q1", "How many nights does the guest want to stay?", "Mehmon necha kech qolmoqchi?", [("one", "One"), ("two", "Two"), ("three", "Three"), ("four", "Four")], "two"),
         _q("p03-q2", "What kind of room does the guest need?", "Mehmon qanday xona kerak?", [("a single room", "A single room"), ("a double room", "A double room"), ("a family suite", "A family suite"), ("a dormitory", "A dormitory")], "a double room")]),
    _passage("p04", "B1", "A Job Advertisement", "Ish e'oni",
        "We are looking for a customer support assistant to join our team in Tashkent. The successful candidate will answer emails, prepare short reports and help colleagues with daily tasks. Essential requirements are good communication skills and a confident level of English. Experience in an office is desirable but not necessary. Applicants should send a CV and a short cover letter before 20 June. We offer training, a friendly team and a clear path to promotion.",
        [_q("p04-q1", "Which skill is required for the job?", "Ish uchun qaysi ko'nikma talab qilinadi?", [("communication", "Communication"), ("cooking", "Cooking"), ("sailing", "Sailing"), ("gardening", "Gardening")], "communication"),
         _q("p04-q2", "What should applicants send with their CV?", "Arizachilar CV bilan birga nima yuborishlari kerak?", [("a short cover letter", "A short cover letter"), ("a photo album", "A photo album"), ("a map", "A map"), ("a recipe", "A recipe")], "a short cover letter")]),
    _passage("p05", "B1", "A City Library", "Shahar kutubxonasi",
        "The city library opens at nine in the morning and closes at eight in the evening. It has books, newspapers and three computer rooms. Members can borrow up to five books for two weeks. Every Tuesday evening the library hosts reading clubs where people discuss a chosen novel. Last month the club discussed a book about travel and strong friendships. The library also offers free classes for children on Saturday mornings.",
        [_q("p05-q1", "What does the library offer in the evening?", "Kutubxona oqshomda nima taklif qiladi?", [("reading clubs", "Reading clubs"), ("free meals", "Free meals"), ("sports classes", "Sports classes"), ("travel tickets", "Travel tickets")], "reading clubs"),
         _q("p05-q2", "How many books can a member borrow?", "A'zo nechta kitob ololadi?", [("two", "Two"), ("three", "Three"), ("five", "Five"), ("ten", "Ten")], "five")]),
    _passage("p06", "B2", "A Film Review", "Film sharhi",
        "The new film follows a young teacher who moves to a small village. The story is moving without becoming sentimental, and the acting is excellent throughout. The photography shows the countryside beautifully, especially in the early morning scenes. The first hour moves quickly, but the ending feels predictable and slightly rushed. Even so, the film offers a thoughtful view of patience and community. I would recommend it to viewers who enjoy realistic drama.",
        [_q("p06-q1", "What does the reviewer praise in the film?", "Sharh muallifi filmda nimani maqtaydi?", [("the acting", "The acting"), ("the length", "The length"), ("the ticket price", "The ticket price"), ("the soundtrack only", "The soundtrack only")], "the acting"),
         _q("p06-q2", "What is the main criticism?", "Asosiy tanqid nima?", [("the predictable ending", "The predictable ending"), ("the quiet village", "The quiet village"), ("the young teacher", "The young teacher"), ("the morning scenes", "The morning scenes")], "the predictable ending")]),
    _passage("p07", "B2", "A Letter About School Uniforms", "Maktab formalari haqida xat",
        "Several parents have written to the newspaper about school uniforms. Some argue that uniforms create equality and help students focus on learning. Others believe that they limit personal expression and cost families too much money. In my view, schools should allow a choice: a simple uniform with the option of comfortable trousers or a skirt. This compromise keeps a sense of community while respecting individual preferences. The school council will discuss the proposal next month.",
        [_q("p07-q1", "What does the writer recommend about school uniforms?", "Muallif maktab formalari haqida nima tavsiya qiladi?", [("allowing choice", "Allowing choice"), ("banning all uniforms", "Banning all uniforms"), ("making them free", "Making them free"), ("ending school", "Ending school")], "allowing choice"),
         _q("p07-q2", "When will the council discuss the proposal?", "Kengash taklifni qachon muhokama qiladi?", [("next month", "Next month"), ("today", "Today"), ("next year", "Next year"), ("last week", "Last week")], "next month")]),
    _passage("p08", "B2", "A Letter to the Editor", "Muharrirga xat",
        "I am writing to comment on last week's article about city traffic. The writer suggested that more roads would solve the problem. I agree that congestion is serious, but building roads alone rarely works. The city should invest in reliable buses and safe cycle lanes. In addition, employers could allow staff to work from home two days a week. These measures would reduce the number of cars without expensive construction.",
        [_q("p08-q1", "What does the writer disagree with?", "Muallif nimaga qo'shilmaydi?", [("building more roads as the only solution", "Building more roads as the only solution"), ("better buses", "Better buses"), ("cycle lanes", "Cycle lanes"), ("working from home", "Working from home")], "building more roads as the only solution"),
         _q("p08-q2", "Which measure would reduce car numbers?", "Qaysi chora mashinalar sonini kamaytiradi?", [("working from home", "Working from home"), ("more car parks", "More car parks"), ("longer roads", "Longer roads"), ("cheaper fuel", "Cheaper fuel")], "working from home")]),
    _passage("p09", "C1", "The Future of Work", "Ishning kelajagi",
        "A recent report argues that automation will remove many routine tasks, but it also acknowledges that new roles will appear. Admittedly, the transition will be difficult for workers in traditional industries. However, the evidence suggests that investment in training produces long-term benefits. Companies that retrain their staff tend to report higher productivity and greater loyalty. The report concludes that governments should support lifelong learning rather than protect outdated jobs. Critics reply that such policies place too much responsibility on individuals.",
        [_q("p09-q1", "What is the writer's main conclusion about the policy?", "Muallif siyosat bo'yicha asosiy xulosasi nima?", [("long-term benefit", "Long-term benefit"), ("immediate failure", "Immediate failure"), ("no change", "No change"), ("higher costs only", "Higher costs only")], "long-term benefit"),
         _q("p09-q2", "What is the critics' response?", "Tanqidchilarning javobi nima?", [("it puts too much responsibility on individuals", "It puts too much responsibility on individuals"), ("it costs nothing", "It costs nothing"), ("it ends automation", "It ends automation"), ("it is too popular", "It is too popular")], "it puts too much responsibility on individuals")]),
    _passage("p10", "C1", "A Museum Exhibition", "Muzey ko'rgazmasi",
        "The city museum has opened a new exhibition of local history. It brings together photographs, letters and household objects collected from families across the region. The first room shows daily life a century ago, while the second focuses on trade routes and the growth of the railway. A short audio guide explains each section clearly. On the final wall, visitors can record their own memories for the museum archive. The curator hopes the exhibition will encourage younger residents to explore their heritage.",
        [_q("p10-q1", "What is the main idea of the museum passage?", "Muzey haqidagi matnning asosiy g'oyasi nima?", [("a new exhibition of local history", "A new exhibition of local history"), ("a ticket price increase", "A ticket price increase"), ("a closed building", "A closed building"), ("a sports competition", "A sports competition")], "a new exhibition of local history"),
         _q("p10-q2", "What can visitors do on the final wall?", "Mehmonlar oxirgi devorda nima qila oladi?", [("record their memories", "Record their memories"), ("buy old objects", "Buy old objects"), ("change the audio guide", "Change the audio guide"), ("close the exhibition", "Close the exhibition")], "record their memories")]),
]

LISTENING_SCRIPTS = [
    _script("s01", "A1", "A Short Introduction", "Qisqa tanishtiruv",
        "Hello. My name is Emma and I am from Tashkent. I am seventeen years old. I study at a language school near my home. I like reading and listening to music. My favourite day is Saturday because I have free time. Nice to meet you.",
        [_q("s01-q1", "Where is the speaker from?", "Ma'ruzachi qayerdan?", [("Tashkent", "Tashkent"), ("London", "London"), ("Bukhara", "Bukhara"), ("Paris", "Paris")], "Tashkent"),
         _q("s01-q2", "Where does she study?", "U qayerda o'qiydi?", [("at a language school", "At a language school"), ("at a university", "At a university"), ("at home", "At home"), ("at a sports club", "At a sports club")], "at a language school")]),
    _script("s02", "A1", "At the Breakfast Table", "Nonushta dasturxonida",
        "Good morning. Today my mother makes tea and bread for breakfast. My father reads the news at the table. My sister drinks milk and eats an apple. I take my school bag and leave at seven thirty. We all say goodbye at the door.",
        [_q("s02-q1", "What does the father do at the table?", "Ota stolda nima qiladi?", [("reads the news", "Reads the news"), ("cooks breakfast", "Cooks breakfast"), ("washes the car", "Washes the car"), ("writes a letter", "Writes a letter")], "reads the news"),
         _q("s02-q2", "What time does the speaker leave?", "Ma'ruzachi soat nechada chiqadi?", [("seven thirty", "Seven thirty"), ("eight thirty", "Eight thirty"), ("six", "Six"), ("nine", "Nine")], "seven thirty")]),
    _script("s03", "A2", "A Recipe Conversation", "Retsept haqida suhbat",
        "First, add the onions and a little oil to the pan. Cook them for five minutes. Then add two cups of flour and mix everything slowly. After that, pour in a glass of water and add some salt. Cook it for another ten minutes. Finally, put the soup into bowls and enjoy it with bread.",
        [_q("s03-q1", "What does the cook add first?", "Oshpaz avval nima qo'shadi?", [("onions and oil", "Onions and oil"), ("flour", "Flour"), ("eggs", "Eggs"), ("milk", "Milk")], "onions and oil"),
         _q("s03-q2", "How much flour is needed?", "Qancha un kerak?", [("two cups", "Two cups"), ("one cup", "One cup"), ("three cups", "Three cups"), ("a spoon", "A spoon")], "two cups")]),
    _script("s04", "A2", "Checking In", "Ro'yxatdan o'tish",
        "Good evening. I have a reservation under the name Karimov. Here is my passport. Thank you. Is breakfast included in the room price? Yes, it is served from seven until ten. What time is check-out? At twelve o'clock. Could I have a quiet room, please? Of course. Here is your key. Enjoy your stay.",
        [_q("s04-q1", "What is included in the room price?", "Xona narxiga nima kiritilgan?", [("breakfast", "Breakfast"), ("a car", "A car"), ("a theatre ticket", "A theatre ticket"), ("lunch", "Lunch")], "breakfast"),
         _q("s04-q2", "What time is check-out?", "Chiqish vaqti qachon?", [("twelve o'clock", "Twelve o'clock"), ("ten o'clock", "Ten o'clock"), ("seven o'clock", "Seven o'clock"), ("two o'clock", "Two o'clock")], "twelve o'clock")]),
    _script("s05", "A2", "A Train Announcement", "Poyezd e'loni",
        "Attention please. The train to Samarkand is now arriving at platform three. Passengers should have their tickets ready. The train leaves at eight fifteen. Do not stand too close to the edge. Thank you for your cooperation.",
        [_q("s05-q1", "Which platform is the train on?", "Poyezd qaysi platformada?", [("three", "Three"), ("one", "One"), ("five", "Five"), ("eight", "Eight")], "three"),
         _q("s05-q2", "What time does the train leave?", "Poyezd soat nechada jo'naydi?", [("eight fifteen", "Eight fifteen"), ("seven fifteen", "Seven fifteen"), ("nine", "Nine"), ("six thirty", "Six thirty")], "eight fifteen")]),
    _script("s06", "B1", "A Conversation About Hobbies", "Hobbi haqida suhbat",
        "I go swimming twice a week because it helps me relax. I started when I was at school and I have been swimming for six years now. What about you? I prefer reading at home. I have never liked cooking, but I enjoy visiting museums at weekends. So do I. Last month we went to an exhibition together.",
        [_q("s06-q1", "How often does the woman swim?", "Ayol haftada necha marta suzadi?", [("twice a week", "Twice a week"), ("once a month", "Once a month"), ("every day", "Every day"), ("twice a year", "Twice a year")], "twice a week"),
         _q("s06-q2", "Does the man enjoy cooking?", "Erkak ovqat qilishni yoqtiradimi?", [("no, he does not", "No, he does not"), ("yes, he does", "Yes, he does"), ("he cooks every day", "He cooks every day"), ("he never eats", "He never eats")], "no, he does not")]),
    _script("s07", "B1", "A Meeting Agenda", "Yig'ilish kun tartibi",
        "Let us start. Today we have three points. First, the budget for the new project. Second, the delivery dates. Third, who will write the final report. Please keep your comments short. We have thirty minutes and we need a decision by the end. Aziz, would you like to begin with the budget?",
        [_q("s07-q1", "How many points are on the agenda?", "Kun tartibida necha nuqta bor?", [("three", "Three"), ("two", "Two"), ("four", "Four"), ("five", "Five")], "three"),
         _q("s07-q2", "How long is the meeting?", "Yig'ilish qancha davom etadi?", [("thirty minutes", "Thirty minutes"), ("one hour", "One hour"), ("ten minutes", "Ten minutes"), ("two hours", "Two hours")], "thirty minutes")]),
    _script("s08", "B2", "A Debate Clip", "Bahs yozuvi",
        "The proposal is too expensive, and the council has not explained how it will be paid for. On the other hand, the current system fails many families, so doing nothing is not responsible either. It may be true that the first year will be difficult, but a careful plan could reduce the cost. I am not saying the plan is perfect; I am saying we should test it before rejecting it completely.",
        [_q("s08-q1", "What is the main concern in the debate?", "Bahsdagi asosiy tashvish nima?", [("cost", "Cost"), ("weather", "Weather"), ("music", "Music"), ("sport", "Sport")], "cost"),
         _q("s08-q2", "Does the second speaker reject the proposal completely?", "Ikkinchi so'zlovchi taklifni butunlay rad etadimi?", [("no, he suggests testing it", "No, he suggests testing it"), ("yes, completely", "Yes, completely"), ("he supports it fully", "He supports it fully"), ("he says nothing", "He says nothing")], "no, he suggests testing it")]),
    _script("s09", "C1", "A Negotiation Meeting", "Muzokara yig'ilishi",
        "Thank you for coming. We are interested in a long partnership, but the price is higher than our budget. Could you offer a better rate? If you lower the price by five percent, we will sign the contract today. That is possible, provided that delivery is included and the payment terms stay the same. Agreed. Let us summarise the final figures.",
        [_q("s09-q1", "What does the buyer ask for?", "Xaridor nima so'raydi?", [("a lower price", "A lower price"), ("a longer holiday", "A longer holiday"), ("new offices", "New offices"), ("free training", "Free training")], "a lower price"),
         _q("s09-q2", "What condition does the seller add?", "Sotuvchi qanday shart qo'shadi?", [("delivery is included", "Delivery is included"), ("payment is early", "Payment is early"), ("the contract is shorter", "The contract is shorter"), ("the price rises", "The price rises")], "delivery is included")]),
    _script("s10", "C1", "A Presentation Opening", "Taqdimot boshlanishi",
        "Good morning, everyone. Today I will outline three points. First, the results of the last survey. Second, what those results mean for our customers. Third, the steps we recommend for the next quarter. I will keep the first part short so we have time for questions at the end. Let us begin with the survey.",
        [_q("s10-q1", "How many points will the speaker outline?", "Ma'ruzachi necha nuqtani bayon qiladi?", [("three", "Three"), ("two", "Two"), ("four", "Four"), ("five", "Five")], "three"),
         _q("s10-q2", "When will there be time for questions?", "Savollar uchun vaqt qachon bo'ladi?", [("at the end", "At the end"), ("at the start", "At the start"), ("after lunch", "After lunch"), ("never", "Never")], "at the end")]),
]

WRITING_PROMPTS = [
    {"id": "wp01", "level": "A1", "prompt": "Write five sentences about your family.", "prompt_uz": "Oilangiz haqida besh gap yozing.", "model_answer": "There are four people in my family. My father is a driver. My mother is a nurse. My sister is a student. We live in Tashkent.", "checklist": ["States the number of people", "Describes at least two members", "Uses correct He/She forms"], "guidance_uz": "Avval oila a'zolari sonini yozing, keyin har birini alohida tasvirlang."},
    {"id": "wp02", "level": "A1", "prompt": "Write a short note about your daily routine.", "prompt_uz": "Kundalik tartibingiz haqida qisqa xabar yozing.", "model_answer": "I get up at six. I have breakfast at seven and go to school at eight. I do my homework in the afternoon.", "checklist": ["Uses present simple", "Includes times", "Has at least four sentences"], "guidance_uz": "Vaqt iboralarini ishlatib, harakatlaringizni tartib bilan yozing."},
    {"id": "wp03", "level": "A2", "prompt": "Write a shopping list with quantities and a total price.", "prompt_uz": "Miqdorlar va umumiy narx bilan xarid ro'yxati yozing.", "model_answer": "I need one litre of milk, two loaves of bread, a kilo of apples and a packet of rice. The total price is eighteen dollars.", "checklist": ["Lists at least four items", "Includes quantities", "Includes a total"], "guidance_uz": "Har bir mahsulot oldiga miqdor iborasini qo'yishni unutmang."},
    {"id": "wp04", "level": "A2", "prompt": "Write six sentences about your last weekend.", "prompt_uz": "O'tgan dam olish kunlaringiz haqida olti gap yozing.", "model_answer": "Last Saturday I visited my grandparents. We had lunch together. In the afternoon I went to the park. On Sunday I studied English and watched a film.", "checklist": ["Uses past tense verbs", "Gives times or days", "Includes a negative sentence"], "guidance_uz": "Barcha harakatlar tugaganligi uchun o'tgan zamonda yozing."},
    {"id": "wp05", "level": "B1", "prompt": "Write a formal email asking about a training course.", "prompt_uz": "O'quv kursi haqida ma'lumot so'rab rasmiy xat yozing.", "model_answer": "Dear Sir/Madam, I am writing to ask about the training course in September. Could you please send the dates, the price and information about the certificate? Thank you for your help. Yours faithfully, Aziz Karimov", "checklist": ["Formal greeting and closing", "States the purpose", "Asks at least two questions"], "guidance_uz": "Rasmiy salomlashish va xat oxiridagi imzo shakliga e'tibor bering."},
    {"id": "wp06", "level": "B1", "prompt": "Write a review of a book you have enjoyed.", "prompt_uz": "Yoqtirgan kitobingiz haqida sharh yozing.", "model_answer": "I recently read a novel about a family in a small town. The characters are believable and the language is simple but beautiful. The middle part is slightly slow, but the ending is strong. I would recommend it to anyone who enjoys realistic stories.", "checklist": ["Brief description", "One strength and one weakness", "Clear recommendation"], "guidance_uz": "Faqat hikoyani qayta aytmay, o'z bahoingizni qo'shing."},
    {"id": "wp07", "level": "B2", "prompt": "Write a 120-word opinion paragraph about online learning.", "prompt_uz": "Onlayn ta'lim haqida 120 so'zlik fikr parchasi yozing.", "model_answer": "In my view, online learning works best when it supports classroom teaching. One reason is that students can review lessons at their own pace. Moreover, recorded classes help people who miss a session. However, online study requires self-discipline. Therefore, schools should offer a balanced approach.", "checklist": ["Clear opinion", "Two reasons", "Concluding sentence"], "guidance_uz": "Fikringizni birinchi gapda ayting, keyin ikki sabab keltiring."},
    {"id": "wp08", "level": "B2", "prompt": "Write a letter to a local newspaper about public transport.", "prompt_uz": "Jamoat transporti haqida mahalliy gazetaga xat yozing.", "model_answer": "I am writing to comment on the recent article about city buses. I agree that the service is slow, but adding more cars is not the answer. The city should create dedicated bus lanes and publish a reliable timetable. These changes would help thousands of passengers.", "checklist": ["Refers to the article", "States a clear view", "Suggests a practical solution"], "guidance_uz": "Xatda muammo, fikr va amaliy yechim bo'lishi kerak."},
    {"id": "wp09", "level": "C1", "prompt": "Write a persuasive letter asking your council to improve a public park.", "prompt_uz": "Hokimiyatdan jamoat bog'ini yaxshilashni so'rab ishontirish xati yozing.", "model_answer": "Dear Sir/Madam, I am writing to urge the council to renew the equipment in our local park. The evidence indicates that safe play areas encourage children to exercise. Last year two old machines were closed for repairs. A modest investment would benefit many families. I would appreciate a response by the end of the month.", "checklist": ["Purpose in first sentence", "Evidence included", "Specific request at the end"], "guidance_uz": "Dalil keltirish va aniq talab xatni ishontiruvchan qiladi."},
    {"id": "wp10", "level": "C1", "prompt": "Write a 150-word essay on the value of lifelong learning.", "prompt_uz": "Umrbod ta'lim qadri haqida 150 so'zlik insho yozing.", "model_answer": "Lifelong learning is no longer an optional extra; it is a practical necessity. Admittedly, studying alongside work requires time and discipline. Nevertheless, the evidence suggests that regular training improves both confidence and employability. Employers benefit because staff adapt more easily to new tools. Governments should therefore support affordable courses. In contrast, policies that protect outdated roles leave workers unprepared. The most effective approach combines personal responsibility with public investment.", "checklist": ["Clear thesis", "Concession and counter-argument", "Precise linking phrases"], "guidance_uz": "Qarshi fikrni tan olib, keyin o'z dalilingiz bilan javob bering."},
]

SPEAKING_PROMPTS = [
    {"id": "sp01", "level": "A1", "prompt": "Introduce yourself: name, country and one interest.", "prompt_uz": "O'zingizni tanishtiring: ism, mamlakat va bitta qiziqish.", "model_answer": "Hi, I am Anvar and I am from Uzbekistan. I study English and I like football.", "checklist": ["Says their name", "Says where they are from", "Adds one interest"], "guidance_uz": "Sekin gapiring va har bir gapni to'liq tugating."},
    {"id": "sp02", "level": "A1", "prompt": "Describe your family in four sentences.", "prompt_uz": "Oilangizni to'rt gap bilan tasvirlang.", "model_answer": "There are four people in my family. My father works in a bank. My mother is a teacher. I have one sister.", "checklist": ["Mentions family size", "Describes two people", "Uses clear pronunciation"], "guidance_uz": "He/She shakllariga e'tibor bering."},
    {"id": "sp03", "level": "A2", "prompt": "Ask for directions to the nearest station.", "prompt_uz": "Eng yaqin stansiyaga yo'l so'rang.", "model_answer": "Excuse me, how can I get to the station? Is it far from here? Thank you.", "checklist": ["Uses a polite opening", "Asks a clear question", "Thanks the speaker"], "guidance_uz": "Savol oxirida ohangni biroz ko'taring."},
    {"id": "sp04", "level": "A2", "prompt": "Describe three things you did yesterday.", "prompt_uz": "Kecha qilgan uch ishingizni ayting.", "model_answer": "Yesterday I got up at seven, went to the market and visited my grandmother in the evening.", "checklist": ["Uses past tense verbs", "Gives three actions", "Uses a time expression"], "guidance_uz": "Harakatlarni vaqt tartibi bilan ayting."},
    {"id": "sp05", "level": "B1", "prompt": "Talk about an experience you have never had but would like to try.", "prompt_uz": "Hech qachon qilmagan, ammo sinab ko'rishni xohlagan ishingiz haqida gapiring.", "model_answer": "I have never flown in a hot air balloon, but I would love to try it. I think the views would be amazing.", "checklist": ["Uses Present Perfect", "Gives a reason", "Speaks for 30 seconds"], "guidance_uz": "have never bilan boshlab, sababni because yoki I think bilan qo'shing."},
    {"id": "sp06", "level": "B1", "prompt": "Discuss your plans for the next holiday.", "prompt_uz": "Kelasi ta'til rejalaringizni muhokama qiling.", "model_answer": "I am going to visit my cousin in Samarkand. We are going to spend three days there and visit the old city.", "checklist": ["Uses going to", "Includes a place", "Includes a duration"], "guidance_uz": "Rejani aniq qiling: qayerga, qachon, qancha vaqt."},
    {"id": "sp07", "level": "B2", "prompt": "Give your opinion about homework and support it with two reasons.", "prompt_uz": "Uy vazifasi haqida fikr bildirib, ikki sabab keltiring.", "model_answer": "In my view, homework is useful if it is short. It gives students extra practice, and it helps parents see what children are learning. However, too much homework leaves no time for reading.", "checklist": ["States an opinion", "Gives two reasons", "Adds a balanced comment"], "guidance_uz": "Fikrni In my view bilan boshlang va dalillar bilan mustahkamlang."},
    {"id": "sp08", "level": "B2", "prompt": "Agree politely with a partner, then add a different point.", "prompt_uz": "Hamkor bilan xushmuomala rozilashib, keyin boshqa fikr qo'shing.", "model_answer": "I agree that the plan is useful. I see your point, but we should also consider the cost.", "checklist": ["Uses an agreement phrase", "Disagrees politely", "Adds a new idea"], "guidance_uz": "I see your point, but iborasi muloqotni xushmuomala qiladi."},
    {"id": "sp09", "level": "C1", "prompt": "Give a one-minute presentation with an outline, two points and a conclusion.", "prompt_uz": "Reja, ikki nuqta va xulosa bilan bir daqiqaliq taqdimot bering.", "model_answer": "Today I will outline two results. First, costs fell by ten percent. Second, delivery time improved. To summarise, the project is on schedule.", "checklist": ["Announces the structure", "Presents two points", "Uses a concluding phrase"], "guidance_uz": "Taqdimot boshida tinglovchiga rejani e'lon qiling."},
    {"id": "sp10", "level": "C1", "prompt": "Respond to a formal question with a hedged opinion.", "prompt_uz": "Rasmiy savolga ehtiyotkor fikr bilan javob bering.", "model_answer": "It could be argued that the policy is effective, although the long-term results are not yet clear. I would not go so far as to say it has failed.", "checklist": ["Uses hedging language", "Gives a balanced view", "Uses formal vocabulary"], "guidance_uz": "may, might, could va although bilan fikrni yumshating."},
]

# ---------------------------------------------------------------------------
# IELTS and CEFR exam sections
# ---------------------------------------------------------------------------

IELTS_SECTIONS = [
    {"id": "ielts-listening", "title": "Listening", "title_uz": "Tinglash", "description": "Short recorded conversations, announcements and monologues with objective questions.", "description_uz": "Qisqa yozilgan suhbatlar, e'lonlar va monologlar hamda ob'ektiv savollar.", "tasks": [
        {"prompt": "Listen to a conversation about hobbies and answer the questions.", "prompt_uz": "Hobbi haqidagi suhbatni tinglab, savollarga javob bering.", "exercise_id": "ex-b1-experience-u2-l1-1"},
        {"prompt": "Listen to a debate extract and identify the speakers' positions.", "prompt_uz": "Bahs parchasini tinglab, so'zlovchilarning pozitsiyasini aniqlang.", "exercise_id": "ex-b2-opinions-u2-l2-1"},
        {"prompt": "Listen to a negotiation and identify the agreed condition.", "prompt_uz": "Muzokarani tinglab, kelishilgan shartni aniqlang.", "exercise_id": "ex-c1-professional-u1-l1-2"},
    ]},
    {"id": "ielts-reading", "title": "Reading", "title_uz": "O'qish", "description": "Original texts of increasing complexity with scanning and inference questions.", "description_uz": "Murakkabligi ortib boradigan asl matnlar va ma'lumot izlash savollari.", "tasks": [
        {"prompt": "Read a job advertisement and find the essential requirements.", "prompt_uz": "Ish e'lonini o'qib, asosiy talablarni toping.", "exercise_id": "ex-b1-work-u1-l2-1"},
        {"prompt": "Read a film review and identify the reviewer's judgement.", "prompt_uz": "Film sharhini o'qib, muallif bahosini aniqlang.", "exercise_id": "ex-b2-culture-u1-l1-1"},
        {"prompt": "Read an opinion article and evaluate the writer's conclusion.", "prompt_uz": "Fikr maqolasini o'qib, muallif xulosasini baholang.", "exercise_id": "ex-c1-fluency-u1-l2-1"},
    ]},
    {"id": "ielts-writing-task-1", "title": "Writing Task 1", "title_uz": "Yozish 1-vazifa", "description": "A short formal letter or email: purpose, details and polite request.", "description_uz": "Qisqa rasmiy xat yoki elektron xat: maqsad, tafsilot va xushmuomala so'rov.", "tasks": [
        {"prompt": "Write a formal email to a course provider asking about dates, price and certification.", "prompt_uz": "Kurs tashkilotchisiga sana, narx va sertifikat haqida so'rab rasmiy xat yozing.", "model_answer": "Dear Sir/Madam, I am writing to ask about the English course in September. Could you please send the dates, the total price and details of the certificate? I would also like to know whether materials are included. Thank you for your help. Yours faithfully, Aziz Karimov", "checklist": ["States the purpose clearly", "Covers all requested details", "Uses a formal greeting and closing"]},
        {"prompt": "Write a short letter to a hotel confirming a booking and asking one question.", "prompt_uz": "Bronni tasdiqlab, bir savol qo'shib mehmonxonaga qisqa xat yozing.", "model_answer": "Dear Sir/Madam, I am writing to confirm my booking for two nights from 12 May. Could you please tell me whether breakfast is included? Thank you. Yours faithfully, Laylo Azizova", "checklist": ["Confirms the booking", "Asks one clear question", "Uses polite language"]},
    ]},
    {"id": "ielts-writing-task-2", "title": "Writing Task 2", "title_uz": "Yozish 2-vazifa", "description": "A short essay presenting an opinion with reasons and a conclusion.", "description_uz": "Fikr, sabablar va xulosa bilan qisqa insho.", "tasks": [
        {"prompt": "Some people think online learning is as effective as classroom study. Discuss both views and give your opinion.", "prompt_uz": "Ba'zilar onlayn ta'lim sinfdagi dars kabi samarali deb hisoblaydi. Ikkala fikrni muhokama qilib, o'z fikringizni bering.", "model_answer": "Online learning offers flexibility and allows students to review material at their own pace. However, classroom study gives immediate feedback and regular contact with teachers. In my view, a combination of the two is most effective. Recorded lessons support independent practice, while classroom time should be used for discussion and questions. Therefore, institutions should design blended courses rather than choose only one format.", "checklist": ["Discusses both views", "States a clear opinion", "Uses examples and a conclusion"]},
        {"prompt": "Write about the value of lifelong learning for workers.", "prompt_uz": "Ishchilar uchun umrbod ta'limning qadri haqida yozing.", "model_answer": "Lifelong learning helps workers adapt when technology changes. Admittedly, studying alongside a full-time job is difficult. Nevertheless, short courses can improve confidence and open new roles. Employers also benefit because trained staff solve problems more independently. In conclusion, governments and companies should support affordable training throughout a career.", "checklist": ["Presents a clear argument", "Includes a concession", "Ends with a conclusion"]},
    ]},
    {"id": "ielts-speaking-part-1", "title": "Speaking Part 1", "title_uz": "Gapirish 1-qism", "description": "Short answers about familiar topics: home, work, studies and interests.", "description_uz": "Tanish mavzular bo'yicha qisqa javoblar: uy, ish, ta'lim va qiziqishlar.", "tasks": [
        {"prompt": "Answer three short questions about your hometown.", "prompt_uz": "Tug'ilgan shahringiz haqidagi uch qisqa savolga javob bering.", "model_answer": "I am from Bukhara. It is a historic city with many old buildings. I live there with my family, and I like its quiet streets.", "checklist": ["Answers directly", "Adds one detail", "Uses clear everyday vocabulary"]},
        {"prompt": "Answer questions about your daily routine.", "prompt_uz": "Kundalik tartibingiz haqidagi savollarga javob bering.", "model_answer": "I usually get up at six and have breakfast with my family. I study English in the morning and do my homework in the afternoon.", "checklist": ["Answers directly", "Adds one detail", "Uses clear everyday vocabulary"]},
    ]},
    {"id": "ielts-speaking-part-2", "title": "Speaking Part 2", "title_uz": "Gapirish 2-qism", "description": "A one-minute individual talk on a familiar topic with a clear structure.", "description_uz": "Tanish mavzuda aniq tuzilma bilan bir daqiqaliq shaxsiy nutq.", "tasks": [
        {"prompt": "Talk for one minute about a person who has helped you.", "prompt_uz": "Sizga yordam bergan odam haqida bir daqiqa gapiring.", "model_answer": "I would like to talk about my aunt. She helped me prepare for my first English exam. Every evening she listened to me read and corrected my pronunciation patiently. Thanks to her, I became much more confident.", "checklist": ["Names the person", "Explains what they did", "Speaks for about one minute"]},
        {"prompt": "Talk for one minute about a place you would like to visit.", "prompt_uz": "Bormoqchi bo'lgan joyingiz haqida bir daqiqa gapiring.", "model_answer": "I would like to visit Samarkand. It is famous for its old buildings and blue tiles. I want to travel there with my family next spring. I think the history would be fascinating, and I would enjoy learning about the old trade routes.", "checklist": ["Names the place", "Gives reasons", "Speaks for about one minute"]},
    ]},
    {"id": "ielts-speaking-part-3", "title": "Speaking Part 3", "title_uz": "Gapirish 3-qism", "description": "A short discussion of abstract ideas with hedged and developed answers.", "description_uz": "Abstrakt g'oyalar haqida ehtiyotkor va kengaytirilgan javoblar bilan muhokama.", "tasks": [
        {"prompt": "Discuss whether technology changes the way people learn.", "prompt_uz": "Texnologiya odamlarning o'qish usulini o'zgartiradimi, deb muhokama qiling.", "model_answer": "It could be argued that technology gives learners more independence, although it may reduce direct contact with teachers. In my view, the best results come from using digital tools to support, not replace, classroom teaching.", "checklist": ["Uses a hedging phrase", "Gives a balanced answer", "Supports the opinion with a reason"]},
        {"prompt": "Discuss why lifelong learning matters in modern workplaces.", "prompt_uz": "Zamonaviy ish joylarida umrbod ta'lim nima uchun muhimligini muhokama qiling.", "model_answer": "It could be argued that lifelong learning is essential because tools change quickly. Nevertheless, short courses are more realistic than long degrees for most workers.", "checklist": ["Uses hedging language", "Gives a reason", "Keeps a formal tone"]},
    ]},
]

CEFR_SECTIONS = [
    {"id": "cefr-reading", "title": "Reading", "title_uz": "O'qish", "description": "Graded reading passages with comprehension checks from A1 to C1.", "description_uz": "A1 dan C1 gacha bosqichlangan matnlar va tushunishni tekshirish.", "items": [
        {"kind": "passage", "id": "p01"}, {"kind": "exercise", "id": "ex-a1-daily-life-u1-l1-1"},
        {"kind": "passage", "id": "p04"}, {"kind": "exercise", "id": "ex-b1-work-u1-l2-1"},
        {"kind": "passage", "id": "p09"}, {"kind": "exercise", "id": "ex-c1-fluency-u1-l2-1"},
        {"kind": "task", "prompt": "Find the main idea of a short text in under two minutes.", "prompt_uz": "Qisqa matnning asosiy g'oyasini ikki daqiqada toping."},
    ]},
    {"id": "cefr-listening", "title": "Listening", "title_uz": "Tinglash", "description": "Graded scripts with transcripts and objective listening checks.", "description_uz": "Bosqichlangan matnlar, transkriptlar va ob'ektiv tinglash tekshiruvlari.", "items": [
        {"kind": "script", "id": "s01"}, {"kind": "exercise", "id": "ex-a1-basic-grammar-u2-l2-1"},
        {"kind": "script", "id": "s06"}, {"kind": "exercise", "id": "ex-b1-experience-u2-l1-1"},
        {"kind": "script", "id": "s10"}, {"kind": "exercise", "id": "ex-c1-professional-u2-l2-2"},
    ]},
    {"id": "cefr-writing", "title": "Writing", "title_uz": "Yozish", "description": "Writing tasks with model answers and checklists for every level.", "description_uz": "Har bosqich uchun namuna javob va tekshiruv ro'yxati bilan yozish vazifalari.", "items": [
        {"kind": "writing_prompt", "id": "wp01"}, {"kind": "writing_prompt", "id": "wp04"},
        {"kind": "writing_prompt", "id": "wp07"}, {"kind": "writing_prompt", "id": "wp10"},
        {"kind": "lesson", "id": "b1-work-u2-l1"}, {"kind": "exercise", "id": "ex-c1-fluency-u2-l1-2"},
    ]},
    {"id": "cefr-speaking", "title": "Speaking", "title_uz": "Gapirish", "description": "Speaking prompts and self-assessment tasks across all CEFR levels.", "description_uz": "Barcha CEFR bosqichlari uchun gapirish vazifalari va o'zini baholash.", "items": [
        {"kind": "speaking_prompt", "id": "sp01"}, {"kind": "speaking_prompt", "id": "sp04"},
        {"kind": "speaking_prompt", "id": "sp07"}, {"kind": "speaking_prompt", "id": "sp10"},
        {"kind": "exercise", "id": "ex-a1-basic-grammar-u2-l1-1"}, {"kind": "exercise", "id": "ex-b2-opinions-u2-l1-1"},
    ]},
    {"id": "cefr-mock-tests", "title": "Mock Tests", "title_uz": "Sinov testlari", "description": "Timed mixed-skill tests, one for each CEFR level.", "description_uz": "Har bir CEFR bosqichi uchun vaqt bilan cheklangan aralash ko'nikma testlari.", "items": [
        {"kind": "mock_test", "id": "mock-a1"}, {"kind": "mock_test", "id": "mock-a2"},
        {"kind": "mock_test", "id": "mock-b1"}, {"kind": "mock_test", "id": "mock-b2"},
        {"kind": "mock_test", "id": "mock-c1"},
    ]},
]

MOCK_TESTS = [
    {"id": "mock-a1", "level": "A1", "title": "A1 Placement Check", "title_uz": "A1 joylashtirish testi", "exercise_ids": ["ex-a1-foundations-u1-l2-2", "ex-a1-foundations-u2-l2-2", "ex-a1-daily-life-u1-l1-1", "ex-a1-daily-life-u1-l2-1", "ex-a1-daily-life-u2-l1-1", "ex-a1-basic-grammar-u1-l1-1", "ex-a1-basic-grammar-u1-l1-2", "ex-a1-basic-grammar-u1-l2-1", "ex-a1-basic-grammar-u2-l1-2", "ex-a1-basic-grammar-u2-l2-1"], "duration_minutes": 30, "description": "Checks greetings, articles, prepositions, present tenses and a short listening detail.", "description_uz": "Salomlashish, artikllar, predloglar, hozirgi zamonlar va qisqa tinglash ma'lumotlarini tekshiradi."},
    {"id": "mock-a2", "level": "A2", "title": "A2 Progress Check", "title_uz": "A2 bosqich testi", "exercise_ids": ["ex-a2-travel-u1-l1-1", "ex-a2-travel-u1-l2-1", "ex-a2-travel-u2-l1-1", "ex-a2-food-u1-l1-1", "ex-a2-food-u1-l2-1", "ex-a2-food-u2-l1-2", "ex-a2-past-u1-l1-1", "ex-a2-past-u1-l2-2", "ex-a2-past-u2-l1-1", "ex-a2-past-u2-l2-1"], "duration_minutes": 40, "description": "Checks travel and food vocabulary, comparatives, past tenses and reading details.", "description_uz": "Sayohat va oziq-ovqat lugati, solishtirish, o'tgan zamonlar va o'qish tafsilotlarini tekshiradi."},
    {"id": "mock-b1", "level": "B1", "title": "B1 Achievement Check", "title_uz": "B1 yutuq testi", "exercise_ids": ["ex-b1-experience-u1-l1-2", "ex-b1-experience-u1-l2-1", "ex-b1-experience-u2-l1-1", "ex-b1-experience-u2-l2-2", "ex-b1-work-u1-l1-1", "ex-b1-work-u1-l2-1", "ex-b1-work-u2-l1-2", "ex-b1-work-u2-l2-1", "ex-b1-future-u1-l1-1", "ex-b1-future-u1-l2-2"], "duration_minutes": 50, "description": "Checks perfect tenses, gerunds, conditionals, workplace reading and grammar correction.", "description_uz": "Tugallangan zamonlar, gerundlar, shartli gaplar, ish matni o'qish va grammatika tuzatishni tekshiradi."},
    {"id": "mock-b2", "level": "B2", "title": "B2 Competence Check", "title_uz": "B2 malaka testi", "exercise_ids": ["ex-b2-opinions-u1-l1-1", "ex-b2-opinions-u1-l2-2", "ex-b2-opinions-u2-l2-1", "ex-b2-culture-u1-l1-2", "ex-b2-culture-u2-l1-1", "ex-b2-culture-u2-l2-1", "ex-b2-advanced-grammar-u1-l1-2", "ex-b2-advanced-grammar-u2-l1-1", "ex-b2-advanced-grammar-u2-l2-1", "ex-b2-advanced-grammar-u2-l2-2"], "duration_minutes": 60, "description": "Checks opinion language, media vocabulary, relative clauses, passive voice and reported speech.", "description_uz": "Fikr iboralari, ommaviy axborot lugati, nisbiy gaplar, passiv sifat va bilvosita nutqni tekshiradi."},
    {"id": "mock-c1", "level": "C1", "title": "C1 Mastery Check", "title_uz": "C1 mahorat testi", "exercise_ids": ["ex-c1-fluency-u1-l1-1", "ex-c1-fluency-u1-l2-1", "ex-c1-fluency-u2-l1-2", "ex-c1-fluency-u2-l2-2", "ex-c1-professional-u1-l1-1", "ex-c1-professional-u2-l1-2", "ex-c1-mastery-u1-l1-2", "ex-c1-mastery-u1-l2-2", "ex-c1-mastery-u2-l1-1", "ex-c1-mastery-u2-l2-1"], "duration_minutes": 70, "description": "Checks advanced linkers, critical reading, negotiation listening, style editing and idiom precision.", "description_uz": "Yuqori daraja bog'lovchilar, tanqidiy o'qish, muzokara tinglash, uslub tahriri va ibora aniqligini tekshiradi."},
]


# ---------------------------------------------------------------------------
# Lookup and progress helpers
# ---------------------------------------------------------------------------

LEVEL_CODES = [level["code"] for level in LEVELS]
_VALID_SKILLS = frozenset(["grammar", "vocabulary", "reading", "listening", "writing", "speaking", "pronunciation", "practical"])
_OBJECTIVE_TYPES = frozenset(["multiple_choice", "fill_blanks", "sentence_ordering", "translation", "true_false", "matching", "reading_comprehension", "grammar_correction", "vocabulary_test"])
_SELF_TYPES = frozenset(["writing_self", "speaking_self"])

_EXERCISE_BY_ID = {ex["id"]: ex for ex in EXERCISES}
_LESSON_BY_ID = {lesson["id"]: lesson for lesson in LESSONS}
_UNIT_BY_ID = {unit["id"]: unit for unit in UNITS}
_COURSE_BY_ID = {course["id"]: course for course in COURSES}
_WORD_BY_ID = {word["id"]: word for word in VOCAB_WORDS}
_CATEGORY_BY_ID = {category["id"]: category for category in VOCAB_CATEGORIES}
_PASSAGE_BY_ID = {item["id"]: item for item in READING_PASSAGES}
_SCRIPT_BY_ID = {item["id"]: item for item in LISTENING_SCRIPTS}
_WRITING_PROMPT_BY_ID = {item["id"]: item for item in WRITING_PROMPTS}
_SPEAKING_PROMPT_BY_ID = {item["id"]: item for item in SPEAKING_PROMPTS}
_MOCK_BY_ID = {item["id"]: item for item in MOCK_TESTS}

GRAMMAR_OBJECTIVE_EXERCISE_IDS = [
    ex["id"] for ex in EXERCISES
    if ex["type"] in _OBJECTIVE_TYPES and _LESSON_BY_ID[ex["lesson_id"]]["skill"] == "grammar"
]
LISTENING_OBJECTIVE_EXERCISE_IDS = [
    ex["id"] for ex in EXERCISES
    if ex["type"] in _OBJECTIVE_TYPES
    and (ex["skill"] == "listening" or "script_id" in ex)
]
READING_COMPREHENSION_EXERCISE_IDS = [ex["id"] for ex in EXERCISES if ex["type"] == "reading_comprehension"]


# ---------------------------------------------------------------------------
# 2.0 generated content (additive integration)
# ---------------------------------------------------------------------------
# Legacy sizes are captured before any extension so callers can assert that the
# original curriculum data is preserved verbatim, in its original order.
BASE_EXERCISE_COUNT = 120
BASE_VOCAB_COUNT = 100

# These generated modules import from ``content`` themselves, so they are
# imported lazily here, after the base data and lookup maps exist and before
# _validate_content() runs at the bottom of this module.  wordbank has no
# dependency on content, exam_library reads the already-built lookup maps, and
# grammar_library (which does ``from .content import EXERCISES, LESSONS``) is
# imported last to keep the cycle harmless.
from . import wordbank, exam_library, academy_upgrade

# The additive upgrade appends dedicated tense lessons, new topics, exercises
# and vocabulary before grammar_library snapshots the lesson/exercise maps.
academy_upgrade.apply()

from . import grammar_library, learning_paths

LEARNING_PATHS = learning_paths.PATHS
GRAMMAR_TOPICS = grammar_library.TOPICS
PLACEMENT_QUESTIONS = exam_library.PLACEMENT_QUESTIONS
PLACEMENT_CONFIG = exam_library.PLACEMENT_CONFIG
IELTS_LIBRARY_TASKS = exam_library.IELTS_TASKS
CEFR_LIBRARY_TASKS = exam_library.CEFR_TASKS
WRITING_LAB_ENTRIES = exam_library.WRITING_LAB
SPEAKING_LAB_ENTRIES = exam_library.SPEAKING_LAB
LISTENING_LAB_ENTRIES = exam_library.LISTENING_LAB

# Vocabulary: base entries keep their positions; only genuinely new ids are
# appended.  Categories shared with the legacy set are not duplicated.
_existing_category_ids = {category["id"] for category in VOCAB_CATEGORIES}
VOCAB_CATEGORIES.extend(
    category for category in wordbank.CATEGORIES
    if category["id"] not in _existing_category_ids
)
_existing_word_ids = {word["id"] for word in VOCAB_WORDS}
VOCAB_WORDS.extend(
    word for word in wordbank.WORDS
    if word["id"] not in _existing_word_ids
)

# Exercises: placement questions first, then each grammar topic's three
# objective practice levels.  All new ids are appended after the original 120,
# so legacy ids, ordering and the derived daily-plan pools above are unchanged.
_existing_exercise_ids = {exercise["id"] for exercise in EXERCISES}
_new_exercises = [question["exercise"] for question in PLACEMENT_QUESTIONS]
for _topic in GRAMMAR_TOPICS:
    for _level in ("beginner", "intermediate", "advanced"):
        _new_exercises.extend(_topic["practice"].get(_level, []))
for _exercise in _new_exercises:
    if _exercise["id"] not in _existing_exercise_ids:
        EXERCISES.append(_exercise)
        _existing_exercise_ids.add(_exercise["id"])

# Rebuild the primary lookup maps so every later helper and validator sees the
# extended data.  The GRAMMAR/LISTENING/READING objective id lists deliberately
# stay based on the original 120 exercises: legacy daily content must not move.
_LESSON_BY_ID = {lesson["id"]: lesson for lesson in LESSONS}
_EXERCISE_BY_ID = {exercise["id"]: exercise for exercise in EXERCISES}
_WORD_BY_ID = {word["id"]: word for word in VOCAB_WORDS}
_CATEGORY_BY_ID = {category["id"]: category for category in VOCAB_CATEGORIES}


def get_grammar_topic(topic_id):
    """Return a grammar library topic by id, or None."""
    return next((topic for topic in GRAMMAR_TOPICS if topic["id"] == topic_id), None)


def get_placement_question(question_id):
    """Return a placement question by id, or None."""
    return next((question for question in PLACEMENT_QUESTIONS if question["id"] == question_id), None)


def get_exam_task(task_id):
    """Return an IELTS or CEFR library task by id, or None."""
    for task in IELTS_LIBRARY_TASKS + CEFR_LIBRARY_TASKS:
        if task["id"] == task_id:
            return task
    return None


def get_lab_entry(kind, entry_id):
    """Return a lab entry by kind ("writing", "speaking", "listening") and id."""
    collections = {
        "writing": WRITING_LAB_ENTRIES,
        "speaking": SPEAKING_LAB_ENTRIES,
        "listening": LISTENING_LAB_ENTRIES,
    }
    return next((entry for entry in collections.get(kind, ()) if entry["id"] == entry_id), None)


def levels():
    return list(LEVELS)


def courses_for_level(level_code):
    return [course for course in COURSES if course["level"] == level_code]


def units_for_course(course_id):
    return [unit for unit in UNITS if unit["course_id"] == course_id]


def lessons_for_course(course_id):
    return [lesson for lesson in LESSONS if lesson["course_id"] == course_id]


def lessons_for_level(level_code):
    return [lesson for lesson in LESSONS if lesson["level"] == level_code]


def get_level(code):
    return next((item for item in LEVELS if item["code"] == code), None)


def get_course(course_id):
    return _COURSE_BY_ID.get(course_id)


def get_unit(unit_id):
    return _UNIT_BY_ID.get(unit_id)


def get_lesson(lesson_id):
    return _LESSON_BY_ID.get(lesson_id)


def get_exercise(exercise_id):
    return _EXERCISE_BY_ID.get(exercise_id)


def exercises_for_lesson(lesson_id):
    return [ex for ex in EXERCISES if ex["lesson_id"] == lesson_id]


def vocab_categories():
    return list(VOCAB_CATEGORIES)


def words_for_category(category_id):
    return [word for word in VOCAB_WORDS if word["category"] == category_id]


def get_word(word_id):
    return _WORD_BY_ID.get(word_id)


def get_reading(passage_id):
    return _PASSAGE_BY_ID.get(passage_id)


def get_listening(script_id):
    return _SCRIPT_BY_ID.get(script_id)


def get_writing_prompt(prompt_id):
    return _WRITING_PROMPT_BY_ID.get(prompt_id)


def get_speaking_prompt(prompt_id):
    return _SPEAKING_PROMPT_BY_ID.get(prompt_id)


def _rotated(items, start, count):
    if not items:
        return []
    start %= len(items)
    return [items[(start + index) % len(items)] for index in range(min(count, len(items)))]


def _pick_unique(preferred, fallback, start, count):
    result = []
    seen = set()
    for pool in (preferred, fallback):
        if len(result) >= count:
            break
        for item in _rotated(pool, start, len(pool)):
            if item not in seen:
                seen.add(item)
                result.append(item)
            if len(result) >= count:
                break
    return result


def daily_plan(
    day=None,
    learned_word_ids=None,
    completed_exercise_ids=None,
    priority_word_ids=None,
    priority_exercise_ids=None,
):
    """Return a deterministic daily plan, optionally prioritising weak areas."""
    day = day or date.today()
    ordinal = day.toordinal()
    learned = set(learned_word_ids or [])
    completed = set(completed_exercise_ids or [])

    all_word_ids = [word["id"] for word in VOCAB_WORDS]
    fresh_words = [word_id for word_id in all_word_ids if word_id not in learned]
    priority_words = [
        word_id for word_id in (priority_word_ids or []) if word_id in all_word_ids
    ]
    vocab_ids = _pick_unique(priority_words, fresh_words, ordinal, 10)

    grammar_pool = [
        ex_id for ex_id in GRAMMAR_OBJECTIVE_EXERCISE_IDS if ex_id not in completed
    ]
    priority_grammar = [
        ex_id for ex_id in (priority_exercise_ids or []) if ex_id in grammar_pool
    ]
    grammar_fallback = grammar_pool + [
        ex_id
        for ex_id in GRAMMAR_OBJECTIVE_EXERCISE_IDS
        if ex_id not in grammar_pool
    ]
    grammar_ids = _pick_unique(priority_grammar, grammar_fallback, ordinal, 5)
    reading_id = _rotated(READING_COMPREHENSION_EXERCISE_IDS, ordinal, 1)[0]
    listening_id = _rotated(LISTENING_OBJECTIVE_EXERCISE_IDS, ordinal, 1)[0]
    writing_ids = _rotated([item["id"] for item in WRITING_PROMPTS], ordinal, 3)
    speaking_id = _rotated([item["id"] for item in SPEAKING_PROMPTS], ordinal, 1)[0]

    titles = {
        "vocab": ("Vocabulary review", "Lugatni takrorlash", 10),
        "grammar": ("Grammar practice", "Grammatika amaliyoti", 50),
        "reading": ("Reading comprehension", "O'qishni tushunish", 10),
        "listening": ("Listening practice", "Tinglash amaliyoti", 10),
        "writing": ("Writing practice", "Yozish amaliyoti", 30),
        "speaking": ("Speaking practice", "Gapirish amaliyoti", 20),
    }
    targets = {
        "vocab": vocab_ids[0],
        "grammar": grammar_ids[0],
        "reading": reading_id,
        "listening": listening_id,
        "writing": writing_ids[0],
        "speaking": speaking_id,
    }
    tasks = [
        {"key": key, "type": key, "title": titles[key][0], "title_uz": titles[key][1], "target_id": targets[key], "points": titles[key][2]}
        for key in ("vocab", "grammar", "reading", "listening", "writing", "speaking")
    ]

    return {
        "date": day.isoformat(),
        "vocab": vocab_ids,
        "grammar": grammar_ids,
        "reading": reading_id,
        "listening": listening_id,
        "writing": writing_ids,
        "speaking": speaking_id,
        "tasks": tasks,
    }


def level_for_progress(completed_lesson_ids):
    """Return the highest level with at least 60 percent of its lessons complete."""
    completed = set(completed_lesson_ids or [])
    result = "A1"
    for code in LEVEL_CODES:
        ids = {lesson["id"] for lesson in lessons_for_level(code)}
        if not ids:
            continue
        if len(ids & completed) / len(ids) >= 0.6:
            result = code
    return result


def course_progress(course_id, completed_lesson_ids):
    """Return done, total and percent complete for one course."""
    ids = [lesson["id"] for lesson in lessons_for_course(course_id)]
    completed = set(completed_lesson_ids or [])
    done = len([lesson_id for lesson_id in ids if lesson_id in completed])
    total = len(ids)
    percent = round(100 * done / total) if total else 0
    return {"done": done, "total": total, "percent": percent}


def next_lesson(completed_lesson_ids):
    """Return the first unfinished lesson in curriculum order, or None."""
    completed = set(completed_lesson_ids or [])
    for lesson in LESSONS:
        if lesson["id"] not in completed:
            return lesson
    return None


def public_payload():
    """Return a JSON-safe summary without answer keys or self-assessment keys."""
    lesson_skills = {}
    exercise_skills = {}
    for lesson in LESSONS:
        lesson_skills[lesson["skill"]] = lesson_skills.get(lesson["skill"], 0) + 1
    for ex in EXERCISES:
        exercise_skills[ex["skill"]] = exercise_skills.get(ex["skill"], 0) + 1

    return {
        "levels": [dict(level) for level in LEVELS],
        "courses": [
            {key: course[key] for key in ("id", "level", "title", "title_uz", "description", "description_uz", "order", "icon")}
            for course in COURSES
        ],
        "categories": [
            {"id": category["id"], "title": category["title"], "title_uz": category["title_uz"],
             "word_count": len(words_for_category(category["id"]))}
            for category in VOCAB_CATEGORIES
        ],
        "counts": {
            "levels": len(LEVELS), "courses": len(COURSES), "units": len(UNITS),
            "lessons": len(LESSONS), "exercises": len(EXERCISES), "words": len(VOCAB_WORDS),
            "reading_passages": len(READING_PASSAGES), "listening_scripts": len(LISTENING_SCRIPTS),
            "writing_prompts": len(WRITING_PROMPTS), "speaking_prompts": len(SPEAKING_PROMPTS),
            "ielts_sections": len(IELTS_SECTIONS), "cefr_sections": len(CEFR_SECTIONS),
            "mock_tests": len(MOCK_TESTS),
            "grammar_topics": len(GRAMMAR_TOPICS),
            "placement_questions": len(PLACEMENT_QUESTIONS),
            "ielts_tasks": len(IELTS_LIBRARY_TASKS),
            "cefr_tasks": len(CEFR_LIBRARY_TASKS),
            "writing_lab": len(WRITING_LAB_ENTRIES),
            "speaking_lab": len(SPEAKING_LAB_ENTRIES),
            "listening_lab": len(LISTENING_LAB_ENTRIES),
        },
        "skill_counts": {"lessons": lesson_skills, "exercises": exercise_skills},
    }


def answer_key_map():
    """Return answers for objective exercises only; this helper is server-only."""
    return {ex["id"]: ex["answer"] for ex in EXERCISES if ex["type"] in _OBJECTIVE_TYPES}


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _check_unique(items, label, key="id"):
    ids = [item[key] for item in items]
    _require(len(ids) == len(set(ids)), "Duplicate id in %s" % label)


def _validate_content():
    _require([level["code"] for level in LEVELS] == ["A1", "A2", "B1", "B2", "C1"], "LEVELS must contain A1, A2, B1, B2, C1 in order")
    _require([level["order"] for level in LEVELS] == [1, 2, 3, 4, 5], "LEVELS order values must be 1-5")
    _check_unique(LEVELS, "LEVELS", key="code")
    _check_unique(COURSES, "COURSES")
    _check_unique(UNITS, "UNITS")
    _check_unique(LESSONS, "LESSONS")
    _check_unique(EXERCISES, "EXERCISES")
    _check_unique(VOCAB_CATEGORIES, "VOCAB_CATEGORIES")
    _check_unique(VOCAB_WORDS, "VOCAB_WORDS")
    _check_unique(READING_PASSAGES, "READING_PASSAGES")
    _check_unique(LISTENING_SCRIPTS, "LISTENING_SCRIPTS")
    _check_unique(WRITING_PROMPTS, "WRITING_PROMPTS")
    _check_unique(SPEAKING_PROMPTS, "SPEAKING_PROMPTS")
    _check_unique(IELTS_SECTIONS, "IELTS_SECTIONS")
    _check_unique(CEFR_SECTIONS, "CEFR_SECTIONS")
    _check_unique(MOCK_TESTS, "MOCK_TESTS")

    for name, collection, minimum in (
        ("COURSES", COURSES, 15), ("UNITS", UNITS, 30), ("LESSONS", LESSONS, 60),
        ("EXERCISES", EXERCISES, 120), ("VOCAB_CATEGORIES", VOCAB_CATEGORIES, 10),
        ("VOCAB_WORDS", VOCAB_WORDS, 80), ("READING_PASSAGES", READING_PASSAGES, 10),
        ("LISTENING_SCRIPTS", LISTENING_SCRIPTS, 10), ("WRITING_PROMPTS", WRITING_PROMPTS, 10),
        ("SPEAKING_PROMPTS", SPEAKING_PROMPTS, 10), ("MOCK_TESTS", MOCK_TESTS, 5),
    ):
        _require(len(collection) >= minimum, "%s must have at least %d items" % (name, minimum))

    for course in COURSES:
        _require(course["level"] in LEVEL_CODES, "Course %s has an invalid level" % course["id"])
        _require(len(courses_for_level(course["level"])) >= 3, "Each level needs at least three courses")
        _require(len(units_for_course(course["id"])) >= 2, "Course %s needs at least two units" % course["id"])

    for unit in UNITS:
        _require(unit["course_id"] in _COURSE_BY_ID, "Unit %s references an unknown course" % unit["id"])

    for lesson in LESSONS:
        _require(lesson["unit_id"] in _UNIT_BY_ID, "Lesson %s references an unknown unit" % lesson["id"])
        _require(lesson["course_id"] in _COURSE_BY_ID, "Lesson %s references an unknown course" % lesson["id"])
        _require(lesson["level"] in LEVEL_CODES, "Lesson %s has an invalid level" % lesson["id"])
        _require(lesson["skill"] in _VALID_SKILLS, "Lesson %s has an invalid skill" % lesson["id"])
        _require(isinstance(lesson["xp"], int) and lesson["xp"] > 0, "Lesson %s needs positive xp" % lesson["id"])
        for field in ("rules_en", "formulas", "examples", "common_mistakes", "exercises", "homework"):
            _require(isinstance(lesson[field], list) and bool(lesson[field]), "Lesson %s has empty %s" % (lesson["id"], field))
        _require(set(lesson["structures"]) == {"positive", "negative", "question"}, "Lesson %s needs positive, negative and question structures" % lesson["id"])
        _require(all(isinstance(lesson["structures"][key], str) and lesson["structures"][key] for key in lesson["structures"]), "Lesson %s has incomplete structures" % lesson["id"])
        for item in lesson["examples"] + lesson["common_mistakes"]:
            _require(set(item) >= {"en", "uz"} if "en" in item else set(item) >= {"wrong", "right", "why_uz"}, "Lesson %s has a malformed example or mistake" % lesson["id"])
        for ex_id in lesson["exercises"]:
            _require(ex_id in _EXERCISE_BY_ID, "Lesson %s references unknown exercise %s" % (lesson["id"], ex_id))
        _require(len(lessons_for_course(lesson["course_id"])) >= 2, "Course %s needs at least two lessons" % lesson["course_id"])

    grammar_titles = {lesson["title"] for lesson in LESSONS if lesson["skill"] == "grammar"}
    required_grammar = {
        "Present Simple", "Present Continuous", "Past Simple", "Past Continuous",
        "Present Perfect", "Present Perfect Continuous", "Past Perfect",
        "Past Perfect Continuous", "Future forms", "Modal verbs", "Passive Voice",
        "Conditionals", "Reported Speech", "Articles", "Prepositions",
        "Comparatives and Superlatives", "Gerunds and Infinitives",
        "Relative Clauses", "Sentence Structure",
    }
    _require(required_grammar.issubset(grammar_titles), "One or more required grammar topics are missing")

    for ex in EXERCISES:
        _require(ex["lesson_id"] in _LESSON_BY_ID, "Exercise %s references unknown lesson %s" % (ex["id"], ex["lesson_id"]))
        _require(ex["type"] in _OBJECTIVE_TYPES or ex["type"] in _SELF_TYPES, "Exercise %s has an invalid type" % ex["id"])
        _require(ex["skill"] in _VALID_SKILLS, "Exercise %s has an invalid skill" % ex["id"])
        if ex["type"] == "multiple_choice":
            _require(bool(ex["options"]) and ex["answer"] in [option["value"] for option in ex["options"]], "Exercise %s has a bad multiple_choice answer" % ex["id"])
        elif ex["type"] == "fill_blanks":
            _require(bool(ex["answer"]), "Exercise %s has an empty fill_blanks answer" % ex["id"])
        elif ex["type"] == "sentence_ordering":
            _require(bool(ex["tokens"]) and sorted(ex["answer"]) == sorted(token["value"] for token in ex["tokens"]), "Exercise %s has bad sentence_ordering tokens" % ex["id"])
        elif ex["type"] in ("translation", "grammar_correction"):
            _require(isinstance(ex["answer"], str) and bool(ex["answer"]), "Exercise %s has an empty answer" % ex["id"])
            _require(isinstance(ex.get("acceptable", []), list), "Exercise %s needs an acceptable list" % ex["id"])
        elif ex["type"] == "true_false":
            _require(isinstance(ex["answer"], bool), "Exercise %s needs a boolean answer" % ex["id"])
        elif ex["type"] == "matching":
            _require(bool(ex["pairs"]) and ex["answer"] == {pair["left"]: pair["right"] for pair in ex["pairs"]}, "Exercise %s has bad matching pairs" % ex["id"])
        elif ex["type"] == "reading_comprehension":
            _require(ex["passage_id"] in _PASSAGE_BY_ID, "Exercise %s references unknown passage" % ex["id"])
            _require(ex["answer"] in [option["value"] for option in ex["options"]], "Exercise %s has a bad reading answer" % ex["id"])
        elif ex["type"] == "vocabulary_test":
            _require(bool(ex["options"]) and ex["answer"] in [option["value"] for option in ex["options"]], "Exercise %s has a bad vocabulary answer" % ex["id"])
        elif ex["type"] in _SELF_TYPES:
            _require(bool(ex["model_answer"]) and 3 <= len(ex["checklist"]) <= 5, "Exercise %s needs a model answer and 3-5 checklist items" % ex["id"])
            _require("answer" not in ex, "Self-assessment exercise %s must not contain an answer key" % ex["id"])
            _require(bool(ex["guidance_uz"]), "Exercise %s needs guidance_uz" % ex["id"])
        if "script_id" in ex:
            _require(ex["script_id"] in _SCRIPT_BY_ID, "Exercise %s references unknown script %s" % (ex["id"], ex["script_id"]))
        if ex["type"] in _OBJECTIVE_TYPES:
            _require(bool(ex["feedback_correct"]) and bool(ex["feedback_incorrect"]), "Exercise %s needs objective feedback strings" % ex["id"])

    exercise_types = {ex["type"] for ex in EXERCISES}
    _require(exercise_types == _OBJECTIVE_TYPES | _SELF_TYPES, "All eleven exercise types must appear at least once")

    for category in VOCAB_CATEGORIES:
        _require(len(words_for_category(category["id"])) >= 8, "Category %s needs at least eight words" % category["id"])
    for word in VOCAB_WORDS:
        _require(word["category"] in _CATEGORY_BY_ID, "Word %s has an unknown category" % word["id"])
        _require(word["level"] in LEVEL_CODES, "Word %s has an invalid level" % word["id"])
        _require(word["audio_url"] is None, "Word %s must not use a fake audio_url" % word["id"])
        # Pronunciation (IPA) is intentionally left empty when it cannot be
        # given reliably; never invent one.  Every word still needs an example,
        # a translation, a valid category/level and no fake audio_url.
        _require(bool(word["example"]) and bool(word["translation"]), "Word %s needs an example and a translation" % word["id"])

    for passage in READING_PASSAGES:
        _require(passage["level"] in LEVEL_CODES and passage["word_count"] > 0, "Passage %s is incomplete" % passage["id"])
        _require(len(passage["questions"]) >= 2, "Passage %s needs at least two questions" % passage["id"])
        for question in passage["questions"]:
            _require(question["answer"] in [option["value"] for option in question["options"]], "Passage question %s has a bad answer" % question["id"])
    for script in LISTENING_SCRIPTS:
        _require(script["level"] in LEVEL_CODES and bool(script["tts_text"]), "Script %s is incomplete" % script["id"])
        _require(len(script["questions"]) >= 2, "Script %s needs at least two questions" % script["id"])
        for question in script["questions"]:
            _require(question["answer"] in [option["value"] for option in question["options"]], "Script question %s has a bad answer" % question["id"])
    for item in WRITING_PROMPTS + SPEAKING_PROMPTS:
        _require(item["level"] in LEVEL_CODES and bool(item["model_answer"]), "Prompt %s is incomplete" % item["id"])
        _require(3 <= len(item["checklist"]) <= 5 and bool(item["guidance_uz"]), "Prompt %s needs a checklist and guidance" % item["id"])

    _require([section["title"] for section in IELTS_SECTIONS] == ["Listening", "Reading", "Writing Task 1", "Writing Task 2", "Speaking Part 1", "Speaking Part 2", "Speaking Part 3"], "IELTS_SECTIONS titles must match the required seven sections")
    for section in IELTS_SECTIONS:
        _require(bool(section["tasks"]), "IELTS section %s needs tasks" % section["id"])
        for task in section["tasks"]:
            _require(bool(task["prompt"]) and bool(task["prompt_uz"]), "IELTS task in %s needs prompts" % section["id"])
            has_exercise = "exercise_id" in task
            has_model = "model_answer" in task and "checklist" in task
            _require(has_exercise or has_model, "IELTS task in %s needs an exercise or model answer" % section["id"])
            if has_exercise:
                _require(task["exercise_id"] in _EXERCISE_BY_ID, "IELTS task references unknown exercise %s" % task["exercise_id"])
    _require([section["title"] for section in CEFR_SECTIONS] == ["Reading", "Listening", "Writing", "Speaking", "Mock Tests"], "CEFR_SECTIONS titles must match the required five sections")
    for section in CEFR_SECTIONS:
        _require(bool(section["items"]), "CEFR section %s needs items" % section["id"])
        for item in section["items"]:
            kind = item["kind"]
            lookup = {
                "lesson": _LESSON_BY_ID, "exercise": _EXERCISE_BY_ID,
                "passage": _PASSAGE_BY_ID, "script": _SCRIPT_BY_ID,
                "writing_prompt": _WRITING_PROMPT_BY_ID,
                "speaking_prompt": _SPEAKING_PROMPT_BY_ID, "mock_test": _MOCK_BY_ID,
            }
            if kind in lookup:
                _require(item["id"] in lookup[kind], "CEFR section %s has unknown %s id %s" % (section["id"], kind, item["id"]))
            else:
                _require(kind == "task" and bool(item["prompt"]) and bool(item["prompt_uz"]), "CEFR section %s has an invalid item" % section["id"])

    for mock in MOCK_TESTS:
        _require(mock["level"] in LEVEL_CODES and mock["duration_minutes"] > 0, "Mock test %s is incomplete" % mock["id"])
        _require(len(mock["exercise_ids"]) >= 5, "Mock test %s needs at least five exercises" % mock["id"])
        for ex_id in mock["exercise_ids"]:
            _require(ex_id in _EXERCISE_BY_ID, "Mock test %s references unknown exercise %s" % (mock["id"], ex_id))
    _require(len({mock["level"] for mock in MOCK_TESTS}) == 5, "Mock tests must cover all five levels")

    plan = daily_plan(date(2026, 1, 1), [word["id"] for word in VOCAB_WORDS[:5]], [])
    _require(len(plan["vocab"]) == 10 and len(plan["grammar"]) == 5, "daily_plan vocab/grammar counts are wrong")
    _require(len(plan["writing"]) == 3 and len(plan["tasks"]) == 6, "daily_plan writing/task counts are wrong")
    _require(plan["reading"] in READING_COMPREHENSION_EXERCISE_IDS, "daily_plan reading must be a reading comprehension exercise")
    _require(plan["listening"] in LISTENING_OBJECTIVE_EXERCISE_IDS, "daily_plan listening must be an objective listening exercise")
    _require(all(ex_id in GRAMMAR_OBJECTIVE_EXERCISE_IDS for ex_id in plan["grammar"]), "daily_plan grammar exercises must be grammar objectives")
    _require(plan == daily_plan(date(2026, 1, 1), [word["id"] for word in VOCAB_WORDS[:5]], []), "daily_plan must be deterministic")

    _require(level_for_progress([]) == "A1", "level_for_progress must default to A1")
    _empty_progress = course_progress("a1-foundations", [])
    _require(_empty_progress == {"done": 0, "total": len(lessons_for_course("a1-foundations")), "percent": 0}, "course_progress is wrong for an empty course")
    _require(next_lesson([lesson["id"] for lesson in LESSONS]) is None, "next_lesson must return None when everything is complete")
    payload = public_payload()
    _require("answer" not in str(payload) and "answer_key" not in payload, "public_payload must not expose answers")
    _require(len(answer_key_map()) == len([ex for ex in EXERCISES if ex["type"] in _OBJECTIVE_TYPES]), "answer_key_map missed an objective exercise")


try:
    _validate_content()
except ValueError as exc:
    raise ValueError("NOVA curriculum content validation failed: %s" % exc) from exc
