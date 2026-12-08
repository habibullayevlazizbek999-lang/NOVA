"""Standalone grammar reference library for NOVA English Academy.

The module contains topic-specific reference content and server-side objective
practice items. Answer fields stay in ``TOPICS``; use ``public_topic_payload``
when sending content to a browser so answers and feedback are never exposed.
"""

from __future__ import annotations

import copy
import itertools
import re

from .content import EXERCISES, LESSONS
from .validation import OBJECTIVE_TYPES, public_exercise


TOPIC_KEYS = {
    "id", "title", "title_uz", "level", "prerequisites", "lesson_ids",
    "exercise_ids", "summary_uz", "rules_en", "formula_table", "examples",
    "common_mistakes", "exceptions", "practice", "homework", "mastery",
}

_LESSON_IDS = {lesson["id"] for lesson in LESSONS}
_OBJECTIVE_EXERCISES = {
    exercise["id"]: exercise
    for exercise in EXERCISES
    if exercise["type"] in OBJECTIVE_TYPES
}
_MASTERY = {
    "A1": {"required_correct": 4, "required_accuracy": 75, "min_levels": 2},
    "A2": {"required_correct": 5, "required_accuracy": 78, "min_levels": 2},
    "B1": {"required_correct": 5, "required_accuracy": 82, "min_levels": 2},
    "B2": {"required_correct": 6, "required_accuracy": 85, "min_levels": 3},
    "C1": {"required_correct": 7, "required_accuracy": 90, "min_levels": 3},
}
_REQUIRED_EXERCISE_FIELDS_BY_TYPE = {
    "multiple_choice": ("options", "answer"),
    "vocabulary_test": ("options", "answer"),
    "reading_comprehension": ("passage_id", "options", "answer"),
    "fill_blanks": ("answer", "acceptable"),
    "translation": ("answer", "acceptable"),
    "grammar_correction": ("answer", "acceptable"),
    "true_false": ("answer",),
    "sentence_ordering": ("tokens", "answer"),
    "matching": ("pairs", "answer"),
}
_SEQUENCE = itertools.count()


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _options(pairs):
    return [{"value": value, "label": label} for value, label in pairs]


def _base_exercise(ex_id, lesson_id, kind, prompt, prompt_uz, points):
    return {
        "id": ex_id,
        "lesson_id": lesson_id,
        "type": kind,
        "skill": "grammar",
        "prompt": prompt,
        "prompt_uz": prompt_uz,
        "points": points,
    }


def _finish(exercise, explanation):
    exercise["explanation_uz"] = explanation
    exercise["feedback_correct"] = "To'g'ri. " + explanation
    exercise["feedback_incorrect"] = "Noto'g'ri. " + explanation
    return exercise


def _mc(topic_id, suffix, lesson_id, prompt, prompt_uz, pairs, answer, explanation, points=10):
    ex = _base_exercise(
        f"gex-{topic_id}-{suffix}", lesson_id, "multiple_choice", prompt, prompt_uz, points
    )
    ex["options"] = _options(pairs)
    ex["answer"] = answer
    return _finish(ex, explanation)


def _vt(topic_id, suffix, lesson_id, prompt, prompt_uz, pairs, answer, explanation, points=10):
    ex = _base_exercise(
        f"gex-{topic_id}-{suffix}", lesson_id, "vocabulary_test", prompt, prompt_uz, points
    )
    ex["options"] = _options(pairs)
    ex["answer"] = answer
    return _finish(ex, explanation)


def _tf(topic_id, suffix, lesson_id, prompt, prompt_uz, answer, explanation, points=10):
    ex = _base_exercise(
        f"gex-{topic_id}-{suffix}", lesson_id, "true_false", prompt, prompt_uz, points
    )
    ex["answer"] = bool(answer)
    return _finish(ex, explanation)


def _gc(topic_id, suffix, lesson_id, prompt, prompt_uz, answer, explanation, points=10):
    ex = _base_exercise(
        f"gex-{topic_id}-{suffix}", lesson_id, "grammar_correction", prompt, prompt_uz, points
    )
    ex["answer"] = answer
    ex["acceptable"] = []
    return _finish(ex, explanation)


def _fill(topic_id, suffix, lesson_id, prompt, prompt_uz, answer, explanation, points=10):
    ex = _base_exercise(
        f"gex-{topic_id}-{suffix}", lesson_id, "fill_blanks", prompt, prompt_uz, points
    )
    ex["answer"] = answer
    ex["acceptable"] = []
    return _finish(ex, explanation)


def _translate(topic_id, suffix, lesson_id, prompt, prompt_uz, answer, explanation, points=15):
    ex = _base_exercise(
        f"gex-{topic_id}-{suffix}", lesson_id, "translation", prompt, prompt_uz, points
    )
    ex["answer"] = answer
    ex["acceptable"] = []
    return _finish(ex, explanation)


def _order(topic_id, suffix, lesson_id, prompt, prompt_uz, sentence, explanation, points=10):
    words = sentence.split()
    ex = _base_exercise(
        f"gex-{topic_id}-{suffix}", lesson_id, "sentence_ordering", prompt, prompt_uz, points
    )
    ex["tokens"] = [{"value": token, "label": token} for token in list(reversed(words))]
    ex["answer"] = words
    return _finish(ex, explanation)


def _match(topic_id, suffix, lesson_id, prompt, prompt_uz, pairs, explanation, points=15):
    ex = _base_exercise(
        f"gex-{topic_id}-{suffix}", lesson_id, "matching", prompt, prompt_uz, points
    )
    ex["pairs"] = [{"left": left, "right": right} for left, right in pairs]
    ex["answer"] = {left: right for left, right in pairs}
    return _finish(ex, explanation)


def _blank_last_word(sentence):
    match = re.search(r"([A-Za-z][A-Za-z'’-]*)([.!?]?)$", sentence)
    if not match:
        return sentence, ""
    word = match.group(1)
    blanked = sentence[:match.start(1)] + "___" + sentence[match.end(1):]
    return blanked, word


def _auto_practice(index, topic_id, lesson_id, title, title_uz, summary_uz, focus_uz,
                   formulas, examples, mistakes):
    """Build three topic-specific objective tasks from the reference material."""
    ex0, ex1, ex2, ex3 = examples[:4]
    m0, m1, m2 = mistakes[:3]
    f0, f1, f2 = formulas[:3]

    mode = index % 4
    if mode == 0:
        beginner = _mc(
            topic_id, "b1", lesson_id,
            f"Choose the sentence that correctly uses {title}.",
            f"{title_uz} qoidasini to'g'ri qo'llagan gapni tanlang.",
            [(item["en"], item["en"]) for item in examples[:4]],
            ex0["en"],
            f"To'g'ri javob: \"{ex0['en']}\". {summary_uz}",
        )
        intermediate = _tf(
            topic_id, "i1", lesson_id,
            f"True or false: {m0['wrong']}",
            f"To'g'ri yoki noto'g'ri: {m0['wrong']}",
            False,
            f"{m0['why_uz']} Shuning uchun bu gap noto'g'ri; to'g'ri shakl: \"{m0['right']}\".",
        )
        advanced = _gc(
            topic_id, "a1", lesson_id,
            f"Correct the mistake: {m1['wrong']}",
            f"Xatoni tuzating: {m1['wrong']}",
            m1["right"],
            f"{m1['why_uz']} To'g'ri javob: \"{m1['right']}\".",
        )
    elif mode == 1:
        pattern_pairs = [(row["pattern"], row["pattern"]) for row in formulas[:4]]
        beginner = _vt(
            topic_id, "b1", lesson_id,
            f"Which pattern matches the main form of {title}?",
            f"{title_uz} ning asosiy qolipi qaysi?",
            pattern_pairs,
            f0["pattern"],
            f"To'g'ri qolip \"{f0['pattern']}\" {focus_uz} ning asosiy tuzilmasini ko'rsatadi. {summary_uz}",
        )
        intermediate = _gc(
            topic_id, "i1", lesson_id,
            f"Correct the mistake: {m0['wrong']}",
            f"Xatoni tuzating: {m0['wrong']}",
            m0["right"],
            f"{m0['why_uz']} To'g'ri javob: \"{m0['right']}\".",
        )
        advanced = _translate(
            topic_id, "a1", lesson_id,
            f"Translate into English: {ex3['uz']}",
            f"Ingliz tiliga tarjima qiling: {ex3['uz']}",
            ex3["en"],
            f"\"{ex3['en']}\" tarjimasi \"{ex3['uz']}\" ma'nosini saqlaydi va {focus_uz} qoidasiga mos keladi.",
        )
    elif mode == 2:
        beginner = _match(
            topic_id, "b1", lesson_id,
            f"Match each English sentence with its Uzbek meaning ({title}).",
            f"Har bir inglizcha gapni uzbekcha ma'nosi bilan ulang ({title_uz}).",
            [(item["en"], item["uz"]) for item in examples[:3]],
            f"Har bir juftlik ma'no jihatidan mos: inglizcha gap uzbekcha tarjimasi bilan bir xil fikrni bildiradi. {summary_uz}",
        )
        intermediate = _order(
            topic_id, "i1", lesson_id,
            f"Put the words in order: {ex1['en']}",
            f"So'zlarni tartibga soling: {ex1['en']}",
            ex1["en"],
            f"To'g'ri tartib \"{ex1['en']}\" bo'lib, u {focus_uz} qoidasiga mos va ma'nosi aniq.",
        )
        blanked, word = _blank_last_word(f2["example"])
        advanced = _fill(
            topic_id, "a1", lesson_id,
            f"Complete the sentence: {blanked}",
            f"Gapni to'ldiring: {blanked}",
            word,
            f"Bo'sh joyga \"{word}\" keladi, chunki \"{f2['example']}\" qolipi {focus_uz} qoidasini namoyish etadi.",
        )
    else:
        beginner = _mc(
            topic_id, "b1", lesson_id,
            f"Choose the correct example of {title}.",
            f"{title_uz} ga to'g'ri misolni tanlang.",
            [(item["en"], item["en"]) for item in [ex1, ex2, ex3, {"en": m0["wrong"]}]],
            ex1["en"],
            f"To'g'ri javob \"{ex1['en']}\": u {focus_uz} qoidasiga mos. {m0['why_uz']}",
        )
        intermediate = _tf(
            topic_id, "i1", lesson_id,
            f"True or false: {m1['wrong']}",
            f"To'g'ri yoki noto'g'ri: {m1['wrong']}",
            False,
            f"{m1['why_uz']} To'g'ri shakl: \"{m1['right']}\".",
        )
        advanced = _gc(
            topic_id, "a1", lesson_id,
            f"Correct the mistake: {m2['wrong']}",
            f"Xatoni tuzating: {m2['wrong']}",
            m2["right"],
            f"{m2['why_uz']} To'g'ri javob: \"{m2['right']}\".",
        )

    return {"beginner": [beginner], "intermediate": [intermediate], "advanced": [advanced]}


def _homework(focus_en, focus_uz):
    return [
        {
            "task": f"Write six original sentences using {focus_en}. Underline the auxiliary and the main verb in each sentence.",
            "task_uz": f"{focus_uz} qoidasidan foydalanib oltita mustaqil gap yozing. Har bir gapda yordamchi va asosiy fe'lni tagiga chizing.",
            "answer_guidance": "Har bir gapda zamon, shaxs-son mosligi va ma'no aniqligini tekshiring.",
        },
        {
            "task": f"Rewrite two of your sentences in the negative and question forms with {focus_en}.",
            "task_uz": f"Yozgan gaplaringizdan ikkitasini {focus_uz} qoidasi bilan inkor va savol shaklida qayta yozing.",
            "answer_guidance": "Yordamchi fe'l to'g'ri joyda ekanligini va asosiy fe'l o'z shaklini saqlaganligini tekshiring.",
        },
        {
            "task": f"Find two real examples of {focus_en} in a short text and explain the rule in Uzbek with one new example.",
            "task_uz": f"Qisqa matndan {focus_uz} ga oid ikkita haqiqiy misol toping, qoidani o'zbekcha tushuntiring va bitta yangi misol yozing.",
            "answer_guidance": "Topilgan misollar matnda bor bo'lishi va tushuntirishda aniq atamalar ishlatilishi kerak.",
        },
    ]


def _build_topic(spec):
    index = next(_SEQUENCE)
    topic_id = spec["id"]
    lesson_id = spec["lesson_ids"][0]
    formulas = [dict(zip(("form", "pattern", "example", "example_uz"), row)) for row in spec["formulas"]]
    examples = [dict(zip(("en", "uz"), row)) for row in spec["examples"]]
    mistakes = [
        dict(zip(("wrong", "right", "why_uz"), row)) for row in spec["mistakes"]
    ]
    exceptions = [
        dict(zip(("title_uz", "detail_uz", "example", "example_uz"), row))
        for row in spec["exceptions"]
    ]
    return {
        "id": topic_id,
        "title": spec["title"],
        "title_uz": spec["title_uz"],
        "level": spec["level"],
        "prerequisites": list(spec["prerequisites"]),
        "lesson_ids": list(spec["lesson_ids"]),
        "exercise_ids": list(spec["exercise_ids"]),
        "summary_uz": spec["summary_uz"],
        "rules_en": list(spec["rules_en"]),
        "formula_table": formulas,
        "examples": examples,
        "common_mistakes": mistakes,
        "exceptions": exceptions,
        "practice": _auto_practice(
            index, topic_id, lesson_id, spec["title"], spec["title_uz"],
            spec["summary_uz"], spec["focus_uz"], formulas, examples, mistakes,
        ),
        "homework": _homework(spec["focus_en"], spec["focus_uz"]),
        "mastery": copy.deepcopy(_MASTERY[spec["level"]]),
    }


_TOPIC_SPECS = []


# --- TOPIC_SPECS_START ---
_TOPIC_SPECS.append({
    "id": "present-simple",
    "title": "Present Simple",
    "title_uz": "Hozirgi oddiy zamon",
    "level": "A1",
    "prerequisites": [],
    "lesson_ids": ["a1-basic-grammar-u1-l1"],
    "exercise_ids": ["ex-a1-basic-grammar-u1-l1-1", "ex-a1-basic-grammar-u1-l1-2"],
    "summary_uz": "Hozirgi oddiy zamon odatlar, takrorlanadigan harakatlar va umumiy faktlarni ifodalaydi. I, you, we, they bilan fe'l asosiy shaklda, he, she, it bilan -s yoki -es oladi. Savol va inkor do/does yordamida yasaladi va bunda asosiy fe'l asosiy shaklda qoladi.",
    "rules_en": [
        "Use the base verb with I, you, we and they.",
        "Add -s or -es to the verb with he, she and it.",
        "Use do not/does not for negatives and Do/Does for questions.",
        "After does, the main verb returns to its base form.",
    ],
    "formulas": [
        ("Positive", "I/You/We/They + base verb", "I work every day.", "Men har kuni ishlayman."),
        ("Positive (3rd person)", "He/She/It + verb + -s/-es", "She lives in Tashkent.", "U Toshkentda yashaydi."),
        ("Negative", "Subject + do not/does not + base verb", "They do not like coffee.", "Ular kofe yoqtirmaydi."),
        ("Question", "Do/Does + subject + base verb?", "Does your brother study English?", "Akangiz ingliz tilini o'qiydimi?"),
    ],
    "examples": [
        ("He lives in Tashkent.", "U Toshkentda yashaydi."),
        ("They do not like coffee.", "Ular kofe yoqtirmaydi."),
        ("Does your sister study English?", "Singlingiz ingliz tilini o'qiydimi?"),
        ("The train leaves at eight every morning.", "Poyezd har kuni ertalab sakkizda jo'naydi."),
    ],
    "mistakes": [
        ("He work in a bank.", "He works in a bank.", "He bilan fe'lga -s qo'shiladi."),
        ("She don't like tea.", "She does not like tea.", "Uchinchi shaxs birlikda does not ishlatiladi."),
        ("Does he likes music?", "Does he like music?", "Doesdan keyin fe'l asosiy shaklda bo'ladi."),
    ],
    "exceptions": [
        ("Holat fe'llari", "Know, love, believe kabi holat fe'llari odatda oddiy zamonda ishlatiladi va davomli shaklni kam oladi.", "I know her well.", "Men uni yaxshi taniyman."),
    ],
    "focus_en": "the present simple",
    "focus_uz": "hozirgi oddiy zamon",
})
_TOPIC_SPECS.append({
    "id": "present-continuous",
    "title": "Present Continuous",
    "title_uz": "Hozirgi davomli zamon",
    "level": "A1",
    "prerequisites": ["present-simple"],
    "lesson_ids": ["a1-basic-grammar-u1-l2"],
    "exercise_ids": ["ex-a1-basic-grammar-u1-l2-1", "ex-a1-basic-grammar-u1-l2-2"],
    "summary_uz": "Hozirgi davomli zamon hozir yoki shu davrda sodir bo'layotgan harakatlarni bildiradi. U am/is/are va fe'lning -ing shaklidan tashkil topadi. Vaqtinchalik holatlar va o'zgarishlar ham shu zamon bilan ifodalanadi.",
    "rules_en": [
        "Use am/is/are + verb-ing.",
        "Use this tense for actions happening now or around now.",
        "Put not after the auxiliary: She is not sleeping.",
        "In questions, am/is/are comes before the subject.",
    ],
    "formulas": [
        ("Positive", "Subject + am/is/are + verb-ing", "They are watching a film now.", "Ular hozir film tomosha qilyapti."),
        ("Negative", "Subject + am/is/are + not + verb-ing", "I am not working today.", "Men bugun ishlamayapman."),
        ("Question", "Am/Is/Are + subject + verb-ing?", "Is it raining outside?", "Tashqarida yomg'ir yog'yaptimi?"),
    ],
    "examples": [
        ("She is reading a book at the moment.", "U hozir kitob o'qiyapti."),
        ("We are staying with friends this week.", "Bu hafta biz do'stlarimiznikida qolayapmiz."),
        ("Are you listening to me?", "Sen meni tinglayapsanmi?"),
        ("The weather is getting colder.", "Havo sovib boryapti."),
    ],
    "mistakes": [
        ("He is play football.", "He is playing football.", "Auxiliarydan keyin fe'l -ing shaklida bo'ladi."),
        ("They are not play now.", "They are not playing now.", "Inkor shaklda ham fe'l -ing bilan keladi."),
        ("Is she sleeps?", "Is she sleeping?", "Savol shaklida ham -ing shakli saqlanadi."),
    ],
    "exceptions": [
        ("Stative verbs", "Know, like, belong kabi fe'llar odatda davomli zamonda ishlatilmaydi; ular holatni bildiradi.", "I know him, not I am knowing him.", "Men uni taniyman, 'I am knowing him' emas."),
    ],
    "focus_en": "the present continuous",
    "focus_uz": "hozirgi davomli zamon",
})
_TOPIC_SPECS.append({
    "id": "questions",
    "title": "Question Forms",
    "title_uz": "Savol shakllari",
    "level": "A1",
    "prerequisites": ["present-simple", "present-continuous"],
    "lesson_ids": ["a1-basic-grammar-u1-l1", "a1-basic-grammar-u1-l2"],
    "exercise_ids": ["ex-a1-basic-grammar-u1-l2-1", "ex-a1-basic-grammar-u1-l1-2"],
    "summary_uz": "Ingliz tilida savol yasashda yordamchi fe'l egadan oldin keladi. Do/does oddiy fe'llar bilan, am/is/are bog'lovchi fe'li bilan, modallar esa o'zi yordamchi vazifasini bajaradi. Wh-so'zlar javob turiga qarab boshida yoki oxirida joylashadi.",
    "rules_en": [
        "Place the auxiliary before the subject in yes/no questions.",
        "Use do/does for ordinary verbs and be for 'be' sentences.",
        "Wh-words such as where, when and why normally start the question.",
        "After does or a modal, use the base verb.",
    ],
    "formulas": [
        ("Do/Does question", "Do/Does + subject + base verb?", "Do you work near here?", "Siz bu yaqinda ishlaysizmi?"),
        ("Be question", "Am/Is/Are + subject + complement?", "Is she at school?", "U maktabdamimi?"),
        ("Wh- question", "Wh-word + auxiliary + subject + verb?", "Where do they live?", "Ular qayerda yashaydi?"),
        ("Modal question", "Modal + subject + base verb?", "Can I borrow your pen?", "Ruchkangizni olishim mumkinmi?"),
    ],
    "examples": [
        ("Do you like tea?", "Siz choy yoqtirasizmi?"),
        ("Where does he work?", "U qayerda ishlaydi?"),
        ("Are they watching TV now?", "Ular hozir TV tomosha qilyaptimi?"),
        ("What is your name?", "Ismingiz nima?"),
    ],
    "mistakes": [
        ("You work near here?", "Do you work near here?", "Oddiy fe'l bilan savolda do/does kerak."),
        ("Where he lives?", "Where does he live?", "Wh-savolda ham yordamchi fe'l zarur."),
        ("Does she likes music?", "Does she like music?", "Doesdan keyin fe'l asosiy shaklda bo'ladi."),
    ],
    "exceptions": [
        ("Subject questions", "Agar savol egasining o'ziga tegishli bo'lsa, do/does ishlatilmaydi.", "Who lives next door?", "Yon qo'shnida kim yashaydi?"),
    ],
    "focus_en": "question forms",
    "focus_uz": "savol shakllari",
})
_TOPIC_SPECS.append({
    "id": "negatives",
    "title": "Negative Sentences",
    "title_uz": "Inkor gaplar",
    "level": "A1",
    "prerequisites": ["present-simple"],
    "lesson_ids": ["a1-basic-grammar-u1-l1"],
    "exercise_ids": ["ex-a1-basic-grammar-u1-l1-1", "ex-a1-basic-grammar-u1-l1-2"],
    "summary_uz": "Inkor gap yasashda not yordamchi fe'ldan keyin qo'yiladi. Oddiy fe'llar do not yoki does not bilan, bog'lovchi fe'l be esa am/is/are not bilan inkor qilinadi. Modallarda not to'g'ridan-to'g'ri modalga qo'shiladi, asosiy fe'l esa o'z shaklini o'zgartirmaydi.",
    "rules_en": [
        "Use do not/does not + base verb for ordinary verbs.",
        "Put not after am/is/are in 'be' sentences.",
        "Use cannot, must not, should not and similar modal negatives.",
        "Never and no already express negation; avoid double negatives.",
    ],
    "formulas": [
        ("Do negative", "Subject + do not/does not + base verb", "He does not eat meat.", "U go'sht yemaydi."),
        ("Be negative", "Subject + am/is/are + not + complement", "She is not at home.", "U uyda emas."),
        ("Modal negative", "Subject + modal + not + base verb", "You must not be late.", "Siz kechikmasligingiz kerak."),
    ],
    "examples": [
        ("They do not like coffee.", "Ular kofe yoqtirmaydi."),
        ("I am not working today.", "Men bugun ishlamayapman."),
        ("He cannot drive a car.", "U mashina hayday olmaydi."),
        ("We never arrive late.", "Biz hech qachon kechikmaymiz."),
    ],
    "mistakes": [
        ("She don't like tea.", "She does not like tea.", "She bilan does not ishlatiladi."),
        ("He doesn't likes music.", "He does not like music.", "Does not dan keyin fe'l asosiy shaklda bo'ladi."),
        ("I don't never go there.", "I never go there.", "Ikkala inkor bir gapda ishlatilmaydi."),
    ],
    "exceptions": [
        ("Contracted forms", "Don't, doesn't, isn't va can't kabi qisqartmalar oddiy nutqda keng qo'llanadi, yozma rasmiy matnda to'liq shakl afzal.", "I don't know.", "Men bilmayman."),
    ],
    "focus_en": "negative sentences",
    "focus_uz": "inkor gaplar",
})
_TOPIC_SPECS.append({
    "id": "articles",
    "title": "Articles",
    "title_uz": "Artikllar",
    "level": "A1",
    "prerequisites": [],
    "lesson_ids": ["a1-foundations-u1-l2"],
    "exercise_ids": ["ex-a1-foundations-u1-l2-1", "ex-a1-foundations-u1-l2-2"],
    "summary_uz": "Artikllar otning yangi yoki allaqachon ma'lum ekanligini ko'rsatadi. A/an bitta, sanaladigan va yangi narsa uchun, the esa ma'lum, yagona yoki ikkinchi marta tilga olingan narsa uchun ishlatiladi. Umumiy ma'nodagi ko'plik va sanalmaydigan otlarda artikel odatda tashlab yuboriladi.",
    "rules_en": [
        "Use a before consonant sounds and an before vowel sounds.",
        "Use the for specific, known or unique nouns.",
        "Use zero article with plural and uncountable nouns in general statements.",
        "Say 'the sun', 'the moon' and 'the sky' because they are unique.",
    ],
    "formulas": [
        ("Positive", "a/an + singular count noun", "I have a pen.", "Mening ruchkam bor."),
        ("Definite", "the + known or unique noun", "The pen is blue.", "Ruchka ko'k."),
        ("Negative", "zero article + plural/uncountable noun", "I like music.", "Men musiqani yoqtiraman."),
        ("Question", "Is there a/an + singular noun?", "Is there a bank near here?", "Bu yaqinda bank bormi?"),
    ],
    "examples": [
        ("She is an engineer.", "U muhandis."),
        ("The sun rises in the east.", "Quyosh sharqdan chiqadi."),
        ("I need a chair and a desk.", "Menga stul va stol kerak."),
        ("Water is important for life.", "Suv hayot uchun muhim."),
    ],
    "mistakes": [
        ("He is a engineer.", "He is an engineer.", "Unli tovush oldidan an ishlatiladi."),
        ("I bought a book. Book is interesting.", "I bought a book. The book is interesting.", "Ikkinchi marta tilga olinganda the kerak."),
        ("The water is important for life.", "Water is important for life.", "Umumiy ma'noda sanalmaydigan ot oldida artikel kerak emas."),
    ],
    "exceptions": [
        ("Yagona narsalar", "Sun, moon, sky kabi yagona narsalar odatda the bilan keladi.", "The moon is bright tonight.", "Bugun oy yorug'."),
    ],
    "focus_en": "articles",
    "focus_uz": "artikllar",
})
_TOPIC_SPECS.append({
    "id": "prepositions",
    "title": "Prepositions of Time and Place",
    "title_uz": "Vaqt va joy predloglari",
    "level": "A1",
    "prerequisites": [],
    "lesson_ids": ["a1-foundations-u2-l2"],
    "exercise_ids": ["ex-a1-foundations-u2-l2-1", "ex-a1-foundations-u2-l2-2"],
    "summary_uz": "Predloglar joy va vaqt munosabatini bildiradi. In keng joylar, oylar va yillar bilan, on yuzalar, kunlar va sanalar bilan, at esa aniq nuqtalar va soatlar bilan ishlatiladi. Ba'zi iboralar o'ziga xos predlog talab qiladi, shuning uchun ularni butun ibora sifatida o'rganish foydali.",
    "rules_en": [
        "Use in for months, years, seasons and large places.",
        "Use on for days, dates and surfaces.",
        "Use at for clock times and precise points.",
        "Learn fixed phrases such as 'at night' and 'by bus' as chunks.",
    ],
    "formulas": [
        ("Time", "in + month/year; on + day/date; at + time", "We meet at 5 o'clock on Monday.", "Biz dushanba kuni soat beshda uchrashamiz."),
        ("Place", "in + enclosed space; on + surface; at + point", "The book is on the desk.", "Kitob stol ustida."),
        ("Question", "Where/When + be + subject + preposition phrase?", "When is your birthday?", "Tug'ilgan kuningiz qachon?"),
    ],
    "examples": [
        ("The book is on the desk.", "Kitob stol ustida."),
        ("We arrive at 6 o'clock.", "Biz soat oltida yetib kelamiz."),
        ("My birthday is in May.", "Tug'ilgan kunim may oyida."),
        ("The station is near the park.", "Bekat bog' yaqinida."),
    ],
    "mistakes": [
        ("We meet in 5 o'clock.", "We meet at 5 o'clock.", "Aniq soat bilan at ishlatiladi."),
        ("The picture is in the wall.", "The picture is on the wall.", "Yuzada joylashgan narsa uchun on kerak."),
        ("I was born in 12 March.", "I was born on 12 March.", "Sana va kunlar bilan on ishlatiladi."),
    ],
    "exceptions": [
        ("Britancha variant", "Britaniya inglizchasida 'at the weekend' deyiladi; bu shakl dars materiallariga mos.", "We went to the cinema at the weekend.", "Dam olish kunida kinoga bordik."),
    ],
    "focus_en": "prepositions of time and place",
    "focus_uz": "vaqt va joy predloglari",
})
_TOPIC_SPECS.append({
    "id": "past-simple",
    "title": "Past Simple",
    "title_uz": "O'tgan oddiy zamon",
    "level": "A2",
    "prerequisites": ["present-simple"],
    "lesson_ids": ["a2-past-u1-l1"],
    "exercise_ids": ["ex-a2-past-u1-l1-1", "ex-a2-past-u1-l1-2"],
    "summary_uz": "O'tgan oddiy zamon o'tganda aniq vaqt ichida tugagan harakatlarni ifodalaydi. Muntazam fe'llar -ed qo'shimchasini oladi, nomuntazam fe'llar esa alohida ikkinchi shaklga ega. Inkor va savol did yordamida yasaladi, asosiy fe'l esa asosiy shaklda qoladi.",
    "rules_en": [
        "Add -ed to regular verbs and use the second form of irregular verbs.",
        "Use did not + base verb for negatives.",
        "Use Did + subject + base verb for questions.",
        "Use finished time expressions such as yesterday, last week and in 2020.",
    ],
    "formulas": [
        ("Positive", "Subject + verb-ed / irregular", "We visited the museum yesterday.", "Biz kecha muzeyga bordik."),
        ("Negative", "Subject + did not + base verb", "He did not call me last night.", "U kecha menga qo'ng'iroq qilmadi."),
        ("Question", "Did + subject + base verb?", "Did you see the film?", "Filmni ko'rdingizmi?"),
    ],
    "examples": [
        ("I went to the park on Saturday.", "Shanba kuni bog'ga bordim."),
        ("She watched a documentary last night.", "U kecha hujjatli film tomosha qildi."),
        ("Did they arrive before noon?", "Ular tushdan oldin yetib keldimi?"),
        ("He did not answer my message.", "U mening xabarimga javob bermadi."),
    ],
    "mistakes": [
        ("I go to the cinema yesterday.", "I went to the cinema yesterday.", "Aniq o'tgan vaqt bilan o'tgan zamon kerak."),
        ("He didn't went home.", "He did not go home.", "Did not dan keyin fe'l asosiy shaklda bo'ladi."),
        ("Did you watched TV?", "Did you watch TV?", "Did savolida fe'l -ed olmaydi."),
    ],
    "exceptions": [
        ("Nomuntazam fe'llar", "Go, see, take kabi fe'llar -ed olmaydi; ularning ikkinchi shaklini alohida yodlash kerak.", "I went home early.", "Men erta uyga qaytdim."),
    ],
    "focus_en": "the past simple",
    "focus_uz": "o'tgan oddiy zamon",
})
_TOPIC_SPECS.append({
    "id": "past-continuous",
    "title": "Past Continuous",
    "title_uz": "O'tgan davomli zamon",
    "level": "A2",
    "prerequisites": ["past-simple", "present-continuous"],
    "lesson_ids": ["a2-past-u1-l2"],
    "exercise_ids": ["ex-a2-past-u1-l2-1", "ex-a2-past-u1-l2-2"],
    "summary_uz": "O'tgan davomli zamon o'tgan bir paytda davom etayotgan harakatni bildiradi. U was/were va -ing shaklidan tashkil topadi. Ko'pincha u Past Simple bilan birga kelib, fon harakatini va uni uzgan qisqa harakatni ajratib ko'rsatadi.",
    "rules_en": [
        "Use was/were + verb-ing.",
        "Use it for background actions and temporary situations in the past.",
        "Combine with Past Simple: was reading when the phone rang.",
        "Use while for the longer action and when for the interrupting action.",
    ],
    "formulas": [
        ("Positive", "Subject + was/were + verb-ing", "I was cooking when the lights went out.", "Men ovqat pishirayotganda chiroq o'chdi."),
        ("Negative", "Subject + was/were + not + verb-ing", "They were not waiting for us.", "Ular bizni kutmayotgan edi."),
        ("Question", "Was/Were + subject + verb-ing?", "Were you working at six?", "Soat oltida ishlayotgan edingizmi?"),
    ],
    "examples": [
        ("She was walking home when it started to rain.", "U uyga qaytayotganda yomg'ir yog'a boshladi."),
        ("The children were playing in the garden.", "Bolalar bog'da o'ynayotgan edi."),
        ("Was he driving too fast?", "U juda tez mashina haydayotgan edimi?"),
        ("It was getting dark when we left.", "Biz chiqqanimizda qorong'u tushayotgan edi."),
    ],
    "mistakes": [
        ("I was cook when he called.", "I was cooking when he called.", "Was dan keyin -ing shakli kerak."),
        ("They was sleeping.", "They were sleeping.", "They bilan were ishlatiladi."),
        ("While I watched TV, he arrived.", "While I was watching TV, he arrived.", "Davom etayotgan fon harakati uchun Past Continuous kerak."),
    ],
    "exceptions": [
        ("When va while", "While odatda davomli harakatni, when esa uzilgan qisqa harakatni kiritadi.", "While I was reading, the phone rang.", "Men o'qiyotganda telefon jiringladi."),
    ],
    "focus_en": "the past continuous",
    "focus_uz": "o'tgan davomli zamon",
})
_TOPIC_SPECS.append({
    "id": "comparatives",
    "title": "Comparatives and Superlatives",
    "title_uz": "Solishtirish va eng yuqori daraja",
    "level": "A2",
    "prerequisites": ["present-simple"],
    "lesson_ids": ["a2-food-u1-l2"],
    "exercise_ids": ["ex-a2-food-u1-l2-1", "ex-a2-food-u1-l2-2"],
    "summary_uz": "Solishtirish shakli ikki narsani taqqoslab, -er yoki more + than bilan ifodalanadi. Eng yuqori daraja uch qismdan ko'p narsa ichida eng yaxshisini bildiradi va the -est yoki the most bilan yasaladi. Tenglik as + sifatlovchi + as qolipi bilan beriladi, good va bad kabi sifatlovchilarning maxsus shakllari bor.",
    "rules_en": [
        "Use -er + than for short adjectives and more + than for long adjectives.",
        "Use the -est or the most for the highest degree.",
        "Use as + adjective + as for equal comparison.",
        "Learn irregular forms: good-better-best and bad-worse-worst.",
    ],
    "formulas": [
        ("Comparative", "adjective-er/more + than", "This cafe is more expensive than the market.", "Bu kafe bozordan qimmatroq."),
        ("Superlative", "the + adjective-est / the most + adjective", "It is the best bread in the shop.", "Bu do'kondagi eng yaxshi non."),
        ("Equal", "as + adjective + as", "My brother is as tall as me.", "Akam mendan baland, biz teng bo'ylik."),
        ("Question", "Which is more + adjective?", "Which dish is the most popular?", "Qaysi taom eng mashhur?"),
    ],
    "examples": [
        ("This soup is saltier than that one.", "Bu sho'rva undan sho'rrroq."),
        ("It is the best bread in the shop.", "Bu do'kondagi eng yaxshi non."),
        ("My brother is taller than me.", "Akam mendan balandroq."),
        ("The red dress is not as cheap as the blue one.", "Qizil ko'ylak ko'k ko'ylakdek arzon emas."),
    ],
    "mistakes": [
        ("He is more taller than me.", "He is taller than me.", "Qisqa sifatlovchiga -er qo'shiladi, more kerak emas."),
        ("This is the most cheap shirt.", "This is the cheapest shirt.", "Qisqa sifatlovchining eng yuqori shakli -est bilan yasaladi."),
        ("She is as taller as her sister.", "She is as tall as her sister.", "as ... as oralig'ida sifatlovchi asosiy shaklda bo'ladi."),
    ],
    "exceptions": [
        ("Nosoz shakllar", "Good, bad, far kabi sifatlovchilar oddiy -er/-est qoidalariga bo'ysunmaydi.", "This result is better than the last one.", "Bu natija oldingisidan yaxshiroq."),
    ],
    "focus_en": "comparatives and superlatives",
    "focus_uz": "solishtirish va eng yuqori daraja",
})
_TOPIC_SPECS.append({
    "id": "modals",
    "title": "Modal Verbs",
    "title_uz": "Modal fe'llar",
    "level": "A2",
    "prerequisites": ["present-simple", "questions"],
    "lesson_ids": ["a2-travel-u1-l2"],
    "exercise_ids": ["ex-a2-travel-u1-l2-1", "ex-a2-travel-u1-l2-2"],
    "summary_uz": "Modal fe'llar qobiliyat, ruxsat, majburiyat, ehtimol va maslahatni ifodalaydi. Ulardan keyin asosiy fe'l to'siz va -s qo'shimchasiz keladi. Modallar savolda egadan oldin qo'yiladi, inkor shakli esa modalga not qo'shilish bilan yasaladi.",
    "rules_en": [
        "Use can for ability and may/can for permission.",
        "Use must for strong obligation and should for advice.",
        "A modal is followed by the base verb without 'to'.",
        "Modal questions place the modal before the subject.",
    ],
    "formulas": [
        ("Positive", "Subject + modal + base verb", "Passengers must show their tickets.", "Yo'lovchilar chiptalarini ko'rsatishlari shart."),
        ("Negative", "Subject + modal + not + base verb", "You must not miss the last train.", "Oxirgi poyezdni qoldirib qo'ymasligingiz kerak."),
        ("Question", "Modal + subject + base verb?", "Can I borrow your map?", "Xaritatingizni olsam bo'ladimi?"),
    ],
    "examples": [
        ("You should take an umbrella.", "Siz soyabon olishingiz kerak."),
        ("Passengers must show their tickets.", "Yo'lovchilar chiptalarini ko'rsatishlari shart."),
        ("Can I borrow your map?", "Xaritatingizni olsam bo'ladimi?"),
        ("She can speak three languages.", "U uch tilda gapira oladi."),
    ],
    "mistakes": [
        ("She can speaks three languages.", "She can speak three languages.", "Modal fe'ldan keyin asosiy fe'l keladi."),
        ("You must to go now.", "You must go now.", "Must dan keyin to kerak emas."),
        ("Can you to help me?", "Can you help me?", "Savolda ham modal fe'ldan keyin to'siz fe'l keladi."),
    ],
    "exceptions": [
        ("Majburiyat farqi", "Must not taqiqlashni, do not have to esa majburiyat yo'qligini bildiradi.", "You must not park here.", "Bu yerda mashina qo'ymasligingiz kerak."),
    ],
    "focus_en": "modal verbs",
    "focus_uz": "modal fe'llar",
})
_TOPIC_SPECS.append({
    "id": "determiners",
    "title": "Determiners and Quantifiers",
    "title_uz": "Aniqlovchilar va miqdor so'zlari",
    "level": "A2",
    "prerequisites": ["articles"],
    "lesson_ids": ["a2-food-u1-l1"],
    "exercise_ids": ["ex-a2-food-u1-l1-1", "ex-a2-food-u1-l1-2"],
    "summary_uz": "Aniqlovchilar otning qaysi biri yoki qanchaligini ko'rsatadi. Some odatda tasdiq gapda, any savol va inkor gapda ishlatiladi. Much sanalmaydigan otlar bilan, many sanaladigan ko'plik otlar bilan keladi; a lot of esa ikkalasiga ham mos.",
    "rules_en": [
        "Use some in positive sentences and any in most questions and negatives.",
        "Use much with uncountable nouns and many with plural countable nouns.",
        "Use a few with countable plurals and a little with uncountable nouns.",
        "Use this/that with singular nouns and these/those with plurals.",
    ],
    "formulas": [
        ("Positive", "some + plural/countable; a little + uncountable", "I need a little milk and some apples.", "Menga ozgina sut va bir necha olma kerak."),
        ("Negative", "not much + uncountable; not many + plural", "We do not have much time.", "Bizda ko'p vaqt yo'q."),
        ("Question", "How much/many + noun?", "How much rice do you need?", "Qancha guruch kerak?"),
        ("Demonstrative", "This/These + noun", "These tomatoes are fresh.", "Bu pomidorlar yangi."),
    ],
    "examples": [
        ("Would you like some tea?", "Choy ichasizmi?"),
        ("There are a few apples in the bag.", "Xaltada bir necha olma bor."),
        ("I have not got much money.", "Mening ko'p pulim yo'q."),
        ("How many chairs do we need?", "Qancha stul kerak?"),
    ],
    "mistakes": [
        ("I need many rice.", "I need a lot of rice.", "Rice sanalmaydigan ot, many bilan kelmaydi."),
        ("There are a little students here.", "There are a few students here.", "Students sanaladigan ko'plik ot, a few kerak."),
        ("Do you have some bread?", "Do you have any bread?", "Oddiy savolda odatda any ishlatiladi."),
    ],
    "exceptions": [
        ("Istak bildirgan savol", "Taklif yoki iltimosni bildirgan savolda some ishlatiladi.", "Would you like some water?", "Suv ichasizmi?"),
    ],
    "focus_en": "determiners and quantifiers",
    "focus_uz": "aniqlovchilar va miqdor so'zlari",
})
_TOPIC_SPECS.append({
    "id": "used-to-would",
    "title": "Used to and Would for Past Habits",
    "title_uz": "Used to va Would: o'tmish odatlari",
    "level": "B1",
    "prerequisites": ["past-simple"],
    "lesson_ids": ["a2-past-u2-l2"],
    "exercise_ids": ["ex-a2-past-u2-l2-1"],
    "summary_uz": "Used to o'tmishdagi odatlar va o'tgan holatlar haqida gapirishga yordam beradi. Would ko'pincha o'tmishda takrorlangan harakatlar uchun ishlatiladi, lekin holatlarni ifodalashda used to afzal. Inkor va savol shakllarida did use to qolipi qo'llanadi.",
    "rules_en": [
        "Use used to + base verb for past habits and past states.",
        "Use would + base verb for repeated past actions, not usually for states.",
        "Use did not use to and Did ... use to? in negatives and questions.",
        "Do not confuse 'used to do' with 'be used to doing'.",
    ],
    "formulas": [
        ("Positive", "Subject + used to + base verb", "I used to walk to school.", "Men ilgari maktabga yurib borardim."),
        ("Negative", "Subject + did not use to + base verb", "He did not use to live here.", "U ilgari bu yerda yashamagan."),
        ("Question", "Did + subject + use to + base verb?", "Did you use to play football?", "Ilgari futbol o'ynardingizmi?"),
        ("Repeated action", "Subject + would + base verb", "We would visit our grandparents every summer.", "Biz har yoz buvimiznikiga borardik."),
    ],
    "examples": [
        ("I used to live in Samarkand.", "Men ilgari Samarqandda yashaganman."),
        ("She used to have long hair.", "Uning ilgari uzun sochi bor edi."),
        ("We would play in the garden after school.", "Biz maktabdan keyin bog'da o'ynardik."),
        ("Did you use to ride a bicycle?", "Ilgari velosiped minardingizmi?"),
    ],
    "mistakes": [
        ("I am used to live here.", "I used to live here.", "O'tmish odati uchun used to + asosiy fe'l kerak."),
        ("He didn't used to smoke.", "He did not use to smoke.", "Did dan keyin used emas, use keladi."),
        ("She would be very shy when she was a child.", "She used to be very shy when she was a child.", "Holat bildirganda would emas, used to ishlatiladi."),
    ],
    "exceptions": [
        ("Be used to doing", "Bu ibora 'biror ishga odatlangan bo'lish' degan ma'noni beradi va gerund oladi.", "I am used to getting up early.", "Men erta turishga odatlanganman."),
    ],
    "focus_en": "used to and would",
    "focus_uz": "used to va would",
})
_TOPIC_SPECS.append({
    "id": "present-perfect",
    "title": "Present Perfect",
    "title_uz": "Hozirgi tugallangan zamon",
    "level": "B1",
    "prerequisites": ["past-simple"],
    "lesson_ids": ["b1-experience-u1-l1"],
    "exercise_ids": ["ex-b1-experience-u1-l1-1", "ex-b1-experience-u1-l1-2"],
    "summary_uz": "Hozirgi tugallangan zamon o'tgan tajriba va uning hozirgi natijasini bog'laydi. U have/has va o'tgan participle shaklidan tashkil topadi. Ever, never, already, yet va just kabi so'zlar bilan keladi, lekin yesterday kabi tugallangan vaqt iboralari bilan ishlatilmaydi.",
    "rules_en": [
        "Use have/has + past participle.",
        "Use it for life experience and present results.",
        "Use ever, never, already, yet and just with this tense.",
        "Do not use it with finished time expressions such as yesterday or last year.",
    ],
    "formulas": [
        ("Positive", "Subject + have/has + past participle", "I have visited three countries.", "Men uch mamlakatda bo'lganman."),
        ("Negative", "Subject + have/has not + past participle", "She has never tried sushi.", "U hech qachon sushi tatib ko'rmagan."),
        ("Question", "Have/Has + subject + past participle?", "Have you finished the report yet?", "Hisobotni allaqachon tugatdingizmi?"),
    ],
    "examples": [
        ("We have already booked the tickets.", "Biz chiptalarni allaqachon bron qildik."),
        ("He has worked here since 2020.", "U bu yerda 2020-yildan beri ishlaydi."),
        ("Have you ever ridden a horse?", "Siz hech qachon ot minib ko'rganmisiz?"),
        ("She has lost her keys.", "U kalitlarini yo'qotib qo'ygan."),
    ],
    "mistakes": [
        ("I have seen him yesterday.", "I saw him yesterday.", "Yesterday kabi aniq vaqt bilan Past Simple ishlatiladi."),
        ("She have gone home.", "She has gone home.", "She bilan has keladi."),
        ("Have you ever went there?", "Have you ever been there?", "Have dan keyin past participle shakli kerak."),
    ],
    "exceptions": [
        ("Been va gone", "Have been to deganda borib qaytish, have gone to deganda esa ketish va hali qaytmaslik nazarda tutiladi.", "She has gone to London.", "U Londonga ketgan, hali qaytmadi."),
    ],
    "focus_en": "the present perfect",
    "focus_uz": "hozirgi tugallangan zamon",
})
_TOPIC_SPECS.append({
    "id": "present-perfect-continuous",
    "title": "Present Perfect Continuous",
    "title_uz": "Hozirgi tugallangan davomli zamon",
    "level": "B1",
    "prerequisites": ["present-perfect", "present-continuous"],
    "lesson_ids": ["b1-experience-u1-l2"],
    "exercise_ids": ["ex-b1-experience-u1-l2-1", "ex-b1-experience-u1-l2-2"],
    "summary_uz": "Hozirgi tugallangan davomli zamon o'tmishdan hozirgacha davom etgan harakatning uzunligini ta'kidlaydi. U have/has been va -ing shaklidan tashkil topadi. For davr miqdorini, since esa boshlang'ich nuqtani bildiradi; natija hozir ham ko'rinib turishi mumkin.",
    "rules_en": [
        "Use have/has been + verb-ing.",
        "Use for + period and since + starting point.",
        "Use it for temporary repeated actions and visible present results.",
        "Stative verbs usually take the present perfect instead.",
    ],
    "formulas": [
        ("Positive", "Subject + have/has been + verb-ing", "She has been studying all morning.", "U butun ertalab o'qib kelmoqda."),
        ("Negative", "Subject + have/has not been + verb-ing", "They have not been waiting long.", "Ular uzoq kutmadilar."),
        ("Question", "Have/Has + subject + been + verb-ing?", "How long have you been learning English?", "Ingliz tilini qancha vaqtdan beri o'rganyapsiz?"),
    ],
    "examples": [
        ("I have been working here for six months.", "Men bu yerda olti oydan beri ishlayapman."),
        ("It has been raining since early morning.", "Ertalabdan beri yomg'ir yog'ib kelmoqda."),
        ("Have you been sleeping well lately?", "So'nggi paytlarda yaxshi uxlayapsizmi?"),
        ("He is tired because he has been running.", "U charchagan, chunki yugurib kelmoqda."),
    ],
    "mistakes": [
        ("I have been study for two hours.", "I have been studying for two hours.", "Been dan keyin -ing shakli kerak."),
        ("He has been knowing her for years.", "He has known her for years.", "Know kabi holat fe'llari odatda continuous shaklda kelmaydi."),
        ("I am studying English since 2021.", "I have been studying English since 2021.", "Since bilan boshlangan davomli harakat uchun Present Perfect Continuous kerak."),
    ],
    "exceptions": [
        ("Natijaga e'tibor", "Agar faqat natija muhim bo'lsa, Present Perfect ishlatiladi: I have painted the room.", "I have painted the room.", "Men xonani bo'yab qo'ydim."),
    ],
    "focus_en": "the present perfect continuous",
    "focus_uz": "hozirgi tugallangan davomli zamon",
})
_TOPIC_SPECS.append({
    "id": "future-forms",
    "title": "Future Forms Overview",
    "title_uz": "Kelajak shakllari umumiy ko'rinishi",
    "level": "B1",
    "prerequisites": ["present-simple", "present-continuous"],
    "lesson_ids": ["b1-future-u1-l1"],
    "exercise_ids": ["ex-b1-future-u1-l1-1", "ex-b1-future-u1-l1-2"],
    "summary_uz": "Kelajakni ifodalash uchun bir necha shakl ishlatiladi va ularning ma'nosi farqlanadi. Going to reja va dalilga asoslangan bashoratni, Present Continuous qat'iy shaxsiy kelishuvni, will esa shu daqiqada qaror va oddiy bashoratni bildiradi. Present Simple jadval va dasturlarga mos keladi.",
    "rules_en": [
        "Use going to for plans and intentions.",
        "Use the present continuous for fixed arrangements with other people.",
        "Use will for instant decisions, promises and general predictions.",
        "Use the present simple for timetables and schedules.",
    ],
    "formulas": [
        ("Plan", "am/is/are going to + base verb", "We are going to move next month.", "Biz kelasi oy ko'chmoqchimiz."),
        ("Arrangement", "am/is/are + verb-ing", "We are meeting the manager today.", "Biz bugun menejer bilan uchrashamiz."),
        ("Instant decision", "will + base verb", "I will answer the phone.", "Men telefonni javob beraman."),
        ("Timetable", "present simple", "The train leaves at 8:15.", "Poyezd soat 8:15 da jo'naydi."),
    ],
    "examples": [
        ("I think it will rain this evening.", "Oqshom yomg'ir yog'adi deb o'ylayman."),
        ("The train leaves at 8:15 tomorrow.", "Poyezd ertaga soat 8:15 da jo'naydi."),
        ("Are you meeting the manager today?", "Bugun menejer bilan uchrashyapsizmi?"),
        ("Look at the clouds! It is going to rain.", "Bulutlarga qarang! Yomg'ir yog'moqchi."),
    ],
    "mistakes": [
        ("I will go to London next week, I already bought the ticket.", "I am going to London next week, I already bought the ticket.", "Chipta sotib olingan bo'lsa, bu qat'iy kelishuv."),
        ("I think she is going to be late. I just decided.", "I think she will be late. I just decided.", "Shu daqiqada qilingan qaror uchun will ishlatiladi."),
        ("The train will leave at 8:15 according to the timetable.", "The train leaves at 8:15 according to the timetable.", "Jadval uchun Present Simple kerak."),
    ],
    "exceptions": [
        ("Dalil asosida bashorat", "Ko'rinib turgan dalil bo'lsa, will emas, going to ishlatiladi.", "Look at the clouds! It is going to rain.", "Bulutlarga qarang! Yomg'ir yog'moqchi."),
    ],
    "focus_en": "future forms",
    "focus_uz": "kelajak shakllari",
})
_TOPIC_SPECS.append({
    "id": "future-simple",
    "title": "Future Simple (will)",
    "title_uz": "Oddiy kelajak zamon (will)",
    "level": "B1",
    "prerequisites": ["future-forms"],
    "lesson_ids": ["b1-future-u1-l1"],
    "exercise_ids": ["ex-b1-future-u1-l1-1", "ex-b1-future-u1-l1-2"],
    "summary_uz": "Oddiy kelajak zamon will va asosiy fe'ldan tashkil topadi. U ko'pincha shu daqiqada qilingan qarorlar, va'da, oddiy bashorat va takliflarni ifodalaydi. I think, probably, maybe kabi iboralar bilan keng keladi, inkor shakli esa will not yoki won't bo'ladi.",
    "rules_en": [
        "Use will + base verb.",
        "Use it for instant decisions, promises and predictions.",
        "Use will not/won't for negatives and Will + subject for questions.",
        "After 'I think' and 'probably', will is the usual choice.",
    ],
    "formulas": [
        ("Positive", "Subject + will + base verb", "I will call you tomorrow.", "Men ertaga sizga qo'ng'iroq qilaman."),
        ("Negative", "Subject + will not + base verb", "I will not be late.", "Men kechikmayman."),
        ("Question", "Will + subject + base verb?", "Will you help me with the report?", "Hisobotda menga yordam berasizmi?"),
    ],
    "examples": [
        ("I think it will rain tonight.", "Bugun oqshom yomg'ir yog'adi deb o'ylayman."),
        ("I will answer the door.", "Men eshikni javob beraman."),
        ("She will probably arrive late.", "U ehtimol kechikib keladi."),
        ("Will you be at the meeting?", "Yig'ilishda bo'lasizmi?"),
    ],
    "mistakes": [
        ("I will to call you.", "I will call you.", "Will dan keyin to kerak emas."),
        ("He wills be here soon.", "He will be here soon.", "Will shaxsga qarab o'zgarmaydi."),
        ("I think it is going to rain probably.", "I think it will probably rain.", "Probably bilan odatda will ishlatiladi."),
    ],
    "exceptions": [
        ("Qaror vaqti", "Agar qaror oldindan tuzilgan bo'lsa, going to mos keladi.", "I am going to call her later; I decided this morning.", "Unga kechirish uchun qo'ng'iroq qilmoqchiman; buni ertalab hal qildim."),
    ],
    "focus_en": "the future simple",
    "focus_uz": "oddiy kelajak zamon",
})
_TOPIC_SPECS.append({
    "id": "future-continuous",
    "title": "Future Continuous",
    "title_uz": "Kelajak davomli zamon",
    "level": "B1",
    "prerequisites": ["future-forms", "present-continuous"],
    "lesson_ids": ["b1-future-u1-l1"],
    "exercise_ids": ["ex-b1-future-u1-l1-1", "ex-b1-future-u1-l1-2"],
    "summary_uz": "Kelajak davomli zamon will be va -ing shaklidan tashkil topadi. U kelajakdagi bir paytda davom etayotgan harakatni yoki oldindan rejalashtirilgan voqeani bildiradi. Ko'pincha at this time tomorrow yoki between six and seven kabi vaqt iboralari bilan keladi.",
    "rules_en": [
        "Use will be + verb-ing.",
        "Use it for an action in progress at a future time.",
        "It can describe fixed future arrangements politely.",
        "Use will not be + verb-ing for negatives.",
    ],
    "formulas": [
        ("Positive", "Subject + will be + verb-ing", "I will be working at nine tomorrow.", "Ertaga soat to'qqizda ishlayotgan bo'laman."),
        ("Negative", "Subject + will not be + verb-ing", "They will not be waiting for us.", "Ular bizni kutmayotgan bo'lishadi."),
        ("Question", "Will + subject + be + verb-ing?", "Will you be travelling this weekend?", "Bu dam olish kuni sayohat qilayotgan bo'lasizmi?"),
    ],
    "examples": [
        ("This time next week, I will be lying on a beach.", "Kelasi hafta shu vaqtda men sohilda yotgan bo'laman."),
        ("The team will be testing the system all day.", "Jamoa butun kun tizimni sinab chiqadi."),
        ("Will you be using the car tonight?", "Bugun oqshom mashinadan foydalanayotgan bo'lasizmi?"),
        ("I will not be attending the meeting.", "Men yig'ilishda qatnashmayotgan bo'laman."),
    ],
    "mistakes": [
        ("I will be work tomorrow.", "I will be working tomorrow.", "Be dan keyin -ing shakli kerak."),
        ("I will working at nine.", "I will be working at nine.", "Davomli shaklda will be + -ing zarur."),
        ("Will you be know the answer?", "Will you know the answer?", "Know kabi holat fe'llari odatda continuous shaklda kelmaydi."),
    ],
    "exceptions": [
        ("Holat fe'llari", "Believe, own, know kabi fe'llar odatda Future Continuous emas, Future Simple bilan ishlatiladi.", "I will know the answer tomorrow.", "Ertaga javobni bilaman."),
    ],
    "focus_en": "the future continuous",
    "focus_uz": "kelajak davomli zamon",
})
_TOPIC_SPECS.append({
    "id": "future-perfect",
    "title": "Future Perfect",
    "title_uz": "Kelajak tugallangan zamon",
    "level": "B2",
    "prerequisites": ["future-simple", "present-perfect"],
    "lesson_ids": ["b1-future-u1-l1"],
    "exercise_ids": ["ex-b1-future-u1-l1-1", "ex-b1-future-u1-l1-2"],
    "summary_uz": "Kelajak tugallangan zamon will have va o'tgan participle shaklidan tashkil topadi. U kelajakdagi ma'lum bir nuqtagacha tugagan bo'ladigan harakatni bildiradi. By, before va by the time kabi iboralar bu zamonning asosiy ko'rsatkichlaridir.",
    "rules_en": [
        "Use will have + past participle.",
        "Use it to say that something will be completed before a future point.",
        "Use by or by the time to introduce the future deadline.",
        "Form negatives with will not have + past participle.",
    ],
    "formulas": [
        ("Positive", "Subject + will have + past participle", "I will have finished the report by Friday.", "Jumagacha hisobotni tugatgan bo'laman."),
        ("Negative", "Subject + will not have + past participle", "They will not have arrived by then.", "Ular o'sha paytgacha yetib kelmagan bo'lishadi."),
        ("Question", "Will + subject + have + past participle?", "Will you have completed the course by June?", "Iyungacha kursni tugatgan bo'lasizmi?"),
    ],
    "examples": [
        ("By next year, she will have graduated.", "Kelasi yilga u universitetni tugatgan bo'ladi."),
        ("We will have left before you arrive.", "Siz kelguningizcha biz ketgan bo'lamiz."),
        ("Will they have finished the work by Monday?", "Dushanbagacha ishni tugatgan bo'lishadimi?"),
        ("I will not have forgotten your advice.", "Men sizning maslahatingizni unutmagan bo'laman."),
    ],
    "mistakes": [
        ("I will have finish the work.", "I will have finished the work.", "Have dan keyin past participle kerak."),
        ("I will finished the work by Friday.", "I will have finished the work by Friday.", "Kelajak tugallangan zamon will have + participle talab qiladi."),
        ("By Friday I will finish it.", "By Friday I will have finished it.", "By bilan tugallash ma'nosi Future Perfectni talab qiladi."),
    ],
    "exceptions": [
        ("By va until", "By tugallash vaqtini, until esa davom etish chegarasini bildiradi.", "I will have sent the email by five.", "Men xatni beshgacha yuborgan bo'laman."),
    ],
    "focus_en": "the future perfect",
    "focus_uz": "kelajak tugallangan zamon",
})
_TOPIC_SPECS.append({
    "id": "future-perfect-continuous",
    "title": "Future Perfect Continuous",
    "title_uz": "Kelajak tugallangan davomli zamon",
    "level": "B2",
    "prerequisites": ["future-perfect", "present-perfect-continuous"],
    "lesson_ids": ["b1-future-u1-l1"],
    "exercise_ids": ["ex-b1-future-u1-l1-1", "ex-b1-future-u1-l1-2"],
    "summary_uz": "Kelajak tugallangan davomli zamon will have been va -ing shaklidan tashkil topadi. U bir harakatning kelajakdagi nuqtagacha qancha davom etganligini ta'kidlaydi. For va since bilan keladi, ko'pincha natija yoki charchash kabi ko'rinadigan holat bilan bog'lanadi.",
    "rules_en": [
        "Use will have been + verb-ing.",
        "Emphasise duration up to a point in the future.",
        "Use for + period and since + starting point.",
        "Avoid this form with stative verbs such as know and own.",
    ],
    "formulas": [
        ("Positive", "Subject + will have been + verb-ing", "By June, I will have been working here for five years.", "Iyungacha bu yerda besh yil ishlagan bo'laman."),
        ("Negative", "Subject + will not have been + verb-ing", "They will not have been waiting long.", "Ular uzoq kutmagan bo'lishadi."),
        ("Question", "Will + subject + have been + verb-ing?", "How long will you have been studying by then?", "O'sha paytgacha qancha vaqt o'qigan bo'lasiz?"),
    ],
    "examples": [
        ("By next month, she will have been teaching for ten years.", "Kelasi oyga u o'n yil o'qituvchilik qilgan bo'ladi."),
        ("We will have been driving for six hours by the time we arrive.", "Yetib kelganimizda olti soat mashina haydagan bo'lamiz."),
        ("Will you have been working here long by then?", "O'sha paytgacha bu yerda uzoq ishlagan bo'lasizmi?"),
        ("He will be tired because he will have been repairing the roof all day.", "U charchagan bo'ladi, chunki butun kun tom ta'mirlagan bo'ladi."),
    ],
    "mistakes": [
        ("I will have been work here for a year.", "I will have been working here for a year.", "Been dan keyin -ing shakli kerak."),
        ("I will have working here for a year.", "I will have been working here for a year.", "Davomli shaklda have been + -ing zarur."),
        ("She will have been knowing him for years.", "She will have known him for years.", "Know holat fe'li bo'lib, odatda continuous shaklda kelmaydi."),
    ],
    "exceptions": [
        ("Davomiylik va natija", "Agar faqat tugallash natijasi muhim bo'lsa, Future Perfect ishlatiladi.", "I will have written three reports by Friday.", "Jumagacha uchta hisobot yozgan bo'laman."),
    ],
    "focus_en": "the future perfect continuous",
    "focus_uz": "kelajak tugallangan davomli zamon",
})
_TOPIC_SPECS.append({
    "id": "past-perfect",
    "title": "Past Perfect",
    "title_uz": "O'tgan tugallangan zamon",
    "level": "B2",
    "prerequisites": ["past-simple", "present-perfect"],
    "lesson_ids": ["b2-advanced-grammar-u1-l1"],
    "exercise_ids": ["ex-b2-advanced-grammar-u1-l1-1", "ex-b2-advanced-grammar-u1-l1-2"],
    "summary_uz": "O'tgan tugallangan zamon had va o'tgan participle shaklidan tashkil topadi. U o'tganda bir harakat ikkinchi harakatdan oldin tugaganligini ko'rsatadi. Ko'pincha Past Simple bilan birga, shuningdek already, never, just, before va after kabi so'zlar bilan ishlatiladi.",
    "rules_en": [
        "Use had + past participle.",
        "Use it for the earlier of two past actions.",
        "Combine it with Past Simple for the later action.",
        "In questions, had comes before the subject.",
    ],
    "formulas": [
        ("Positive", "Subject + had + past participle", "She had left before I arrived.", "Men yetib kelgunimcha u ketgan edi."),
        ("Negative", "Subject + had not + past participle", "They had not seen the message.", "Ular xabarni ko'rmagan edi."),
        ("Question", "Had + subject + past participle?", "Had you finished dinner when he called?", "U qo'ng'iroq qilganda siz kechki ovqatni tugatgan edingizmi?"),
    ],
    "examples": [
        ("When we got to the station, the train had already gone.", "Biz bekatga yetib kelganimizda poyezd allaqachon ketgan edi."),
        ("I realised that I had lost my keys.", "Kalitlarimni yo'qotganimni angladim."),
        ("Had she told you about the change?", "U o'zgarish haqida sizga aytganmidi?"),
        ("The film had started before we sat down.", "Biz o'tirishdan oldin film boshlangan edi."),
    ],
    "mistakes": [
        ("When I arrived, the film already started.", "When I arrived, the film had already started.", "Oldin tugagan harakat uchun Past Perfect kerak."),
        ("He had finish his work.", "He had finished his work.", "Had dan keyin past participle kerak."),
        ("Did you had seen him before?", "Had you seen him before?", "Past Perfect savolida had boshlovchi bo'ladi."),
    ],
    "exceptions": [
        ("After va before", "After va before bilan vaqt tartibi aniq bo'lsa, ba'zan Past Simple ham ishlatiladi.", "After he left, I called her.", "U ketgandan keyin menga qo'ng'iroq qildim."),
    ],
    "focus_en": "the past perfect",
    "focus_uz": "o'tgan tugallangan zamon",
})
_TOPIC_SPECS.append({
    "id": "past-perfect-continuous",
    "title": "Past Perfect Continuous",
    "title_uz": "O'tgan tugallangan davomli zamon",
    "level": "B2",
    "prerequisites": ["past-perfect", "past-continuous"],
    "lesson_ids": ["b2-advanced-grammar-u1-l2"],
    "exercise_ids": ["ex-b2-advanced-grammar-u1-l2-1", "ex-b2-advanced-grammar-u1-l2-2"],
    "summary_uz": "O'tgan tugallangan davomli zamon had been va -ing shaklidan tashkil topadi. U o'tgan bir nuqtagacha davom etgan harakatning uzunligini yoki uning natijasini ta'kidlaydi. For va since bilan keng keladi, ko'pincha o'tgan paytdagi charchash, namlik yoki boshqa ko'rinadigan natijani tushuntiradi.",
    "rules_en": [
        "Use had been + verb-ing.",
        "Emphasise duration before a past moment.",
        "Use for + period and since + starting point.",
        "Use it for causes of visible past results.",
    ],
    "formulas": [
        ("Positive", "Subject + had been + verb-ing", "She had been waiting for an hour when the bus came.", "Avtobus kelganda u bir soat kutgan edi."),
        ("Negative", "Subject + had not been + verb-ing", "They had not been working there long.", "Ular u yerda uzoq ishlamagan edi."),
        ("Question", "Had + subject + been + verb-ing?", "Had you been sleeping before the call?", "Qo'ng'iroq qilinishidan oldin uxlayotgan edingizmi?"),
    ],
    "examples": [
        ("He was tired because he had been studying all night.", "U charchagan edi, chunki butun oqshom o'qigan edi."),
        ("It had been raining for hours when we left.", "Biz chiqqanimizda bir necha soat yomg'ir yog'ayotgan edi."),
        ("How long had you been waiting there?", "U yerda qancha vaqt kutgandingiz?"),
        ("She had been cooking before guests arrived.", "Mehmonlar kelishidan oldin u ovqat pishirayotgan edi."),
    ],
    "mistakes": [
        ("She had waiting for an hour.", "She had been waiting for an hour.", "Had dan keyin been va -ing shakli kerak."),
        ("They had been work since morning.", "They had been working since morning.", "Been dan keyin -ing shakli keladi."),
        ("When I arrived he was waiting for two hours.", "When I arrived he had been waiting for two hours.", "O'tgan nuqtagacha davom etgan harakat uchun Past Perfect Continuous kerak."),
    ],
    "exceptions": [
        ("Holat fe'llari", "Know, own, believe kabi fe'llar odatda bu zamonda ishlatilmaydi.", "He had known her for years.", "U uni yillar davomida taniy edi."),
    ],
    "focus_en": "the past perfect continuous",
    "focus_uz": "o'tgan tugallangan davomli zamon",
})
_TOPIC_SPECS.append({
    "id": "conditionals",
    "title": "Conditionals (Zero to Mixed)",
    "title_uz": "Shartli gaplar (nol va aralash)",
    "level": "B2",
    "prerequisites": ["present-simple", "future-forms", "past-simple", "past-perfect"],
    "lesson_ids": ["b1-future-u1-l2"],
    "exercise_ids": ["ex-b1-future-u1-l2-1", "ex-b1-future-u1-l2-2"],
    "summary_uz": "Shartli gaplar shart va natijani bog'laydi. Nol shartli umumiy faktlarni, birinchi shartli real kelajakni, ikkinchi shartli xayoliy hozirgi yoki kelajakni, uchinchi shartli esa o'tgandagi xayoliy natijani bildiradi. Aralash shartli gaplarda shart o'tganga, natija esa hozirga tegishli bo'lishi mumkin.",
    "rules_en": [
        "Zero: If + present, present.",
        "First: If + present, will + base verb.",
        "Second: If + past, would + base verb; use 'were' for hypothetical 'be'.",
        "Third: If + had done, would have done.",
        "Mixed: If + had done, would + base verb for a present result.",
    ],
    "formulas": [
        ("Zero", "If + present, present", "If you heat water to 100 degrees, it boils.", "Suvni 100 darajaga qizdirsangiz, u qaynaydi."),
        ("First", "If + present, will + base verb", "If we leave now, we will catch the train.", "Agar hozir chiqsak, poyezdga ulguramiz."),
        ("Second", "If + past, would + base verb", "If I were you, I would accept the offer.", "Sening o'rningda bo'lsam, taklifni qabul qilardim."),
        ("Third", "If + had done, would have done", "If I had known, I would not have come.", "Bilganimda kelmagan bo'lardim."),
        ("Mixed", "If + had done, would + base verb", "If I had studied medicine, I would be a doctor now.", "Tibbiyotni o'qiganimda hozir shifokor bo'lardim."),
    ],
    "examples": [
        ("If it rains, we will stay at home.", "Agar yomg'ir yog'sa, uyda qolamiz."),
        ("If I were you, I would accept the offer.", "Sening o'rningda bo'lsam, taklifni qabul qilardim."),
        ("If she had told me, I would have helped.", "U menga aytganida men yordam bergan bo'lardim."),
        ("If he had slept well, he would not be tired now.", "U yaxshi uxlaganida hozir charchagan bo'lmas edi."),
    ],
    "mistakes": [
        ("If it will rain, we will stay home.", "If it rains, we will stay home.", "If bandida odatda hozirgi zamon ishlatiladi."),
        ("If I would have time, I would come.", "If I had time, I would come.", "Ikkinchi shartli shart qismida o'tgan zamon kerak."),
        ("If I had known, I would came.", "If I had known, I would have come.", "Uchinchi shartli natijada would have + participle kerak."),
    ],
    "exceptions": [
        ("Unless", "Unless 'if ... not' degan ma'noni beradi va odatda inkor bilan birga ishlatilmaydi.", "Unless you hurry, you will miss the bus.", "Shoshilmasangiz, avtobusga ulgurmayasiz."),
    ],
    "focus_en": "conditionals",
    "focus_uz": "shartli gaplar",
})
_TOPIC_SPECS.append({
    "id": "passive-voice",
    "title": "Passive Voice",
    "title_uz": "Passiv sifat",
    "level": "B2",
    "prerequisites": ["past-simple", "present-perfect"],
    "lesson_ids": ["b2-advanced-grammar-u2-l1"],
    "exercise_ids": ["ex-b2-advanced-grammar-u2-l1-1", "ex-b2-advanced-grammar-u2-l1-2"],
    "summary_uz": "Passiv sifat harakat bajaruvchisi muhim bo'lmaganda, noma'lum bo'lganda yoki jarayonga e'tibor qaratilganda ishlatiladi. U be fe'li va o'tgan participle shaklidan tashkil topadi; zamon be fe'li bilan ifodalanadi. Faol gapning to'ldiruvchisi passiv gapning egasiga aylanadi, bajaruvchi esa by bilan qo'shilishi mumkin.",
    "rules_en": [
        "Use be + past participle in all tenses.",
        "The object of the active sentence becomes the passive subject.",
        "Add by + agent only when the doer is important.",
        "Only transitive verbs normally form the passive.",
    ],
    "formulas": [
        ("Positive", "Subject + be + past participle", "English is spoken in many countries.", "Ingliz tili ko'p mamlakatlarda gapiriladi."),
        ("Negative", "Subject + be + not + past participle", "The documents were not signed.", "Hujjatlar imzolanmagan."),
        ("Question", "Be + subject + past participle?", "Was the meeting cancelled?", "Yig'ilish bekor qilinganmidi?"),
        ("With agent", "Subject + be + past participle + by + agent", "The window was broken by the wind.", "Deraza shamol tomonidan sindirilgan."),
    ],
    "examples": [
        ("The bridge was built in 1995.", "Ko'prik 1995-yilda qurilgan."),
        ("The report will be finished tomorrow.", "Hisobot ertaga tugatiladi."),
        ("The letter was written by him.", "Xat u tomonidan yozilgan."),
        ("The room is cleaned every day.", "Xona har kuni tozalanadi."),
    ],
    "mistakes": [
        ("The letter was wrote by him.", "The letter was written by him.", "Passivda past participle shakli kerak."),
        ("The room is clean every day.", "The room is cleaned every day.", "Harakat uchun be + past participle kerak."),
        ("The book was written by she.", "The book was written by her.", "By dan keyin ob'ekt shakli ishlatiladi."),
    ],
    "exceptions": [
        ("O'timsiz fe'llar", "Happen, arrive, sleep kabi o'timsiz fe'llar odatda passiv hosil qilmaydi.", "The accident happened yesterday.", "Baxtsiz hodisa kecha sodir bo'ldi."),
    ],
    "focus_en": "the passive voice",
    "focus_uz": "passiv sifat",
})
_TOPIC_SPECS.append({
    "id": "reported-speech",
    "title": "Reported Speech",
    "title_uz": "Bilvosita nutq",
    "level": "B2",
    "prerequisites": ["past-simple", "present-perfect"],
    "lesson_ids": ["b2-advanced-grammar-u2-l2"],
    "exercise_ids": ["ex-b2-advanced-grammar-u2-l2-1", "ex-b2-advanced-grammar-u2-l2-2"],
    "summary_uz": "Bilvosita nutqda boshqa birovning so'zini to'g'ridan-to'g'ri iqtibos qilmasdan yetkazamiz. Agar asosiy fe'l o'tgan zamonda bo'lsa, zamonlar odatda bir qadam orqaga siljiydi. Olmoshlar, vaqt va joy iboralari ham vaziyatga qarab o'zgaradi, savollar esa to'g'ri gap tartibida beriladi.",
    "rules_en": [
        "Shift present to past when the reporting verb is past.",
        "Change pronouns and time expressions: today -> that day, here -> there.",
        "Use ask/wonder for questions and tell/asked for instructions.",
        "Reported questions use statement word order, not do/does support.",
    ],
    "formulas": [
        ("Statement", "He said (that) + clause", "She said that she was tired.", "U charchaganligini aytdi."),
        ("Question", "She asked if/whether + clause", "They asked where we lived.", "Ular qayerda yashashimizni so'rashdi."),
        ("Instruction", "He told/asked me to + base verb", "He told me to close the door.", "U menga eshikni yopishni buyurdi."),
    ],
    "examples": [
        ("He said that he was busy.", "U banda ekanligini aytdi."),
        ("She asked if I liked tea.", "U mendan choy yoqtirishimni so'radi."),
        ("They told us to wait outside.", "Ular bizga tashqarida kutishni aytdi."),
        ("He said that he had finished the work.", "U ishni tugatganligini aytdi."),
    ],
    "mistakes": [
        ("He said that he is tired.", "He said that he was tired.", "Asosiy fe'l o'tgan zamon bo'lsa, zamon siljiydi."),
        ("She asked where do I live.", "She asked where I lived.", "Bilvosita savolda so'roq tartibi bo'lmaydi."),
        ("He told me close the window.", "He told me to close the window.", "Tell + object + to infinitive kerak."),
    ],
    "exceptions": [
        ("Siljish shart emas", "Agar ma'lumot hali ham haqiqat bo'lsa yoki asosiy fe'l hozirgi zamonda bo'lsa, zamon o'zgarmasligi mumkin.", "She says that she is ready.", "U tayyor ekanligini aytyapti."),
    ],
    "focus_en": "reported speech",
    "focus_uz": "bilvosita nutq",
})
_TOPIC_SPECS.append({
    "id": "gerunds",
    "title": "Gerunds",
    "title_uz": "Gerundlar",
    "level": "B1",
    "prerequisites": ["present-simple"],
    "lesson_ids": ["b1-work-u2-l2"],
    "exercise_ids": ["ex-b1-work-u2-l2-1", "ex-b1-work-u2-l2-2"],
    "summary_uz": "Gerund fe'ldan yasalgan va ot vazifasini bajaradigan -ing shaklidir. U fe'l to'ldiruvchisi, egasi yoki predlogdan keyin kelishi mumkin. Enjoy, avoid, mind va suggest kabi fe'llar gerundni talab qiladi, predloglardan keyin esa har doim -ing shakli ishlatiladi.",
    "rules_en": [
        "A gerund is the -ing form used as a noun.",
        "Use gerunds after enjoy, avoid, mind, suggest and practise.",
        "Use a gerund after prepositions: thank you for helping.",
        "A gerund can be the subject of a sentence: Reading is useful.",
    ],
    "formulas": [
        ("Object", "verb + verb-ing", "I enjoy reading reports.", "Men hisobotlarni o'qishni yoqtiraman."),
        ("After preposition", "preposition + verb-ing", "He is good at solving problems.", "U muammolarni hal qilishda yaxshi."),
        ("Subject", "Verb-ing + singular verb", "Swimming is good exercise.", "Suzish yaxshi mashq."),
    ],
    "examples": [
        ("She suggested taking a short break.", "U qisqa tanaffus olishni taklif qildi."),
        ("I enjoy reading reports.", "Men hisobotlarni o'qishni yoqtiraman."),
        ("He avoided answering the question.", "U savolga javob berishdan qochdi."),
        ("Reading before sleep helps me relax.", "Uyqu oldidan o'qish menga dam beradi."),
    ],
    "mistakes": [
        ("I enjoy to read.", "I enjoy reading.", "Enjoy dan keyin gerund keladi."),
        ("He avoided to answer the question.", "He avoided answering the question.", "Avoid dan keyin -ing shakli kerak."),
        ("Thank you for help me.", "Thank you for helping me.", "Predlogdan keyin gerund ishlatiladi."),
    ],
    "exceptions": [
        ("Go + gerund", "Go bilan ko'plab dam olish harakatlari gerund shaklida keladi.", "We go swimming every Saturday.", "Biz har shanba suzamiz."),
    ],
    "focus_en": "gerunds",
    "focus_uz": "gerundlar",
})
_TOPIC_SPECS.append({
    "id": "infinitives",
    "title": "Infinitives",
    "title_uz": "Infinitivlar",
    "level": "B1",
    "prerequisites": ["present-simple"],
    "lesson_ids": ["b1-work-u2-l2"],
    "exercise_ids": ["ex-b1-work-u2-l2-1", "ex-b1-work-u2-l2-2"],
    "summary_uz": "Infinitiv odatda to va asosiy fe'ldan tashkil topadi. U maqsad, niyat, kelajak rejasi va ba'zi fe'llarning to'ldiruvchisi sifatida ishlatiladi. Decide, want, hope, plan va agree kabi fe'llar infinitiv oladi; infinitivning inkor shakli not to + fe'l bo'ladi.",
    "rules_en": [
        "Use to + base verb as the full infinitive.",
        "Use infinitives after want, decide, hope, plan and agree.",
        "Use the infinitive of purpose: I study to pass the exam.",
        "Form the negative as not to + base verb.",
    ],
    "formulas": [
        ("Object", "verb + to + base verb", "We hope to finish the project soon.", "Biz loyihani tez orada tugatishni umid qilamiz."),
        ("Negative", "verb + not to + base verb", "He decided not to attend the meeting.", "U yig'ilishda qatnashmaslikka qaror qildi."),
        ("Purpose", "to + base verb", "She went there to meet the manager.", "U menejer bilan uchrashish uchun u yerga bordi."),
    ],
    "examples": [
        ("She decided to buy a new laptop.", "U yangi noutbuk sotib olishga qaror qildi."),
        ("We hope to finish the project soon.", "Biz loyihani tez orada tugatishni umid qilamiz."),
        ("He asked me to send the file.", "U mendan faylni yuborishni so'radi."),
        ("I study to improve my English.", "Men ingliz tilimni yaxshilash uchun o'qiyman."),
    ],
    "mistakes": [
        ("She decided buying a new laptop.", "She decided to buy a new laptop.", "Decide dan keyin infinitiv keladi."),
        ("He told me not go.", "He told me not to go.", "Inkor infinitiv not to shaklida bo'ladi."),
        ("I went there for meet him.", "I went there to meet him.", "Maqsad uchun for emas, to + fe'l ishlatiladi."),
    ],
    "exceptions": [
        ("Bare infinitive", "Modallar va let/make/help kabi ba'zi fe'llardan keyin to tashlab yuboriladi.", "Let me help you.", "Menga sizga yordam berishga ruxsat bering."),
    ],
    "focus_en": "infinitives",
    "focus_uz": "infinitivlar",
})
_TOPIC_SPECS.append({
    "id": "gerund-vs-infinitive",
    "title": "Gerund vs Infinitive",
    "title_uz": "Gerund va infinitiv farqi",
    "level": "B1",
    "prerequisites": ["gerunds", "infinitives"],
    "lesson_ids": ["b1-work-u2-l2"],
    "exercise_ids": ["ex-b1-work-u2-l2-1", "ex-b1-work-u2-l2-2"],
    "summary_uz": "Ba'zi fe'llardan keyin faqat gerund, ba'zilaridan keyin faqat infinitiv keladi. Enjoy, avoid, suggest va mind gerund talab qilsa, decide, hope, want va agree infinitiv oladi. Start, continue va like kabi fe'llar ikkala shaklni qabul qilishi mumkin, lekin ma'no yoki uslub farqi ba'zan saqlanadi.",
    "rules_en": [
        "Use gerunds after enjoy, avoid, mind, suggest and practise.",
        "Use infinitives after want, decide, hope, plan and agree.",
        "Some verbs such as start and continue allow both forms.",
        "Remember doing refers to a past memory; remember to do refers to a future duty.",
    ],
    "formulas": [
        ("Gerund verb", "enjoy/avoid/suggest + verb-ing", "He is used to working late.", "U kech ishlashga odatlangan."),
        ("Infinitive verb", "decide/hope/want + to + verb", "She decided to apply for the job.", "U ishga ariza topshirishga qaror qildi."),
        ("Both forms", "start/continue + verb-ing or to + verb", "It started raining / to rain.", "Yomg'ir yog'a boshladi."),
    ],
    "examples": [
        ("I enjoy reading, but I want to finish this book today.", "Men o'qishni yoqtiraman, lekin bugun bu kitobni tugatmoqchiman."),
        ("She suggested taking a break.", "U tanaffus olishni taklif qildi."),
        ("We decided to leave early.", "Biz erta ketishga qaror qildik."),
        ("Remember to lock the door.", "Eshikni qulflashni unutma."),
    ],
    "mistakes": [
        ("I enjoy to read.", "I enjoy reading.", "Enjoy dan keyin gerund keladi."),
        ("She decided buying a new laptop.", "She decided to buy a new laptop.", "Decide dan keyin infinitiv kerak."),
        ("I remember to meet him yesterday.", "I remember meeting him yesterday.", "O'tgan xotira uchun remember + gerund ishlatiladi."),
    ],
    "exceptions": [
        ("Ma'no o'zgarishi", "Stop doing to'xtatishni, stop to do esa boshqa ish qilish uchun to'xtashni bildiradi.", "He stopped smoking.", "U chekishni tashladi."),
    ],
    "focus_en": "gerund vs infinitive",
    "focus_uz": "gerund va infinitiv farqi",
})
_TOPIC_SPECS.append({
    "id": "relative-clauses",
    "title": "Relative Clauses",
    "title_uz": "Nisbiy gaplar",
    "level": "B2",
    "prerequisites": ["present-simple"],
    "lesson_ids": ["b2-culture-u2-l2"],
    "exercise_ids": ["ex-b2-culture-u2-l2-1", "ex-b2-culture-u2-l2-2"],
    "summary_uz": "Nisbiy gap ot haqida qo'shimcha ma'lumot beradi va yangi gap boshlamasdan fikrni bog'laydi. Who odamlar, which narsalar, that ikkalasi uchun, whose esa egalik uchun ishlatiladi. Defining nisbiy gapda vergul ishlatilmaydi, non-defining gapda esa vergul bilan ajratiladi.",
    "rules_en": [
        "Use who/that for people and which/that for things.",
        "Use whose for possession and where for places.",
        "Use commas for non-defining clauses and no commas for defining clauses.",
        "In defining clauses, that can often replace who or which.",
    ],
    "formulas": [
        ("Defining", "noun + who/which/that + clause", "The teacher who helped me was very kind.", "Menga yordam bergan o'qituvchi juda mehribon edi."),
        ("Possession", "noun + whose + noun + clause", "Do you know anyone whose English is excellent?", "Ingliz tili juda yaxshi bo'lgan biron kishini bilasizmi?"),
        ("Non-defining", "noun, who/which + clause, ...", "My friend, who lives in London, is visiting me.", "Londonda yashaydigan do'stim menga tashrif buyuryapti."),
    ],
    "examples": [
        ("The writer who won the prize is from Uzbekistan.", "Mukofot olgan yozuvchi O'zbekistondan."),
        ("This is the cafe where we first met.", "Bu biz birinchi uchrashgan kafe."),
        ("The book which I bought is useful.", "Men sotib olgan kitob foydali."),
        ("My brother, who lives in Bukhara, is a doctor.", "Buxoroda yashaydigan akam shifokor."),
    ],
    "mistakes": [
        ("The man which called you is my uncle.", "The man who called you is my uncle.", "Odamlar uchun who ishlatiladi."),
        ("The book who I read was long.", "The book which I read was long.", "Narsalar uchun which yoki that kerak."),
        ("This is the house that I was born.", "This is the house where I was born.", "Joy uchun where ishlatiladi."),
    ],
    "exceptions": [
        ("Non-defining that", "Non-defining nisbiy gaplarda that ishlatilmaydi; who yoki which kerak.", "My car, which is old, still works.", "Mening eski mashinam hali ham ishlaydi."),
    ],
    "focus_en": "relative clauses",
    "focus_uz": "nisbiy gaplar",
})
_TOPIC_SPECS.append({
    "id": "question-tags",
    "title": "Question Tags",
    "title_uz": "Qo'shimcha savollar",
    "level": "B1",
    "prerequisites": ["questions", "negatives", "modals"],
    "lesson_ids": ["a1-basic-grammar-u1-l1"],
    "exercise_ids": ["ex-a1-basic-grammar-u1-l1-1", "ex-a1-basic-grammar-u1-l1-2"],
    "summary_uz": "Qo'shimcha savol gap oxiriga qo'yilib, tasdiq yoki javob talab qiladi. Tasdiq gapdan keyin odatda inkor qo'shimcha, inkor gapdan keyin esa tasdiq qo'shimcha ishlatiladi. Qo'shimchadagi yordamchi fe'l va shaxs asosiy gap bilan mos kelishi kerak.",
    "rules_en": [
        "Positive statement + negative tag: You are ready, aren't you?",
        "Negative statement + positive tag: She doesn't work here, does she?",
        "Repeat the same auxiliary or modal from the main clause.",
        "Use 'am I not?' or the common informal 'aren't I?' after I am.",
    ],
    "formulas": [
        ("Positive statement", "Statement, negative auxiliary + subject?", "You are happy, aren't you?", "Siz baxtlisiz, shunday emasmi?"),
        ("Negative statement", "Negative statement, positive auxiliary + subject?", "He doesn't smoke, does he?", "U chekmaydi, shundaymi?"),
        ("Modal statement", "Statement with modal, modal + not + subject?", "She can drive, can't she?", "U mashina hayday oladi, shunday emasmi?"),
    ],
    "examples": [
        ("You live in Tashkent, don't you?", "Siz Toshkentda yashaysiz, shunday emasmi?"),
        ("It isn't raining, is it?", "Yomg'ir yog'myapti, shundaymi?"),
        ("They will arrive soon, won't they?", "Ular tez orada yetib keladi, shunday emasmi?"),
        ("I am late, aren't I?", "Men kechikdim, shunday emasmi?"),
    ],
    "mistakes": [
        ("You are ready, isn't it?", "You are ready, aren't you?", "Ega you bo'lgani uchun aren't you kerak."),
        ("She doesn't work here, doesn't she?", "She doesn't work here, does she?", "Inkor gapdan keyin tasdiq qo'shimcha keladi."),
        ("He can swim, can he?", "He can swim, can't he?", "Tasdiq gapdan keyin inkor qo'shimcha kerak."),
    ],
    "exceptions": [
        ("I am", "I am dan keyin rasmiy shakl 'am I not?' va kundalik shakl 'aren't I?' bo'ladi.", "I am right, aren't I?", "Men haqman, shunday emasmi?"),
    ],
    "focus_en": "question tags",
    "focus_uz": "qo'shimcha savollar",
})
_TOPIC_SPECS.append({
    "id": "wishes-if-only",
    "title": "Wishes and If Only",
    "title_uz": "Tilaklar va If only",
    "level": "B2",
    "prerequisites": ["conditionals", "past-perfect"],
    "lesson_ids": ["b1-future-u1-l2"],
    "exercise_ids": ["ex-b1-future-u1-l2-1", "ex-b1-future-u1-l2-2"],
    "summary_uz": "Wish va if only hozirgi yoki o'tgandagi xayoliy holatlar haqida afsus va tilak bildiradi. Hozirgi tilak uchun o'tgan zamon, o'tgan tilak uchun esa Past Perfect ishlatiladi. Kelajakka oid tilakda would bilan istak ifodalanadi; if only esa kuchliroq afsusni beradi.",
    "rules_en": [
        "Use wish + past for present wishes: I wish I were rich.",
        "Use wish + past perfect for regrets about the past.",
        "Use wish + would for a future wish or complaint.",
        "If only is stronger than wish and uses the same tense patterns.",
    ],
    "formulas": [
        ("Present wish", "wish + past clause", "I wish I had more time.", "Vaqtim ko'proq bo'lsa edi."),
        ("Past regret", "wish + past perfect", "She wishes she had studied harder.", "U ko'proq o'qigan bo'lsa edi deb tilaydi."),
        ("Future wish", "wish + would + base verb", "I wish he would stop interrupting.", "U gapimni bo'lishni to'xtatsa edi."),
        ("If only", "If only + past/past perfect", "If only we had known!", "Biz bilganimizda edi!"),
    ],
    "examples": [
        ("I wish I were taller.", "Bo'yim uzunroq bo'lsa edi."),
        ("She wishes she had accepted the job.", "U ish taklifini qabul qilgan bo'lsa edi."),
        ("I wish it would stop raining.", "Yomg'ir to'xtasa edi."),
        ("If only I had more free time!", "Vaqtim ko'proq bo'lsa edi!"),
    ],
    "mistakes": [
        ("I wish I am rich.", "I wish I were rich.", "Hozirgi xayoliy tilak uchun o'tgan zamon kerak."),
        ("She wishes she studied harder last year.", "She wishes she had studied harder last year.", "O'tgan afsus uchun Past Perfect ishlatiladi."),
        ("I wish he will call me.", "I wish he would call me.", "Kelajak tilagida would ishlatiladi."),
    ],
    "exceptions": [
        ("Rasmiy were", "Hypothetical be uchun barcha shaxslarda were afzal; was kundalik nutqda uchraydi.", "If only he were here.", "U bu yerda bo'lsa edi."),
    ],
    "focus_en": "wishes and if only",
    "focus_uz": "tilaklar va if only",
})
_TOPIC_SPECS.append({
    "id": "phrasal-verbs",
    "title": "Phrasal Verbs",
    "title_uz": "Fe'l qo'shimchalari",
    "level": "B2",
    "prerequisites": ["prepositions", "modals"],
    "lesson_ids": ["c1-mastery-u2-l1"],
    "exercise_ids": ["ex-c1-mastery-u2-l1-1", "ex-c1-mastery-u2-l1-2"],
    "summary_uz": "Fe'l qo'shimchasi fe'l va predlog yoki qo'shimcha so'zdan tashkil topib, alohida ma'no beradi. Put off kechiktirmoq, figure out tushunib yetmoq degan ma'noni bildiradi. Ba'zilari o'timli, ba'zilari o'timsiz; o'timlilarida ob'ekt qo'shimcha oldidan yoki keyinidan kelishi mumkin.",
    "rules_en": [
        "A phrasal verb = verb + particle, with a meaning of its own.",
        "Separable phrasal verbs allow an object between verb and particle.",
        "If the object is a pronoun, it must go between verb and particle.",
        "Learn phrasal verbs as fixed units with example sentences.",
    ],
    "formulas": [
        ("Inseparable", "verb + particle + object", "They put off the meeting.", "Ular yig'ilishni kechiktirdi."),
        ("Separable", "verb + object + particle", "They put the meeting off.", "Ular yig'ilishni kechiktirdi."),
        ("Pronoun object", "verb + pronoun + particle", "They put it off.", "Ular buni kechiktirdi."),
        ("With gerund", "verb + particle + verb-ing", "He put off calling her.", "U unga qo'ng'iroq qilishni kechiktirdi."),
    ],
    "examples": [
        ("She came up with a clever solution.", "U aqlli yechim topdi."),
        ("Let us put off the discussion until tomorrow.", "Muhokamani ertaga qoldiraylik."),
        ("I could not figure out the answer.", "Men javobni tushunib yetolmadim."),
        ("We are on the same page.", "Biz bir fikrdamiz."),
    ],
    "mistakes": [
        ("We are in the same page.", "We are on the same page.", "To'g'ri ibora 'on the same page'."),
        ("He put off to call her.", "He put off calling her.", "Put off dan keyin gerund keladi."),
        ("He gave up it.", "He gave it up.", "Pronoun ob'ekt fe'l va qo'shimcha orasiga qo'yiladi."),
    ],
    "exceptions": [
        ("Ajratib bo'lmaydigan iboralar", "Look after va come up with kabi iboralarda ob'ekt qo'shimchadan keyin keladi.", "She looks after her brother.", "U ukasiga qaraydi."),
    ],
    "focus_en": "phrasal verbs",
    "focus_uz": "fe'l qo'shimchalari",
})
_TOPIC_SPECS.append({
    "id": "complex-sentences",
    "title": "Complex Sentences",
    "title_uz": "Murakkab gaplar",
    "level": "B2",
    "prerequisites": ["relative-clauses", "conditionals"],
    "lesson_ids": ["b2-advanced-grammar-u1-l1"],
    "exercise_ids": ["ex-b2-advanced-grammar-u1-l1-1", "ex-b2-advanced-grammar-u1-l1-2"],
    "summary_uz": "Murakkab gap bir asosiy gap va kamida bitta bog'liq gapdan tashkil topadi. Bog'liq gap sabab, shart, vaqt, qarama-qarshilik yoki maqsad munosabatini bildirishi mumkin. Asosiy va bog'liq gaplarning tartibi ma'no va urg'iga ta'sir qiladi; bog'lovchi va vergul to'g'ri ishlatilishi kerak.",
    "rules_en": [
        "A complex sentence has one main clause and at least one subordinate clause.",
        "Subordinators include because, although, if, when, while and so that.",
        "A subordinate clause before the main clause is usually followed by a comma.",
        "Avoid using two subordinators for the same relationship.",
    ],
    "formulas": [
        ("Subordinator first", "Subordinator + clause, main clause", "Although the task was difficult, we completed it on time.", "Vazifa qiyin bo'lsa ham, uni o'z vaqtida tugatdik."),
        ("Main clause first", "Main clause + subordinator + clause", "We completed the task although it was difficult.", "Biz vazifani qiyin bo'lishiga qaramay tugatdik."),
        ("Purpose clause", "Main clause + so that + clause", "We left early so that we could catch the train.", "Poyezdga ulgurish uchun erta chiqdik."),
    ],
    "examples": [
        ("Because the data was incomplete, we repeated the survey.", "Ma'lumot to'liq bo'lmagani uchun so'rovnomani qaytadan o'tkazdik."),
        ("Although it was raining, we went out.", "Yomg'ir yog'ayotgan bo'lsa ham, biz tashqariga chiqdik."),
        ("I will call you when I arrive.", "Yetib kelganimda sizga qo'ng'iroq qilaman."),
        ("She worked hard so that her family could be proud.", "U oilasi faxrlanishi uchun qattiq ishladi."),
    ],
    "mistakes": [
        ("Although it was raining, but we went out.", "Although it was raining, we went out.", "Although va but birga ishlatilmaydi."),
        ("Because he was ill, so he stayed home.", "Because he was ill, he stayed home.", "Because va so birga ishlatilmaydi."),
        ("I will call you when I will arrive.", "I will call you when I arrive.", "Vaqt bog'liq gapida hozirgi zamon ishlatiladi."),
    ],
    "exceptions": [
        ("Vergul qoidasi", "Bog'liq gap asosiy gapdan keyin kelsa, vergul ko'pincha tashlab yuboriladi.", "We stayed home because it rained.", "Yomg'ir yog'gani uchun uyda qoldik."),
    ],
    "focus_en": "complex sentences",
    "focus_uz": "murakkab gaplar",
})
_TOPIC_SPECS.append({
    "id": "sentence-structure",
    "title": "Sentence Structure",
    "title_uz": "Gap tuzilishi",
    "level": "C1",
    "prerequisites": ["questions", "negatives", "complex-sentences"],
    "lesson_ids": ["c1-mastery-u1-l1"],
    "exercise_ids": ["ex-c1-mastery-u1-l1-1", "ex-c1-mastery-u1-l1-2"],
    "summary_uz": "Gap tuzilishi sub'ekt, fe'l va to'ldiruvchining tartibi hamda qo'shimcha ma'lumotlarning joylashishini o'z ichiga oladi. Asosiy tartib SVO bo'lsa-da, urg'u va uslub uchun oldinga qo'yish, inversion va parallel tuzilmalar ishlatiladi. Murakkab gaplarda bog'lovchilar mantiqiy munosabatni aniq ko'rsatishi kerak.",
    "rules_en": [
        "Keep the core order subject + verb + object.",
        "Use subordinators such as although, because and while to link clauses.",
        "Keep parallel items in the same grammatical form.",
        "Place adverbials carefully so the meaning stays clear.",
    ],
    "formulas": [
        ("Core order", "Subject + verb + object", "The team worked carefully and checked every detail.", "Jamoa ehtiyotkorlik bilan ishladi va har bir tafsilotni tekshirdi."),
        ("Fronted adverbial", "Adverbial, subject + verb", "After the meeting, we reviewed the notes.", "Yig'ilishdan keyin biz yozuvlarni ko'rib chiqdik."),
        ("Correlative", "Not only + auxiliary + subject ... but also ...", "Not only did the plan save money, but it also reduced waste.", "Reja nafaqat pul tejadi, balki chiqindini ham kamaytirdi."),
    ],
    "examples": [
        ("The team worked carefully and checked every detail.", "Jamoa ehtiyotkorlik bilan ishladi va har bir tafsilotni tekshirdi."),
        ("Not only did the plan save money, but it also reduced waste.", "Reja nafaqat pul tejadi, balki chiqindini ham kamaytirdi."),
        ("Because the data was incomplete, we repeated the survey.", "Ma'lumot to'liq bo'lmagani uchun so'rovnomani qaytadan o'tkazdik."),
        ("Rarely had we seen such a clear explanation.", "Biz bunday aniq tushuntirishni kamdan-kam ko'rganmiz."),
    ],
    "mistakes": [
        ("Although it was raining, but we went out.", "Although it was raining, we went out.", "Although va but birga ishlatilmaydi."),
        ("She likes reading and to write.", "She likes reading and writing.", "Parallel tuzilma uchun har ikki harakat gerund bo'lishi kerak."),
        ("The manager asked that could we finish early.", "The manager asked whether we could finish early.", "Bilvosita savolda whether va to'g'ri tartib kerak."),
    ],
    "exceptions": [
        ("Urg'u uchun oldinga qo'yish", "Never, rarely va seldom kabi so'zlar boshida kelsa, yordamchi egadan oldin keladi.", "Rarely does he complain.", "U kamdan-kam shikoyat qiladi."),
    ],
    "focus_en": "sentence structure",
    "focus_uz": "gap tuzilishi",
})
_TOPIC_SPECS.append({
    "id": "linkers-concession",
    "title": "Linkers of Contrast and Concession",
    "title_uz": "Qarama-qarshilik va tan olish bog'lovchilari",
    "level": "B2",
    "prerequisites": ["complex-sentences"],
    "lesson_ids": ["c1-fluency-u1-l1"],
    "exercise_ids": ["ex-c1-fluency-u1-l1-1", "ex-c1-fluency-u1-l1-2"],
    "summary_uz": "Bog'lovchilar fikrlar orasidagi qarama-qarshilik, sabab, natija va tan olish munosabatini ko'rsatadi. Despite va in spite of ot yoki gerund oladi, although esa to'liq gapni bog'laydi. Nevertheless va however gap darajasidagi qarama-qarshilikni bildiradi va ko'pincha vergul bilan ajratiladi.",
    "rules_en": [
        "Despite and in spite of are followed by a noun or gerund, not a finite clause.",
        "Although and even though are followed by a clause.",
        "However and nevertheless are sentence adverbs, usually separated by commas.",
        "Admittedly introduces a concession before a counter-argument.",
    ],
    "formulas": [
        ("Concession + noun", "Despite + noun, main clause", "Despite the delay, the event was a success.", "Kechikishga qaramay, tadbir muvaffaqiyatli bo'ldi."),
        ("Concession + clause", "Although + clause, main clause", "Although the plan was ambitious, it succeeded.", "Reja ulug'vor bo'lsa ham, u amalga oshdi."),
        ("Sentence adverb", "Clause; nevertheless, clause", "The plan was ambitious; nevertheless, it succeeded.", "Reja ulug'vor edi; shunga qaramay, u amalga oshdi."),
        ("Result", "Therefore/Consequently, clause", "Consequently, the company changed its policy.", "Natijada kompaniya siyosatini o'zgartirdi."),
    ],
    "examples": [
        ("Despite the rain, the match continued.", "Yomg'irga qaramay, o'yin davom etdi."),
        ("The plan was ambitious; nevertheless, it succeeded.", "Reja ulug'vor edi; shunga qaramay, u amalga oshdi."),
        ("Admittedly, the policy has short-term costs.", "To'g'ri, siyosat qisqa muddatda xarajat keltiradi."),
        ("However, the evidence is not conclusive.", "Biroq dalillar yakuniy emas."),
    ],
    "mistakes": [
        ("Despite of the rain, we continued.", "Despite the rain, we continued.", "Despite dan keyin of ishlatilmaydi."),
        ("However the cost was high, we bought it.", "Although the cost was high, we bought it.", "However bog'lovchi sifatida ishlatilmaydi."),
        ("Although it was late, but we continued.", "Although it was late, we continued.", "Although va but birga kelmaydi."),
    ],
    "exceptions": [
        ("In spite of", "In spite of despite bilan ma'nodosh, lekin tarkibida of bor.", "In spite of the cost, we decided to invest.", "Xarajatlarga qaramay, sarmoya kiritishga qaror qildik."),
    ],
    "focus_en": "linkers of contrast and concession",
    "focus_uz": "qarama-qarshilik va tan olish bog'lovchilari",
})
_TOPIC_SPECS.append({
    "id": "inversion",
    "title": "Inversion",
    "title_uz": "Inversiya",
    "level": "C1",
    "prerequisites": ["sentence-structure", "negatives"],
    "lesson_ids": ["c1-mastery-u1-l2"],
    "exercise_ids": ["ex-c1-mastery-u1-l2-2"],
    "summary_uz": "Inversiyada yordamchi fe'l egadan oldin keladi. U ko'pincha never, rarely, seldom, little kabi salbiy yoki cheklovchi so'zlar gap boshida turganda, shuningdek not only ... but also qurilmasida qo'llanadi. Inversiya urg'u va uslub uchun ishlatiladi, lekin oddiy gaplarda kerak emas.",
    "rules_en": [
        "After fronted negative adverbials, invert auxiliary and subject.",
        "With no auxiliary, use do/does/did.",
        "In not only ... but also, the first clause is inverted.",
        "Do not invert after ordinary adverbials such as yesterday.",
    ],
    "formulas": [
        ("Negative fronting", "Never/Rarely + auxiliary + subject + base verb", "Never have I seen such a clear plan.", "Bunday aniq rejani hech ko'rmaganman."),
        ("Not only", "Not only + auxiliary + subject ... but also ...", "Not only did he come late, but he also forgot the file.", "U nafaqat kech keldi, balki faylni ham unutdi."),
        ("No sooner", "No sooner + auxiliary + subject ... than ...", "No sooner had we left than it rained.", "Biz chiqishimiz bilanoq yomg'ir yog'di."),
    ],
    "examples": [
        ("Rarely does he complain.", "U kamdan-kam shikoyat qiladi."),
        ("Not only did the plan save money, but it also reduced delays.", "Reja nafaqat pul tejadi, balki kechikishlarni ham kamaytirdi."),
        ("Never had we expected such a result.", "Biz bunday natijani hech kutmagandik."),
        ("Little did she know the truth.", "U haqiqatni bilmayotgan edi."),
    ],
    "mistakes": [
        ("Not only he came late, but also forgot the file.", "Not only did he come late, but he also forgot the file.", "Not only boshida inverted tuzilma kerak."),
        ("Rarely he complains.", "Rarely does he complain.", "Salbiy ravish boshida kelsa, yordamchi kerak."),
        ("Yesterday did I see him.", "Yesterday I saw him.", "Oddiy vaqt ravishi bilan inversiya kerak emas."),
    ],
    "exceptions": [
        ("Ega bo'lgan salbiy so'z", "Agar salbiy so'z ega bo'lsa, inversiya qilinmaydi.", "Nobody called me.", "Hech kim menga qo'ng'iroq qilmadi."),
    ],
    "focus_en": "inversion",
    "focus_uz": "inversiya",
})
_TOPIC_SPECS.append({
    "id": "subjunctive",
    "title": "Subjunctive",
    "title_uz": "Sub'yunktiv (xayoliy shakl)",
    "level": "C1",
    "prerequisites": ["conditionals", "wishes-if-only"],
    "lesson_ids": ["c1-mastery-u1-l1"],
    "exercise_ids": ["ex-c1-mastery-u1-l1-1", "ex-c1-mastery-u1-l1-2"],
    "summary_uz": "Sub'yunktiv xayoliy, zaruriy yoki taklif qilingan holatlarni ifodalaydi. Zamon va shaxsga qarab shakl o'zgartirish o'rniga asosiy fe'l ishlatiladi: I suggest that he be present. If I were you kabi qurilmada ham were shakli saqlanadi. Britaniya inglizchasida should bilan yumshoqroq variant ham uchraydi.",
    "rules_en": [
        "Use the base verb in that-clauses after suggest, demand, insist and recommend.",
        "Use were for hypothetical be in formal English.",
        "In British English, should + base verb is also common after these verbs.",
        "The subjunctive does not take -s in the third person singular.",
    ],
    "formulas": [
        ("Formal mandate", "verb + that + subject + base verb", "The committee recommended that he be appointed.", "Qo'mita uni tayinlashni tavsiya qildi."),
        ("Hypothetical be", "If + subject + were", "If I were you, I would apologise.", "Sening o'rningda bo'lsam, uzr so'rardim."),
        ("British should", "verb + that + subject + should + base verb", "They insisted that she should attend.", "Ular uning qatnashishini talab qilishdi."),
    ],
    "examples": [
        ("I suggest that he be on time.", "Uning o'z vaqtida bo'lishini tavsiya qilaman."),
        ("If I were you, I would accept.", "Sening o'rningda bo'lsam, qabul qilardim."),
        ("The rules require that each applicant sign the form.", "Qoida har bir arizachining shaklni imzolashini talab qiladi."),
        ("She demanded that the meeting should be postponed.", "U yig'ilishni kechiktirishni talab qildi."),
    ],
    "mistakes": [
        ("I suggest that he is on time.", "I suggest that he be on time.", "Taklif gapida asosiy fe'l ishlatiladi."),
        ("If I was you, I would accept.", "If I were you, I would accept.", "Rasmiy xayoliy shakl were bo'ladi."),
        ("She demanded that he signs the form.", "She demanded that he sign the form.", "Talab gapida third-person -s qo'shilmaydi."),
    ],
    "exceptions": [
        ("Should varianti", "Britaniya inglizchasida should ko'pincha ixtiyoriy va ma'no o'zgartirmaydi.", "I suggest that he should wait.", "Men uning kutishini tavsiya qilaman."),
    ],
    "focus_en": "the subjunctive",
    "focus_uz": "sub'yunktiv",
})
_TOPIC_SPECS.append({
    "id": "causatives",
    "title": "Causative Structures",
    "title_uz": "Sababli (causative) tuzilmalar",
    "level": "C1",
    "prerequisites": ["passive-voice"],
    "lesson_ids": ["b2-advanced-grammar-u2-l1"],
    "exercise_ids": ["ex-b2-advanced-grammar-u2-l1-1", "ex-b2-advanced-grammar-u2-l1-2"],
    "summary_uz": "Causative tuzilmalar biror kishi tomonidan bajarilgan harakatni ifodalaydi, lekin asosiy e'tibor natijaga qaratiladi. Have something done ko'pincha xizmat yoki zarar ma'nosini beradi: I had my car repaired. Get something done biroz kundalik va faolroq uslubga ega, make/let esa boshqa odamning harakatiga ta'sir qiladi.",
    "rules_en": [
        "Use have + object + past participle for services and results.",
        "Use get + object + past participle in more informal contexts.",
        "Use make + object + base verb for forced action.",
        "Use let + object + base verb for permission.",
    ],
    "formulas": [
        ("Service", "have + object + past participle", "I had my car repaired.", "Mashinamni ta'mirlattirdim."),
        ("Informal service", "get + object + past participle", "She got her hair cut.", "U sochini oldirdi."),
        ("Force", "make + object + base verb", "The teacher made us rewrite the essay.", "O'qituvchi bizga inshoni qayta yozdirdi."),
        ("Permission", "let + object + base verb", "They let us leave early.", "Ular bizga erta ketishga ruxsat berdi."),
    ],
    "examples": [
        ("We had the roof repaired last month.", "O'tgan oy tomni ta'mirlattirdik."),
        ("She had her passport stolen.", "Uning pasporti o'g'irlab ketilgan."),
        ("The manager made him apologise.", "Menejer unga uzr so'ratdi."),
        ("I will get the report translated.", "Men hisobotni tarjima qildiraman."),
    ],
    "mistakes": [
        ("I had my car repair.", "I had my car repaired.", "Causative have dan keyin past participle kerak."),
        ("She made me to laugh.", "She made me laugh.", "Make dan keyin to'siz asosiy fe'l keladi."),
        ("They let us to go home.", "They let us go home.", "Let dan keyin to ishlatilmaydi."),
    ],
    "exceptions": [
        ("Zarar ma'nosi", "Have something done ba'zan boshdan kechirilgan zararni bildiradi.", "He had his wallet stolen.", "Uning hamyoni o'g'irlab ketilgan."),
    ],
    "focus_en": "causative structures",
    "focus_uz": "sababli tuzilmalar",
})
_TOPIC_SPECS.append({
    "id": "emphasis",
    "title": "Emphasis",
    "title_uz": "Urg'u va ta'kidlash",
    "level": "C1",
    "prerequisites": ["sentence-structure"],
    "lesson_ids": ["c1-mastery-u1-l2"],
    "exercise_ids": ["ex-c1-mastery-u1-l2-2"],
    "summary_uz": "Urg'u gapning muhim qismini ajratib ko'rsatishga yordam beradi. Emphatic do tasdiqni kuchaytiradi, it is/was ... that qurilmasi esa e'tiborni ma'lum elementga qaratadi. So'z tartibini o'zgartirish ham ma'lum ma'noni ta'kidlaydi, lekin bu uslub ehtiyotkorlikni talab qiladi.",
    "rules_en": [
        "Use emphatic do/does/did before the base verb for strong affirmation.",
        "Use It is/was ... that/who ... to focus on one element.",
        "Fronted elements can receive extra prominence.",
        "Do not use emphatic do in ordinary positive sentences without a reason.",
    ],
    "formulas": [
        ("Emphatic do", "Subject + do/does/did + base verb", "I do understand your point.", "Men fikringizni haqiqatan tushunaman."),
        ("Cleft sentence", "It is/was + focus + that/who + clause", "It was the manager who approved the plan.", "Rejani tasdiqlagan aynan menejer edi."),
        ("Fronting", "Focused element + subject + verb", "Never before had we seen such support.", "Biz bunday yordamni ilgari hech ko'rmagandik."),
    ],
    "examples": [
        ("I do agree with you.", "Men sizga haqiqatan qo'shilaman."),
        ("It was her courage that impressed everyone.", "Hammani uning jasorati taassurot qoldirdi."),
        ("She did finish the report on time.", "U hisobotni o'z vaqtida haqiqatan tugatdi."),
        ("It is precision that matters here.", "Bu yerda aynan aniqlik muhim."),
    ],
    "mistakes": [
        ("I do am happy.", "I am very happy / I do feel happy.", "Emphatic do bilan bog'lovchi fe'l ishlatilmaydi."),
        ("It was him who called.", "It was he who called.", "Rasmiy uslubda focus olmosh nominativ shaklda bo'ladi."),
        ("I did went there.", "I did go there.", "Did dan keyin asosiy fe'l keladi."),
    ],
    "exceptions": [
        ("Nominativ va ob'ektiv", "Kundalik nutqda 'It was him' keng tarqalgan, rasmiy yozuvda 'It was he' afzal.", "It was she who suggested the idea.", "Fikrni aynan u taklif qilgan edi."),
    ],
    "focus_en": "emphasis",
    "focus_uz": "urg'u va ta'kidlash",
})
_TOPIC_SPECS.append({
    "id": "ellipsis",
    "title": "Ellipsis",
    "title_uz": "Ellipsis (tashlab yuborish)",
    "level": "C1",
    "prerequisites": ["sentence-structure", "complex-sentences"],
    "lesson_ids": ["c1-mastery-u1-l2"],
    "exercise_ids": ["ex-c1-mastery-u1-l2-2"],
    "summary_uz": "Ellipsis ma'no yo'qotmasdan takrorlangan so'zlarni tashlab yuborishdir. U dialog, notiqlik va yozma uslubda nutqni tabiiy va ixcham qiladi. Ko'pincha auxiliary, asosiy fe'l yoki butun gap qismi oldingi kontekstdan keyin tashlab yuboriladi.",
    "rules_en": [
        "Omit repeated words when the meaning is recoverable from context.",
        "Use auxiliary ellipsis in short answers: I have, too.",
        "In comparison, repeated verbs can be omitted: She works harder than I do.",
        "Avoid ellipsis when the omitted part would be ambiguous.",
    ],
    "formulas": [
        ("Short answer", "Yes, subject + auxiliary", "Yes, I have.", "Ha, men qildim."),
        ("Comparison", "noun + than + subject + auxiliary", "She reads more than I do.", "U mendan ko'proq o'qiydi."),
        ("Coordination", "clause + and + subject + auxiliary", "I went home and she did too.", "Men uyga qaytdim, u ham shunday qildi."),
    ],
    "examples": [
        ("I wanted to go, but I couldn't.", "Men bormoqchi edim, lekin bola olmadim."),
        ("She works harder than I do.", "U mendan qattiqroq ishlaydi."),
        ("If possible, we will meet tomorrow.", "Iloji bo'lsa, ertaga uchrashamiz."),
        ("Some students finished early; others did not.", "Ba'zi talabalar erta tugatdi, boshqalari esa yo'q."),
    ],
    "mistakes": [
        ("She reads more than I read do.", "She reads more than I do.", "Takrorlangan fe'l o'rniga auxiliary qoladi."),
        ("Yes, I am not.", "No, I am not.", "Javob tasdiq va inkor jihatidan mos bo'lishi kerak."),
        ("I wanted to go but I couldn't go.", "I wanted to go, but I couldn't.", "Takrorlangan asosiy fe'l tashlab yuborilishi mumkin."),
    ],
    "exceptions": [
        ("Nozik ma'no", "Agar tashlab yuborish ma'noni noaniq qilsa, to'liq shakl yaxshiroq.", "I said what I said.", "Men aytganimni aytdim."),
    ],
    "focus_en": "ellipsis",
    "focus_uz": "ellipsis",
})
_TOPIC_SPECS.append({
    "id": "advanced-noun-phrases",
    "title": "Advanced Noun Phrases",
    "title_uz": "Murakkab ot iboralari",
    "level": "C1",
    "prerequisites": ["relative-clauses", "determiners"],
    "lesson_ids": ["b2-culture-u2-l2"],
    "exercise_ids": ["ex-b2-culture-u2-l2-1", "ex-b2-culture-u2-l2-2"],
    "summary_uz": "Murakkab ot iborasi ot atrofida aniqlovchi, sifatlovchi, predlogli ibora va nisbiy gap birikmasidan hosil bo'ladi. U ko'p ma'lumotni bitta iborada jamlaydi va yozma nutqni ixcham hamda aniq qiladi. Postmodifier va premodifier tartibi ma'no va uslubga ta'sir qiladi.",
    "rules_en": [
        "A noun phrase can include determiners, adjectives and modifiers.",
        "Place short adjectives before the noun and longer modifiers after it.",
        "Reduced relative clauses can replace full relative clauses.",
        "Keep the head noun clear and avoid overloading a phrase.",
    ],
    "formulas": [
        ("Full noun phrase", "determiner + adjective + noun + prepositional phrase", "The old house near the station is famous.", "Bekat yaqinidagi eski uy mashhur."),
        ("With relative clause", "noun + relative clause", "The proposal that was submitted yesterday looks strong.", "Kecha topshirilgan taklif mustahkam ko'rinadi."),
        ("Reduced relative", "noun + past participle phrase", "The proposal submitted yesterday looks strong.", "Kecha topshirilgan taklif mustahkam ko'rinadi."),
        ("Appositive", "noun, noun phrase, ...", "Mr Karim, the head of the department, arrived late.", "Bo'lim boshlig'i Karim bey kech keldi."),
    ],
    "examples": [
        ("The book on the top shelf is mine.", "Eng ustki javondagi kitob meniki."),
        ("Students interested in history can join the club.", "Tarixga qiziqqan talabalar klubga qo'shilishi mumkin."),
        ("The report prepared by the team was praised.", "Jamoa tayyorlagan hisobot maqtaldi."),
        ("A policy based on clear evidence is more convincing.", "Aniq dalilga asoslangan siyosat ishonchliroq."),
    ],
    "mistakes": [
        ("The house who is near the station is old.", "The house which is near the station is old.", "Narsalar uchun who ishlatilmaydi."),
        ("The students interesting in history joined.", "The students interested in history joined.", "Passiv ma'noda interested ishlatiladi."),
        ("A very good written report.", "A very well-written report.", "Murakkab sifatlovchi well-written shaklida keladi."),
    ],
    "exceptions": [
        ("Reduced relative", "Reduced shakl faqat nisbiy gapning asosiy ma'nosini saqlaganda ishlatiladi.", "The people waiting outside are patients.", "Tashqarida kutayotgan odamlar bemorlar."),
    ],
    "focus_en": "advanced noun phrases",
    "focus_uz": "murakkab ot iboralari",
})
_TOPIC_SPECS.append({
    "id": "advanced-clause-structures",
    "title": "Advanced Clause Structures",
    "title_uz": "Murakkab gap bo'laklari",
    "level": "C1",
    "prerequisites": ["complex-sentences", "inversion"],
    "lesson_ids": ["c1-mastery-u1-l1"],
    "exercise_ids": ["ex-c1-mastery-u1-l1-1", "ex-c1-mastery-u1-l1-2"],
    "summary_uz": "Yuqori daraja gap bo'laklari qo'shma, bog'liq va qisqartirilgan tuzilmalarni o'z ichiga oladi. Participle clause, absolyut tuzilma va reduced relative clause yozma nutqni ixchamlashtiradi. Bunday tuzilmalarda mantiqiy ega aniq bo'lishi va zamon munosabati tushunarli bo'lishi muhim.",
    "rules_en": [
        "Use participle clauses to compress simultaneous or preceding actions.",
        "Ensure the implied subject of a participle clause matches the main clause.",
        "Use reduced relative clauses for clarity, not for ambiguity.",
        "Combine coordination and subordination to show precise logical relations.",
    ],
    "formulas": [
        ("Participle clause", "Verb-ing clause, main clause", "Having finished the report, she sent it to the manager.", "Hisobotni tugatgach, u uni menejerga yubordi."),
        ("Passive participle", "Past participle clause, main clause", "Written clearly, the guide is easy to follow.", "Aniq yozilgani uchun qo'llanmadan foydalanish oson."),
        ("Absolute construction", "noun + participle, main clause", "The meeting over, we left the room.", "Yig'ilish tugagach, biz xonadan chiqdik."),
        ("Reduced relative", "noun + participle phrase", "The students waiting outside entered quietly.", "Tashqarida kutayotgan talabalar jim kirishdi."),
    ],
    "examples": [
        ("Having checked the figures, we published the report.", "Raqamlarni tekshirgach, hisobotni chop ettirdik."),
        ("The decision made yesterday surprised everyone.", "Kecha qilingan qaror hammani hayron qildirgan."),
        ("Weather permitting, the ceremony will take place outside.", "Havo imkon bersa, marosim tashqarida bo'ladi."),
        ("Given the evidence, the conclusion seems reasonable.", "Dalilga asoslanib, xulosa oqilona ko'rinadi."),
    ],
    "mistakes": [
        ("Walking down the street, the rain started.", "Walking down the street, I felt the rain.", "Participle gapining mantiqiy egasi asosiy gap egasi bilan mos bo'lishi kerak."),
        ("The man standing there is my uncle told me.", "The man standing there is my uncle.", "Ikkala fe'l bir gapda noto'g'ri birikkan."),
        ("Having finish the work, he left.", "Having finished the work, he left.", "Having dan keyin past participle kerak."),
    ],
    "exceptions": [
        ("Dangling modifier", "Agar mantiqiy ega aniqlanmasa, to'liq bog'liq gap yaxshiroq.", "When we entered the room, the lights were on.", "Xonaga kirganimizda chiroqlar yonib turardi."),
    ],
    "focus_en": "advanced clause structures",
    "focus_uz": "murakkab gap bo'laklari",
})
_TOPIC_SPECS.append({
    "id": "punctuation-advanced",
    "title": "Advanced Punctuation",
    "title_uz": "Yuqori daraja tinish belgilari",
    "level": "C1",
    "prerequisites": ["advanced-clause-structures", "complex-sentences"],
    "lesson_ids": ["c1-mastery-u1-l2"],
    "exercise_ids": ["ex-c1-mastery-u1-l2-2"],
    "summary_uz": "Yuqori daraja tinish belgilari murakkab gaplarda ma'no va urg'uni aniq etkazishga xizmat qiladi. Vergul bog'liq va qo'shimcha gaplarni ajratadi, nuqta va vergul esa mustaqil, lekin bog'liq fikrlarni birlashtiradi. Qo'shtirnoq, ikki nuqta va chiziqcha iqtibos, izoh va kutilmagan burilish uchun ishlatiladi.",
    "rules_en": [
        "Use commas to separate non-defining relative clauses and introductory phrases.",
        "Use a semicolon to link closely related independent clauses.",
        "Use a colon to introduce an explanation, list or quotation.",
        "In British style, place punctuation outside closing quotes unless it belongs to the quotation.",
    ],
    "formulas": [
        ("Semicolon", "independent clause; independent clause", "The plan was clear; the budget was not.", "Reja aniq edi; byudjet esa aniq emas edi."),
        ("Colon", "clause: explanation/list", "We need one thing: more time.", "Bizga bir narsa kerak: ko'proq vaqt."),
        ("Relative commas", "noun, non-defining clause, verb", "My brother, who lives in London, is a doctor.", "Londonda yashaydigan akam shifokor."),
        ("Quotation", "He said, \"...\"", "He said, \"We need more evidence.\"", "U: \"Bizga ko'proq dalil kerak,\" dedi."),
    ],
    "examples": [
        ("The plan was clear; the budget was not.", "Reja aniq edi; byudjet esa aniq emas edi."),
        ("My friend, who lives in London, is visiting me.", "Londonda yashaydigan do'stim menga tashrif buyuryapti."),
        ("She gave one reason: the cost was too high.", "U bitta sabab keltirdi: narx juda yuqori edi."),
        ("He said, \"We need more evidence.\"", "U: \"Bizga ko'proq dalil kerak,\" dedi."),
    ],
    "mistakes": [
        ("My brother who lives in London is a doctor, and he is old.", "My brother, who lives in London, is a doctor.", "Bitta aka borligi ma'lum bo'lsa, non-defining gap vergul bilan ajratiladi."),
        ("We need one thing; more time.", "We need one thing: more time.", "Izoh kiritishda nuqta-vergul emas, ikki nuqta kerak."),
        ("Although it was late, but we continued.", "Although it was late, we continued.", "Bog'lovchi takrorlanmasligi uchun vergul bilan to'g'ri bog'lash kerak."),
    ],
    "exceptions": [
        ("Britancha iqtibos uslubi", "Britaniya uslubida iqtibos tashqarisidagi tinish belgisi ko'pincha iqtibos ichiga kiritilmaydi.", "He called it \"a clear success\".", "U buni \"aniq muvaffaqiyat\" deb atadi."),
    ],
    "focus_en": "advanced punctuation",
    "focus_uz": "yuqori daraja tinish belgilari",
})


# Additive upgrade: append the four new topic specs and repoint existing topics
# to their new dedicated, level-matched lessons and exercises.
from .academy_upgrade import TOPIC_PATCHES, TOPIC_SPECS as _UPGRADE_TOPIC_SPECS

for _spec in _UPGRADE_TOPIC_SPECS:
    _TOPIC_SPECS.append(_spec)
for _topic_id, (_lesson_id, _exercise_ids) in TOPIC_PATCHES.items():
    for _spec in _TOPIC_SPECS:
        if _spec["id"] == _topic_id:
            _spec["lesson_ids"] = [_lesson_id]
            _spec["exercise_ids"] = list(_exercise_ids)
            break

TOPICS = [_build_topic(spec) for spec in _TOPIC_SPECS]


def public_topic_payload(topic):
    """Return a browser-safe copy of a topic without answer keys or feedback."""
    result = {key: copy.deepcopy(value) for key, value in topic.items() if key != "practice"}
    result["practice"] = {
        level: [public_exercise(exercise) for exercise in exercises]
        for level, exercises in topic["practice"].items()
    }
    return result


def _validate_exercise(exercise, topic_id, seen_ids):
    required_base = {
        "id", "lesson_id", "type", "skill", "prompt", "prompt_uz", "points",
        "feedback_correct", "feedback_incorrect", "explanation_uz",
    }
    if not isinstance(exercise, dict) or not required_base.issubset(exercise):
        raise ValueError(f"Malformed exercise in topic {topic_id}")
    if exercise["skill"] != "grammar":
        raise ValueError(f"Exercise {exercise['id']} must use skill='grammar'")
    if exercise["type"] not in OBJECTIVE_TYPES:
        raise ValueError(f"Exercise {exercise['id']} has invalid type")
    prefix = f"gex-{topic_id}-"
    if not exercise["id"].startswith(prefix):
        raise ValueError(f"Exercise {exercise['id']} must start with {prefix}")
    if exercise["id"] in seen_ids:
        raise ValueError(f"Duplicate exercise id: {exercise['id']}")
    seen_ids.add(exercise["id"])
    if exercise["lesson_id"] not in _LESSON_IDS:
        raise ValueError(f"Exercise {exercise['id']} has unknown lesson id")
    for field in ("prompt", "prompt_uz", "feedback_correct", "feedback_incorrect", "explanation_uz"):
        if not _nonempty(exercise[field]):
            raise ValueError(f"Exercise {exercise['id']} has empty {field}")
    if not isinstance(exercise["points"], int) or exercise["points"] <= 0:
        raise ValueError(f"Exercise {exercise['id']} has invalid points")
    for field in _REQUIRED_EXERCISE_FIELDS_BY_TYPE[exercise["type"]]:
        if field not in exercise:
            raise ValueError(f"Exercise {exercise['id']} is missing {field}")
    if exercise["type"] in {"multiple_choice", "vocabulary_test", "reading_comprehension"}:
        if not isinstance(exercise["options"], list) or len(exercise["options"]) < 2:
            raise ValueError(f"Exercise {exercise['id']} needs at least two options")
        values = {option.get("value") for option in exercise["options"] if isinstance(option, dict)}
        if exercise["answer"] not in values:
            raise ValueError(f"Exercise {exercise['id']} answer is not among its options")
    if exercise["type"] == "sentence_ordering":
        if not isinstance(exercise["tokens"], list) or not isinstance(exercise["answer"], list):
            raise ValueError(f"Exercise {exercise['id']} has bad ordering data")
        token_values = {token.get("value") for token in exercise["tokens"] if isinstance(token, dict)}
        if not set(exercise["answer"]).issubset(token_values):
            raise ValueError(f"Exercise {exercise['id']} answer tokens are missing")


def _assert_acyclic(topics):
    graph = {topic["id"]: list(topic["prerequisites"]) for topic in topics}
    visiting = set()
    visited = set()

    def visit(node):
        if node in visiting:
            raise ValueError(f"Prerequisite cycle detected at {node}")
        if node in visited:
            return
        visiting.add(node)
        for parent in graph[node]:
            visit(parent)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)


def validate_grammar_library():
    """Raise ``ValueError`` if the grammar library is structurally invalid."""
    if not isinstance(TOPICS, list) or len(TOPICS) < 30:
        raise ValueError("TOPICS must contain at least 30 topics")

    seen_topic_ids = set()
    seen_exercise_ids = set()
    for topic in TOPICS:
        if not isinstance(topic, dict) or set(topic) != TOPIC_KEYS:
            raise ValueError(f"Topic has wrong key set: {topic.get('id')!r}")
        topic_id = topic["id"]
        if not _nonempty(topic_id):
            raise ValueError("Topic id must be a non-empty string")
        if topic_id in seen_topic_ids:
            raise ValueError(f"Duplicate topic id: {topic_id}")
        seen_topic_ids.add(topic_id)
        if topic["level"] not in _MASTERY:
            raise ValueError(f"Topic {topic_id} has invalid level")
        if not isinstance(topic["prerequisites"], list):
            raise ValueError(f"Topic {topic_id} prerequisites must be a list")
        if topic_id in topic["prerequisites"]:
            raise ValueError(f"Topic {topic_id} cannot depend on itself")
        if not topic["lesson_ids"] or not all(item in _LESSON_IDS for item in topic["lesson_ids"]):
            raise ValueError(f"Topic {topic_id} has an unknown lesson id")
        if not topic["exercise_ids"]:
            raise ValueError(f"Topic {topic_id} has no existing exercise ids")
        for ex_id in topic["exercise_ids"]:
            exercise = _OBJECTIVE_EXERCISES.get(ex_id)
            if exercise is None:
                raise ValueError(f"Topic {topic_id} references unknown objective exercise {ex_id}")
            if exercise["lesson_id"] not in topic["lesson_ids"]:
                raise ValueError(f"Exercise {ex_id} does not belong to topic {topic_id} lessons")
        if topic["summary_uz"].count(".") < 2:
            raise ValueError(f"Topic {topic_id} summary needs at least two sentences")
        if not (3 <= len(topic["rules_en"]) <= 6) or not all(_nonempty(rule) for rule in topic["rules_en"]):
            raise ValueError(f"Topic {topic_id} needs 3-6 English rules")
        if not (3 <= len(topic["formula_table"]) <= 6):
            raise ValueError(f"Topic {topic_id} needs 3-6 formula rows")
        for row in topic["formula_table"]:
            if set(row) != {"form", "pattern", "example", "example_uz"} or not all(_nonempty(v) for v in row.values()):
                raise ValueError(f"Topic {topic_id} has a malformed formula row")
        if len(topic["examples"]) < 4:
            raise ValueError(f"Topic {topic_id} needs at least four examples")
        for row in topic["examples"]:
            if set(row) != {"en", "uz"} or not all(_nonempty(v) for v in row.values()):
                raise ValueError(f"Topic {topic_id} has a malformed example")
        if len(topic["common_mistakes"]) < 3:
            raise ValueError(f"Topic {topic_id} needs at least three common mistakes")
        for row in topic["common_mistakes"]:
            if set(row) != {"wrong", "right", "why_uz"} or not all(_nonempty(v) for v in row.values()):
                raise ValueError(f"Topic {topic_id} has a malformed mistake")
        if len(topic["exceptions"]) < 1:
            raise ValueError(f"Topic {topic_id} needs at least one exception")
        for row in topic["exceptions"]:
            if set(row) != {"title_uz", "detail_uz", "example", "example_uz"} or not all(_nonempty(v) for v in row.values()):
                raise ValueError(f"Topic {topic_id} has a malformed exception")
        practice = topic["practice"]
        if set(practice) != {"beginner", "intermediate", "advanced"}:
            raise ValueError(f"Topic {topic_id} practice must have three levels")
        for level, exercises in practice.items():
            if not isinstance(exercises, list) or not exercises:
                raise ValueError(f"Topic {topic_id} has empty {level} practice")
            for exercise in exercises:
                _validate_exercise(exercise, topic_id, seen_exercise_ids)
        homework = topic["homework"]
        if len(homework) != 3 or len({item.get("task") for item in homework if isinstance(item, dict)}) != 3:
            raise ValueError(f"Topic {topic_id} needs three unique homework items")
        for item in homework:
            if set(item) != {"task", "task_uz", "answer_guidance"} or not all(_nonempty(v) for v in item.values()):
                raise ValueError(f"Topic {topic_id} has malformed homework")
        mastery = topic["mastery"]
        if set(mastery) != {"required_correct", "required_accuracy", "min_levels"}:
            raise ValueError(f"Topic {topic_id} has malformed mastery")
        if not isinstance(mastery["required_correct"], int) or mastery["required_correct"] < 4:
            raise ValueError(f"Topic {topic_id} required_correct is too low")
        if not isinstance(mastery["required_accuracy"], int) or not 70 <= mastery["required_accuracy"] <= 95:
            raise ValueError(f"Topic {topic_id} required_accuracy is out of range")
        if mastery["min_levels"] not in (2, 3):
            raise ValueError(f"Topic {topic_id} min_levels must be 2 or 3")

    for topic in TOPICS:
        for parent in topic["prerequisites"]:
            if parent not in seen_topic_ids:
                raise ValueError(f"Topic {topic['id']} has missing prerequisite {parent}")
    _assert_acyclic(TOPICS)

    for topic in TOPICS:
        payload = public_topic_payload(topic)
        for exercises in payload["practice"].values():
            for exercise in exercises:
                leaked = {"answer", "acceptable", "feedback_correct", "feedback_incorrect"} & set(exercise)
                if leaked:
                    raise ValueError(f"Public payload leaks {leaked} in {exercise['id']}")


validate_grammar_library()
