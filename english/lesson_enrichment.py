"""Topic-specific enrichment for every lesson in the NOVA English curriculum.

This module only adds explanatory content. It never edits the source lessons and
never changes exercise answers, scoring, services or views.
"""

from __future__ import annotations

from copy import deepcopy

from .content import EXERCISES, LESSONS
from .content_i18n import language, russian


ENRICHMENT_KEYS = {
    "detailed_explanation_uz", "usage_notes_uz", "exception_notes",
    "formula_table", "homework", "answer_explanations",
}

_LESSON_BY_ID = {lesson["id"]: lesson for lesson in LESSONS}
_EXERCISE_BY_ID = {exercise["id"]: exercise for exercise in EXERCISES}
_EXERCISES_BY_LESSON = {
    lesson_id: [
        _EXERCISE_BY_ID[exercise_id]
        for exercise_id in lesson["exercises"]
        if exercise_id in _EXERCISE_BY_ID
    ]
    for lesson_id, lesson in _LESSON_BY_ID.items()
}


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _format_answer(value):
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, dict):
        return "; ".join(f"{key} -> {_format_answer(item)}" for key, item in value.items())
    if isinstance(value, (list, tuple)):
        return ", ".join(_format_answer(item) for item in value)
    return str(value)


def _model_or_answer(exercise):
    if "answer" in exercise:
        return exercise["answer"]
    return exercise.get("model_answer", "")


def _formula_table(lesson):
    structures = lesson.get("structures", {})
    formulas = lesson.get("formulas", [])
    examples = lesson.get("examples", [])
    preferred = [
        ("Positive", "positive"),
        ("Negative", "negative"),
        ("Question", "question"),
    ]
    rows = []
    for index, (form, key) in enumerate(preferred):
        pattern = formulas[index] if index < len(formulas) else structures.get(key, "")
        example = structures.get(key) or examples[min(index, len(examples) - 1)]["en"]
        example_uz = examples[min(index, len(examples) - 1)]["uz"]
        rows.append({
            "form": form,
            "pattern": pattern,
            "example": example,
            "example_uz": example_uz,
        })
    for extra_index, pattern in enumerate(formulas[3:], start=4):
        if len(rows) >= 6:
            break
        example = examples[(extra_index - 1) % len(examples)]
        rows.append({
            "form": f"Additional pattern {extra_index - 3}",
            "pattern": pattern,
            "example": example["en"],
            "example_uz": example["uz"],
        })
    return rows[:6]


def _homework(title_uz, focus_uz):
    return [
        {
            "task": f"Write six original sentences about {title_uz} using {focus_uz}. Underline the target structure in each sentence.",
            "task_uz": f"{title_uz} mavzusida {focus_uz} yordamida oltita mustaqil gap yozing. Har bir gapda asosiy tuzilmani tagiga chizing.",
            "answer_guidance": "Har bir gap mavzuga oid bo'lishi, qoidaga mos kelishi va ma'nosi aniq bo'lishi kerak.",
        },
        {
            "task": f"Transform two lesson examples into negative and question forms, keeping the same time reference.",
            "task_uz": "Darsdagi ikkita misolni zamon va ma'noni o'zgartirmasdan inkor hamda savol shaklida qayta yozing.",
            "answer_guidance": "Yordamchi fe'l, inkor va savol tartibi asl zamon bilan mos bo'lishini tekshiring.",
        },
        {
            "task": f"Explain one exception for {focus_uz} in three Uzbek sentences and add one new English example.",
            "task_uz": f"{focus_uz} bo'yicha bitta istisnoni uchta o'zbekcha gap bilan tushuntiring va bitta yangi inglizcha misol qo'shing.",
            "answer_guidance": "Tushuntirish aniq atamalardan foydalanishi, misol esa mavzu qoidasiga mos bo'lishi kerak.",
        },
    ]


def _localized_homework(lesson):
    """Build homework prompts in the active UI language.

    The cached catalogue keeps the original key set for validation; this
    request-time copy replaces the mixed-language generator output so each
    locale sees only its own language.
    """
    active = language()
    title_en = lesson.get("title") or lesson["id"]
    title_uz = lesson.get("title_uz") or title_en
    title_ru = lesson.get("title_ru") or russian(title_uz) or title_en

    if active == "ru":
        return [
            {
                "task": f"Напишите шесть оригинальных предложений по теме «{title_ru}». Подчеркните целевую структуру в каждом предложении.",
                "task_uz": title_uz,
                "answer_guidance": "Каждое предложение должно относиться к теме, соответствовать правилу и иметь ясный смысл.",
            },
            {
                "task": "Преобразуйте два примера из урока в отрицательную и вопросительную формы, сохранив ту же временную отнесённость.",
                "task_uz": "Darsdagi ikkita misolni zamon va ma'noni o'zgartirmasdan inkor hamda savol shaklida qayta yozing.",
                "answer_guidance": "Проверьте, что порядок вспомогательного глагола, отрицания и вопроса соответствует исходному времени.",
            },
            {
                "task": f"Объясните одно исключение по теме «{title_ru}» тремя предложениями на русском языке и добавьте один новый пример на английском.",
                "task_uz": title_uz,
                "answer_guidance": "Объяснение должно использовать точные термины, а пример должен соответствовать правилу по этой теме.",
            },
        ]
    if active == "uz":
        rows = deepcopy(_homework(title_uz, lesson.get("focus_uz") or title_uz))
        for row in rows:
            row["task"] = row["task_uz"]
        return rows
    return [
        {
            "task": f"Write six original sentences about {title_en}. Underline the target structure in each sentence.",
            "task_uz": title_uz,
            "answer_guidance": "Each sentence should match the topic, follow the rule and have a clear meaning.",
        },
        {
            "task": "Transform two lesson examples into negative and question forms, keeping the same time reference.",
            "task_uz": "Darsdagi ikkita misolni zamon va ma'noni o'zgartirmasdan inkor hamda savol shaklida qayta yozing.",
            "answer_guidance": "Check that the auxiliary verb, negation and question order match the original tense.",
        },
        {
            "task": f"Explain one exception for {title_en} in three sentences and add one new English example.",
            "task_uz": title_uz,
            "answer_guidance": "The explanation should use precise terms, and the example should follow the rule.",
        },
    ]


def _localized_deep_dive(lesson, result):
    """Add explicit Russian fields for enrichment prose at request time.

    The static catalogue is validated in its original schema; these extra
    keys exist only on the per-request copy consumed by the template.
    """
    if language() != "ru":
        return

    detail = russian(result["detailed_explanation_uz"])
    if not detail:
        parts = [lesson.get("explanation_ru", "")]
        parts.extend(lesson.get("rules_ru") or [])
        for key in ("contrast_ru", "exception_ru"):
            if lesson.get(key):
                parts.append(lesson[key])
        detail = " ".join(str(part).strip() for part in parts if part).strip()
    if detail:
        result["detailed_explanation_ru"] = detail

    result["usage_notes_ru"] = [
        russian(note) or note for note in result["usage_notes_uz"]
    ]

    for index, note in enumerate(result["exception_notes"]):
        note["title_ru"] = (
            russian(note.get("title_uz", "")) or note.get("title_uz", "")
        )
        detail_ru = russian(note.get("detail_uz", ""))
        if not detail_ru:
            if index == 0 and lesson.get("exception_ru"):
                detail_ru = lesson["exception_ru"]
            else:
                focus = lesson.get("focus_ru") or ""
                detail_ru = (
                    f"Этот пример показывает правило «{focus}». "
                    "Используйте его как образец."
                )
        note["detail_ru"] = detail_ru
        example_ru = (
            russian(note.get("example_uz", ""))
            or russian(note.get("example", ""))
        )
        if example_ru:
            note["example_ru"] = example_ru

    for row in result["formula_table"]:
        example_ru = russian(row.get("example_uz", "")) or russian(row.get("example", ""))
        if example_ru:
            row["example_ru"] = example_ru


def _exception_notes(lesson, extra, focus_uz):
    example = lesson["examples"][0]
    return [
        {
            "title_uz": extra[0],
            "detail_uz": extra[1],
            "example": extra[2],
            "example_uz": extra[3],
        },
        {
            "title_uz": "Dars misolidagi qo'llanish",
            "detail_uz": f"{focus_uz} qoidasi \"{example['en']}\" gapida aniq ko'rinadi; bu misolni namuna sifatida ishlating.",
            "example": example["en"],
            "example_uz": example["uz"],
        },
    ]


def _answer_explanations(lesson_id, rules):
    """Build answer notes in the active UI language.

    The catalogue gives each drill a short, question-specific explanation in
    Uzbek and Russian. English keeps the concise rule wording from the lesson.
    """
    result = {}
    rules = tuple(rules) or ("the target rule",)
    active = language()
    exercises = _EXERCISES_BY_LESSON[lesson_id]
    for index, exercise in enumerate(exercises):
        rule = rules[index % len(rules)]
        answer = _format_answer(_model_or_answer(exercise))
        if active == "ru":
            detail = (
                exercise.get("explanation_ru")
                or russian(exercise.get("explanation_uz", ""))
                or rule
            )
            pair = {
                "correct": f"Верно: {answer}. {detail}",
                "incorrect": f"Неверно: правильный ответ — {answer}. {detail}",
            }
        elif active == "uz":
            detail = exercise.get("explanation_uz") or rule
            pair = {
                "correct": f"To'g'ri: {answer}. {detail}",
                "incorrect": f"Noto'g'ri: to'g'ri javob — {answer}. {detail}",
            }
        else:
            pair = {
                "correct": f"Correct: {answer}. {rule}",
                "incorrect": f"Not quite: the correct answer is {answer}. {rule}",
            }
        result[exercise["id"]] = pair
    return result


_SPECS = {}


# --- LESSON_SPECS_START ---
_SPECS["a1-foundations-u1-l1"] = {
    "detail": "Salomlashish inglizcha muloqotni boshlaydigan eng oddiy vositadir. Hello va Hi ko'pincha bir xil ma'noda keladi, lekin Hi ko'proq norasmiy hisoblanadi. O'zini tanishtirishda 'My name is ...' yoki 'I am ...' tuzilmalari ishlatiladi. Good morning, Good afternoon va Good evening kun vaqtiga qarab tanlanadi. Suhbatni davom ettirish uchun 'Nice to meet you' va 'How are you?' kabi iboralar qo'shiladi. Shuning uchun birinchi gapni to'g'ri tanlash butun suhbat ohangini belgilaydi.",
    "notes": [
        "Hello va Hi odatda bir-birining o'rnida ishlatiladi, lekin Hi do'stlar orasida ko'proq uchraydi.",
        "O'z ismingizni aytganda 'I am name' emas, 'My name is ...' yoki 'I am ...' deying.",
        "Rasmiy vaziyatda first 'Good morning' yoki 'Good afternoon', keyin ism va lavozim qo'shiladi.",
    ],
    "exception": ("Norasmiy Hi", "Hi ko'proq tanish odamlar bilan ishlatiladi; rasmiy uchrashuvda Hello yoki Good morning afzal.", "Hi, my name is Ali.", "Assalomu alaykum, ismim Ali."),
    "focus_uz": "salomlashish va o'zini tanishtirish iboralari",
    "rules": (
        "hello is the greeting here; chair, window and book are classroom objects, not greetings.",
        "Hi answers Hello, I am fine thanks answers How are you, See you soon answers Goodbye, and You are welcome answers Thank you.",
    ),
}
_SPECS["a1-foundations-u1-l2"] = {
    "detail": "Artikllar otning yangi yoki allaqachon ma'lum ekanligini ko'rsatadi. Bitta yangi, sanaladigan ot oldida a yoki an ishlatiladi: unli tovush oldidan an, undosh oldidan a keladi. Biror narsa ikkinchi marta tilga olinganda yoki butunlay ma'lum bo'lganda the ishlatiladi. Umumiy ma'noda kelingan ko'plik va sanalmaydigan otlarda artikel odatda yozilmaydi. Masalan, 'I have a pen. The pen is blue.' gapida birinchi pen yangi, ikkinchisi esa ma'lum. Shu farqni tushunish artikl xatolarining oldini oladi.",
    "notes": [
        "An faqat yozilishiga emas, talaffuzdagi unli tovushga bog'liq: an hour, a university.",
        "Ikkinchi marta tilga olingan ot oldida odatda the kerak.",
        "Umumiy ma'noda 'Water is important' deyiladi, 'The water is important' emas.",
    ],
    "exception": ("Yagona narsalar", "Sun, moon, sky kabi yagona obyektlar odatda the bilan ishlatiladi.", "The sun rises in the east.", "Quyosh sharqdan chiqadi."),
    "focus_uz": "artikllar",
    "rules": (
        "a is used before consonant-sounding singular nouns, and the refers back to the brother and sister already mentioned.",
        "an is required before engineer because the word begins with a vowel sound.",
    ),
}
_SPECS["a1-foundations-u2-l1"] = {
    "detail": "Raqamlar va tovushlar darsida 13 va 30 kabi o'xshash sonlarni farqlash muhim. Thirteen da urg'i ikkinchi bo'g'inga, thirty da esa birinchi bo'g'inga tushadi. Ingliz tilidagi /θ/ tovushi til uchi bilan talaffuz qilinadi va /s/ dan farqlanadi: think va sink bir xil emas. So'z oxiridagi -s ham uch xil o'qiladi: cats /s/, dogs /z/, buses /ɪz/. Raqamlarni eshitishda urg'i va oxirgi tovushga diqqat qilish javobni tez topishga yordam beradi.",
    "notes": [
        "Thirteen va thirty farqini urg'i bilan ajrating: thirTEEN va THIRty.",
        "Think, thank, three so'zlari /θ/ bilan, sink va see esa /s/ bilan boshlanadi.",
        "Telefon raqamlarini aytganda raqamlarni alohida, sekin va aniq talaffuz qiling.",
    ],
    "exception": ("Oxirgi -s", "Ko'plik qo'shimchasi oldidagi tovushga qarab /s/, /z/ yoki /ɪz/ bo'lib o'qiladi.", "cats /s/, dogs /z/, buses /ɪz/", "cats /s/, dogs /z/, buses /ɪz/."),
    "focus_uz": "raqamlar va asosiy tovushlar",
    "rules": (
        "think begins with the /θ/ sound, while sink begins with /s/ and this begins with /ð/.",
        "13 is written thirteen, with stress on the second syllable, not thirty.",
    ),
}
_SPECS["a1-foundations-u2-l2"] = {
    "detail": "Predloglar joy va vaqt munosabatini bildiradi. In keng joylar, oylar, yillar va fasllar bilan, on yuzalar, kunlar va sanalar bilan, at esa aniq soatlar hamda nuqtalar bilan ishlatiladi. Masalan, 'The book is on the table' da kitob yuzada, 'We meet at five' da esa aniq vaqt ko'rsatilgan. 'My birthday is in May' gapida oy uchun in kerak. Predlogni tanlashda so'zning ma'nosiga emas, butun vaqt yoki joy iborasiga qarash kerak. Shu qoidani oddiy gaplarda mashq qilish keyingi darajalarda muhim asos bo'ladi.",
    "notes": [
        "Oylar, yillar va fasllar bilan in ishlatiladi: in May, in 2026, in winter.",
        "Kunlar, sanalar va yuzalar bilan on ishlatiladi: on Monday, on 12 March, on the desk.",
        "Aniq soat va joylashish nuqtasi bilan at ishlatiladi: at six, at the station.",
    ],
    "exception": ("Kundalik iboralar", "At night va at the weekend kabi iboralar umumiy qoidadan ko'ra butun holda o'rganiladi.", "We met at the weekend.", "Dam olish kunida uchrashdik."),
    "focus_uz": "vaqt va joy predloglari",
    "rules": (
        "on is used for surfaces and at is used for exact clock times, so on the table and at five o'clock are correct.",
        "May is a month, so the preposition in is needed before it.",
    ),
}
_SPECS["a1-daily-life-u1-l1"] = {
    "detail": "Qisqa o'qish matnida asosiy maqsad har bir so'zni tarjima qilish emas, balki kerakli ma'lumotni tez topishdir. Matn odatda kundalik tartibni vaqt iboralari bilan tasvirlaydi: at seven, then, after that kabi so'zlar voqealar ketma-ketligini ko'rsatadi. Savolga javob berishdan oldin matndagi aniq gapni topish kerak. Masalan, maktab boshlanish vaqti so'ralsa, 'school starts' iborasi atrofidan izlash eng to'g'ri usul. Agar matnda aniq vaqt yozilgan bo'lsa, taxmin qilish emas, shu dalilga tayanish lozim. Bu ko'nikma keyingi, uzunroq matnlarda ham foydali bo'ladi.",
    "notes": [
        "Avval savolni o'qing, keyin matndan shu ma'lumotni izlang.",
        "Vaqt iboralari javobni topish uchun eng ishonchli belgidir.",
        "Har so'zni tarjima qilish o'rniga asosiy harakat va vaqtga e'tibor bering.",
    ],
    "exception": ("Dalilsiz javob", "Matnda yo'q ma'lumotni taxmin qilish noto'g'ri; javob matndagi gapga asoslanishi kerak.", "The text says school starts at eight.", "Matnda maktab sakkizda boshlanishi aytilgan."),
    "focus_uz": "o'qishda asosiy ma'lumotni topish",
    "rules": (
        "the passage says Ali goes to school at eight, so at eight matches the stated time.",
        "the passage states that Ali gets up at seven, so the statement is true.",
    ),
}
_SPECS["a1-daily-life-u1-l2"] = {
    "detail": "Vaqtni aytishda ingliz tili aniq qoidalarga ega. To'liq soat uchun 'It is seven o'clock' deyiladi. 30 daqiqa uchun 'half past' iborasi, 15 daqiqa uchun esa 'a quarter past' yoki 'a quarter to' ishlatiladi. 'Past' soatdan o'tgan daqiqani, 'to' esa keyingi soatgacha qolgan daqiqani bildiradi. Shuning uchun 7:30 'half past seven', 8:45 esa 'a quarter to nine' bo'ladi. 'Seven and thirty' kabi shakllar tushunarli bo'lsa-da, standart ingliz tilida ishlatilmaydi. Vaqtni so'rash uchun 'What time is it?' yoki 'What time does the bus leave?' deyish mumkin.",
    "notes": [
        "Half past faqat 30 daqiqa uchun ishlatiladi.",
        "Quarter to keyingi soatga 15 daqiqa qolganini bildiradi.",
        "Savolda 'What time is it?' iborasi eng keng tarqalgan.",
    ],
    "exception": ("Past va to", "Past va to birga ishlatilmaydi; 15 daqiqa uchun birini tanlang.", "It is a quarter to nine.", "Soat to'qqizga chorak qoldi."),
    "focus_uz": "vaqtni aytish iboralari",
    "rules": (
        "7:30 is half past seven; seven and thirty is not the standard English time phrase.",
        "9:15 is a quarter past nine, so the missing word after quarter is past.",
    ),
}
_SPECS["a1-daily-life-u2-l1"] = {
    "detail": "Oila a'zolarini bildiruvchi so'zlar ingliz tilida aniq tuzilma bilan o'rganiladi. Onangizning yoki otangizning akasi uncle, opa-singlisi esa aunt deb ataladi. Ularning farzandi siz uchun cousin bo'ladi. Grandmother va grandfather esa ota-onaning onasi va otasini bildiradi. Egalikni ko'rsatish uchun ot oxiriga 's qo'shiladi: my father's sister. Bu iboralar oddiy bo'lsa-da, noto'g'ri tarjima qilish oson, shuning uchun ularni oilaviy munosabatlar bilan bog'lab o'rganish kerak. Keyingi darslarda bu so'zlar o'z oilangizni tasvirlashda ishlatiladi.",
    "notes": [
        "Aunt ayol, uncle esa erkak qarindosh uchun ishlatiladi.",
        "Cousin aka-uka yoki opa-singilning farzandini bildiradi.",
        "Egalik uchun apostrof va s qo'shiladi: my mother's brother.",
    ],
    "exception": ("Keng oila", "Ba'zi tillarda amaki, tog'a va xola farqlari boshqacha; ingliz tilida uncle va aunt umumiy so'zlardir.", "My uncle lives in Samarkand.", "Amakim Samarqandda yashaydi."),
    "focus_uz": "oila a'zolari",
    "rules": (
        "your mother's brother is your uncle, not your aunt or cousin.",
        "your father's sister is your aunt; aunt is female and uncle is male.",
    ),
}
_SPECS["a1-daily-life-u2-l2"] = {
    "detail": "Oilangiz haqida yozganda gaplar odatda 'There are ... people in my family' bilan boshlanadi. Keyin har bir odam uchun 'He is ...', 'She is ...', 'He works ...' yoki 'She studies ...' kabi oddiy tuzilmalar ishlatiladi. Ko'plik uchun there are, birlik uchun there is kerak. Kasb yoki yoshni aytganda artikel va kasb nomi mos kelishi lozim: 'My mother is a doctor.' Oxirida birgalikda qiladigan ishingizni qo'shsangiz, matn tugallangan tuyuladi. Namuna javobdagi kabi qisqa, lekin ma'lumotga boy gaplar yetarli. O'z matningizda ham kamida ikki kishini tasvirlang.",
    "notes": [
        "Ko'plik son uchun there is emas, there are ishlatiladi.",
        "Kasb nomi odatda artikel oladi: a doctor, a teacher, a driver.",
        "Oxirgi gapga 'We like ...' yoki 'We enjoy ...' qo'shib matnni yakunlang.",
    ],
    "exception": ("There is va there are", "Bir necha odam haqida gapirganda there are kerak.", "There are four people in my family.", "Mening oilamda to'rt kishi bor."),
    "focus_uz": "oila haqida yozish",
    "rules": (
        "There are is required because four people is plural, and the model describes each family member with He/She is.",
        "There are four people in my family is the natural English equivalent of the Uzbek sentence.",
    ),
}
_SPECS["a1-basic-grammar-u1-l1"] = {
    "detail": "Hozirgi oddiy zamon odatlar, faktlar va takrorlanadigan harakatlarni ifodalaydi. I, you, we, they bilan fe'l asosiy shaklda qoladi. He, she, it bilan esa fe'lga -s yoki -es qo'shiladi. Savol va inkor do/does yordamida yasaladi, does ishlatilganda asosiy fe'l -s ni yo'qotadi. Masalan, 'He works' va 'He does not work' shakllarini solishtiring. Ko'p xatolar aynan does dan keyingi fe'lga -s qo'shishdan kelib chiqadi. Shu qoidani oddiy gaplar bilan mashq qilish keyingi zamonlarni o'rganish uchun poydevor bo'ladi.",
    "notes": [
        "Third person singular uchun fe'l oxiriga -s yoki -es qo'shiladi.",
        "Does not va doesn't dan keyin fe'l asosiy shaklda bo'ladi.",
        "Do va does savoldan keyin ham asosiy fe'l o'zgarmaydi.",
    ],
    "exception": ("Doesdan keyin", "Does yordamchi bo'lganda asosiy fe'lga -s qo'shilmaydi.", "Does he like music?", "U musiqani yoqtiradimi?"),
    "focus_uz": "hozirgi oddiy zamon",
    "rules": (
        "works takes -s with he, and do not like is the correct negative with they.",
        "does not like is correct with she, and the main verb stays in the base form.",
    ),
}
_SPECS["a1-basic-grammar-u1-l2"] = {
    "detail": "Hozirgi davomli zamon hozir yoki shu atrofda sodir bo'layotgan harakatlarni bildiradi. U am, is, are va fe'lning -ing shaklidan tashkil topadi. Bog'lovchi fe'l egaga qarab tanlanadi: I am, he/she/it is, we/you/they are. Inkor shaklda not yordamchidan keyin qo'yiladi, savolda esa yordamchi egadan oldin keladi. 'She is reading a book now' gapida harakat ayni paytda davom etyapti. Vaqtinchalik holatlar ham shu zamon bilan ifodalanadi, masalan 'We are staying with friends this week'. Shu farqni oddiy zamon bilan solishtirib o'rganish foydali.",
    "notes": [
        "Am/is/are dan keyin har doim -ing shakli keladi.",
        "Savolda Is she ...? tartibi ishlatiladi, Is she sleeps? emas.",
        "Temporary vaziyatlar uchun ham present continuous mos keladi.",
    ],
    "exception": ("Holat fe'llari", "Know, love, believe kabi fe'llar odatda -ing shaklida ishlatilmaydi.", "I know him.", "Men uni taniyman."),
    "focus_uz": "hozirgi davomli zamon",
    "rules": (
        "is reading is present continuous with is plus -ing, which matches the word now.",
        "She is reading a book now is the correct subject-auxiliary-verb order.",
    ),
}
_SPECS["a1-basic-grammar-u2-l1"] = {
    "detail": "O'zini tanishtirish nafaqat ismni aytish, balki qisqa va tabiiy suhbat qurishdir. Avval ism, keyin qayerdan ekanligingiz, so'ngra ish yoki o'qish va bitta qiziqishingiz aytiladi. 'Hi, I am Anvar and I am from Uzbekistan' shakli oddiy va tushunarli namunadir. Suhbatni davom ettirish uchun 'What about you?' kabi qarama-qarshi savol qo'shish mumkin. 'My name is ...' bilan 'I am ...' bir xil vazifani bajaradi, lekin ularni aralashtirib 'My name I am' deb yozish xato. Qisqa to'xtashlar va aniq tartib tanishtiruvni ishonchli qiladi.",
    "notes": [
        "Ism va mamlakatni alohida gaplar bilan ham aytish mumkin.",
        "Oxirida 'What about you?' qo'shsangiz, suhbat davom etadi.",
        "My name is va I am ni aralashtirmang.",
    ],
    "exception": ("Qisqartma shakl", "Norasmiy nutqda 'I'm' keng qo'llanadi, lekin rasmiy yozuvda 'I am' afzal.", "I am from Bukhara.", "Men Buxorodanman."),
    "focus_uz": "o'zini tanishtirish",
    "rules": (
        "the model introduction gives the name, country and one interest in clear sentences.",
        "My name is Ali uses is after name, and I am from Uzbekistan uses am after I.",
    ),
}
_SPECS["a1-basic-grammar-u2-l2"] = {
    "detail": "Tinglash darsida ma'ruzachining aytgan so'zlariga tayanib javob berish kerak. Tanishtiruvni tinglayotganda avval ismni, keyin shahar yoki mamlakatni, so'ngra kasb yoki o'qish joyini ajratib oling. Agar bitta so'z eshitilmay qolsa, keyingi gapga e'tibor qarating; umumiy ma'no saqlanib qoladi. Namunadagi matnda ma'ruzachi Toshkentdan ekanligi va til maktabida o'qishi aytilgan. Tinglash natijasini tekshirish uchun javobni transkript bilan solishtirish eng ishonchli usul. Audio mavjudligi haqida da'vo qilmasdan, faqat matn asosida ishlash kerak.",
    "notes": [
        "Eshitish paytida faqat asosiy ma'lumotlarni yozib oling.",
        "Bir so'z qolib ketsa, keyingi gapdan ma'noni tiklashga harakat qiling.",
        "Javobni transkriptdagi aniq so'z bilan tekshiring.",
    ],
    "exception": ("Taxmin qilish", "Eshitilmagan so'zni o'zicha to'ldirish noto'g'ri; matndagi dalil ustun turadi.", "She studies at a language school.", "U til maktabida o'qiydi."),
    "focus_uz": "tinglash orqali ma'lumot olish",
    "rules": (
        "the script says the speaker is from Tashkent, so the statement is true.",
        "the script uses the phrase language school, so language is the missing word.",
    ),
}
_SPECS["b1-experience-u1-l1"] = {
    "detail": "Hozirgi tugallangan zamon o'tgan tajribani hozirgi bilan bog'laydi. U have yoki has va o'tgan participle shaklidan tashkil topadi. I, you, we, they bilan have, he, she, it bilan has ishlatiladi. Ever, never, already, yet va just ko'pincha shu zamon bilan birga keladi. Muhim qoida shundaki, yesterday yoki last year kabi aniq tugallangan vaqt iboralari bilan bu zamon ishlatilmaydi; bunday hollarda oddiy o'tgan zamon kerak. 'I have visited three countries' gapida natija va tajriba hozir ham muhim. Shu farqni tushunish experience haqidagi suhbatlarda xatolarning oldini oladi.",
    "notes": [
        "Have/has dan keyin past participle shakli keladi: visited, ridden, been.",
        "Yet odatda gap oxirida, already esa gap o'rtasida keladi.",
        "Aniq o'tgan vaqt bilan Present Perfect ishlatilmaydi.",
    ],
    "exception": ("Been va gone", "Been deganda borib qaytish, gone deganda esa ketish va hali qaytmaslik tushuniladi.", "She has been to London twice.", "U Londonda ikki marta bo'lgan."),
    "focus_uz": "hozirgi tugallangan zamon",
    "rules": (
        "have visited and has never tried are present perfect forms with the correct auxiliary and past participle.",
        "ridden is the past participle of ride, which is required after Have you ever.",
    ),
}
_SPECS["b1-experience-u1-l2"] = {
    "detail": "Hozirgi tugallangan davomli zamon bir harakatning o'tmishdan hozirgacha qancha davom etganini ta'kidlaydi. U have/has been va fe'lning -ing shaklidan tashkil topadi. For davr miqdorini, since esa boshlang'ich nuqtani ko'rsatadi: for two hours, since 2021. Ko'rinadigan natija ham muhim bo'lishi mumkin, masalan charchash, ho'l kiyim yoki tartibsiz xona. Lekin know, like, own kabi holat fe'llari odatda bu zamonda ishlatilmaydi. 'She has been studying all morning' gapida o'qish ertalabdan beri davom etyapti va natija hozir ham seziladi. Shu sabab oddiy Present Perfect bilan farqni bilish kerak.",
    "notes": [
        "Been dan keyin har doim -ing shakli keladi.",
        "For davr uzunligini, since esa boshlanish vaqtini bildiradi.",
        "Holat fe'llari uchun Present Perfect ishlatish afzal.",
    ],
    "exception": ("Natijaga e'tibor", "Agar faqat tugallangan natija muhim bo'lsa, Present Perfect ishlatiladi.", "I have written the report.", "Men hisobotni yozib qo'ydim."),
    "focus_uz": "hozirgi tugallangan davomli zamon",
    "rules": (
        "have been studying is correct because been must be followed by the -ing form.",
        "She has been studying all morning is the right subject-auxiliary-verb order for present perfect continuous.",
    ),
}
_SPECS["b1-experience-u2-l1"] = {
    "detail": "Hobbi haqidagi suhbatni tinglashda faqat mashg'ulot nomini emas, uning qanchalik tez-tez qilinishini va sababini ham ajratish kerak. 'Twice a week' kabi chastota iboralari muhim ma'lumot beradi. 'Because it helps me relax' kabi sabab gaplari suhbatchining fikrini tushuntiradi. Ikkita odam gaplashayotganda har birining so'zini alohida kuzatish kerak, aks holda kim nimani aytgani aralashib ketadi. So'nggi paytlardagi harakatlar uchun 'I have been collecting stamps since school' kabi tuzilmalar uchraydi. Tinglash yakunida olingan izohlarni qisqa xulosa bilan tekshirish foydali.",
    "notes": [
        "Chastota so'zlarini yozib oling: once, twice, every day.",
        "Because va so sabab-natija munosabatini ko'rsatadi.",
        "Ikkala suhbatdoshingizning fikrini alohida belgilang.",
    ],
    "exception": ("Fikr va sabab", "Hobbi nomini bilish yetarli emas; sabab ham javob tarkibiga kirishi mumkin.", "I go swimming because it helps me relax.", "Men suzishga boraman, chunki u menga dam beradi."),
    "focus_uz": "tinglashda tafsilot va sabablarni ajratish",
    "rules": (
        "the conversation says she goes swimming twice a week, which gives the frequency.",
        "the man does not say he enjoys cooking, so the statement is false.",
    ),
}
_SPECS["b1-experience-u2-l2"] = {
    "detail": "Tajriba bilan bo'lishishda odatda avval Present Perfect ishlatilib umumiy tajriba kiritiladi, keyin esa Past Simple bilan tafsilotlar qo'shiladi. Masalan, 'I have visited Istanbul twice' dan keyin 'I went there last year with my sister' deyish tabiiy. Qisqa javob bilan to'xtamaslik, bir tafsilot va bir qo'shimcha savol qo'shish suhbatni davom ettiradi. 'That sounds interesting' kabi munosabat iboralari tinglovchini qiziqtiradi. Hikoyada aniq vaqt, joy yoki odam bo'lsa, o'tgan oddiy zamon talab qilinadi. Bu tuzilma suhbatni ham, yozma hikoyani ham tirik qiladi.",
    "notes": [
        "Present Perfect tajribani kiritadi, Past Simple uning tafsilotlarini beradi.",
        "That sounds fun kabi iboralar munosabat bildiradi.",
        "Hikoya oxirida qo'shimcha savol bering.",
    ],
    "exception": ("Aniq vaqt", "Aniq vaqt bilan Present Perfect emas, Past Simple ishlatiladi.", "I went there last year.", "Men u yerga o'tgan yili borgandim."),
    "focus_uz": " tajriba bilan bo'lishish",
    "rules": (
        "the speaking model introduces the experience with I have visited and then adds Past Simple details.",
        "reading clubs is what the library offers in the evening according to the passage.",
    ),
}
_SPECS["b1-work-u1-l1"] = {
    "detail": "Ish joyi lugati kasblar, vazifalar va hamkasblar bilan bog'liq so'zlarni o'z ichiga oladi. Colleague siz bilan bir joyda ishlaydigan odam, deadline esa ish tugatilishi kerak bo'lgan oxirgi muddatdir. Apply for a job ishga ariza topshirish, attend a meeting esa yig'ilishda qatnashish degan ma'noni beradi. Ko'plikda colleague so'ziga -s qo'shiladi: many colleagues. Ba'zi iboralar old qo'shimcha bilan emas, butun holda o'rganiladi. Bu so'zlar ish e'loni va rasmiy xat darslarida yana uchraydi, shuning uchun ularni misol gaplar bilan yodlash samarali.",
    "notes": [
        "Colleague hamkasb degan ma'noni beradi, customer esa mijoz.",
        "Many dan keyin ko'plik shakli: many colleagues.",
        "Apply for va attend kabi iboralarni butun holda o'rganing.",
    ],
    "exception": ("Participate va attend", "Yig'ilishda qatnashish uchun attend a meeting iborasi ishlatiladi.", "I attend a meeting every Monday.", "Men har dushanba yig'ilishda qatnashaman."),
    "focus_uz": "ish joyi lugati",
    "rules": (
        "a colleague is a person you work with; customer, neighbour and relative describe different relationships.",
        "apply for goes with a job, attend with a meeting, meet with a deadline and write with a report.",
    ),
}
_SPECS["b1-work-u1-l2"] = {
    "detail": "Ish e'lonini o'qiganda talablar va majburiyatlar alohida ko'rib chiqiladi. Requirements bo'limida ko'nikma va tajriba, Responsibilities bo'limida esa bajariladigan ishlar yoziladi. Essential va desirable so'zlari muhim: biri shart, ikkinchisi esa qo'shimcha afzallik. E'lon oxirida ariza topshirish muddati va qanday hujjatlar kerakligi ko'rsatilishi mumkin. 'You will report to the department manager' kabi gaplar kimga hisobot berilishini bildiradi. Faqat sarlavhaga qarab javob berish xato; butun e'lonni skan qilish kerak. Bu ko'nikma haqiqiy ish e'lonlarini tushunishda yordam beradi.",
    "notes": [
        "Essential va desirable so'zlarini farqlang.",
        "Sana va hujjatlar ko'pincha e'lon oxirida bo'ladi.",
        "Harakat fe'llari majburiyatlarni ko'rsatadi: manage, prepare, report.",
    ],
    "exception": ("Desirable talab", "Desirable ko'nikma shart emas, balki afzal ko'riladi.", "Desirable: knowledge of French.", "Afzallik: fransuz tilini bilish."),
    "focus_uz": "ish e'lonini o'qish",
    "rules": (
        "the advert states that good communication skills are required for the job.",
        "applicants should send a short cover letter with their CV.",
    ),
}
_SPECS["b1-work-u2-l1"] = {
    "detail": "Rasmiy elektron xat aniq maqsad, mos salomlashish va xushmuomala yakun bilan ajralib turadi. Mavzu satri xat nima haqida ekanligini darhol ko'rsatishi kerak. Agar qabul qiluvchi ma'lum bo'lsa, 'Dear Ms Azizova', bo'lmasa 'Dear Sir/Madam' yoziladi. Ma'lumot so'rash uchun 'I am writing to ask about ...' va 'Could you please ...?' kabi iboralar mos keladi. Information sanalmaydigan ot bo'lgani uchun unga -s qo'shilmaydi. Xat oxirida 'Yours sincerely' yoki 'Yours faithfully' ishlatiladi. Bu qoidalar xatni professional va tushunarli qiladi.",
    "notes": [
        "Ism ma'lum bo'lsa Yours sincerely, noma'lum bo'lsa Yours faithfully yozing.",
        "Could you please ...? xushmuomala so'rov shaklidir.",
        "Information ko'plik shakliga ega emas.",
    ],
    "exception": ("Rasmiy salom", "Hi guys kabi norasmiy iboralar rasmiy xatga mos kelmaydi.", "Dear Sir/Madam, I am writing to ask for information.", "Hurmatli janob/xonim, ma'lumot so'rab yozayapman."),
    "focus_uz": "rasmiy elektron xat yozish",
    "rules": (
        "the model email includes a purpose, a formal greeting and questions about dates, price and certificate.",
        "information is uncountable, so informations is wrong and information is correct.",
    ),
}
_SPECS["b1-work-u2-l2"] = {
    "detail": "Ba'zi fe'llardan keyin gerund, ba'zilaridan keyin infinitiv keladi. Enjoy, avoid, mind va suggest -ing shaklini talab qiladi. Decide, hope, want va agree esa to + fe'l bilan keladi. 'I enjoy reading reports' va 'She decided to buy a laptop' shu farqni ko'rsatadi. Start va continue kabi fe'llar ikkala shaklni qabul qilishi mumkin. Noto'g'ri shakl tanlash gapni tushunarsiz qilmasa-da, uni notabiiy qiladi. Shu sabab har bir fe'lning qo'shimcha shaklini misol bilan yodlash kerak.",
    "notes": [
        "Enjoy va avoid dan keyin -ing shakli keladi.",
        "Decide va hope dan keyin to + asosiy fe'l keladi.",
        "Inkor infinitiv not to shaklida yoziladi.",
    ],
    "exception": ("Ma'no farqi", "Remember doing o'tgan xotirani, remember to do esa qilinishi kerak ishni bildiradi.", "Remember to lock the door.", "Eshikni qulflashni unutma."),
    "focus_uz": "gerund va infinitiv",
    "rules": (
        "reading is a gerund and is required after enjoy.",
        "to buy is the infinitive required after decided.",
    ),
}
_SPECS["b1-future-u1-l1"] = {
    "detail": "Kelajak haqida gapirganda shaklni niyatga qarab tanlash kerak. Will ko'pincha shu daqiqada qilingan qaror, va'da yoki oddiy bashoratni bildiradi. Going to oldindan tuzilgan reja yoki ko'rinib turgan dalilga asoslangan bashorat uchun ishlatiladi. Present Continuous esa boshqa odam bilan qat'iy kelishilgan rejalarni ifodalaydi. Jadval va dasturlar uchun Present Simple kerak: The train leaves at 8:15. 'I think it will rain' da fikr va bashorat birga kelgan. Shu farqlarni bilish kelajak shakllarini ongli tanlashga yordam beradi.",
    "notes": [
        "I think bilan ko'pincha will ishlatiladi.",
        "Chipta sotib olingan reja uchun going to yoki Present Continuous mos keladi.",
        "Jadval uchun Present Simple ishlatiladi.",
    ],
    "exception": ("Dalilga asoslangan bashorat", "Bulutlarni ko'rib 'It is going to rain' deyiladi, 'will' esa ko'proq shaxsiy fikrni bildiradi.", "Look at the clouds! It is going to rain.", "Bulutlarga qarang! Yomg'ir yog'moqchi."),
    "focus_uz": "kelajak shakllari",
    "rules": (
        "will is the natural choice after I think for a simple prediction about the weather.",
        "leaves is present simple for a timetable, and are meeting is present continuous for a fixed arrangement.",
    ),
}
_SPECS["b1-future-u1-l2"] = {
    "detail": "Shartli gaplar shart va natijani bog'laydi. Nol shartli umumiy faktlar uchun, birinchi shartli real kelajak uchun ishlatiladi: If it rains, we will stay home. Ikkinchi shartli xayoliy hozirgi holatni bildiradi va If I had time, I would come shaklida keladi. Uchinchi shartli o'tgandagi xayoliy natijani ifodalaydi: If I had known, I would not have come. Muhim qoida shundaki, if bandida odatda will yoki would ishlatilmaydi. Mixed conditional esa o'tgan shart bilan hozirgi natijani bog'laydi. Bu tuzilmalar mantiqiy fikrlash va aniq bashorat qilish uchun zarur.",
    "notes": [
        "If bandida hozirgi zamon ishlatiladi, will esa natija qismida keladi.",
        "Ikkinchi shartli shart qismida o'tgan zamon kerak.",
        "Uchinchi shartli natijada would have + past participle bo'ladi.",
    ],
    "exception": ("Unless", "Unless 'agar ... bo'lmasa' degan ma'noni beradi va inkor bilan birga ishlatilmaydi.", "Unless you hurry, you will miss the train.", "Shoshilmasangiz, poyezdga ulgurmayasiz."),
    "focus_uz": "shartli gaplar",
    "rules": (
        "rains is present simple in the if-clause of a first conditional.",
        "If I had time, I would come is the correct second-conditional structure.",
    ),
}
_SPECS["b1-future-u2-l1"] = {
    "detail": "Rejalar haqida gapirganda oldindan tuzilgan reja va qat'iy uchrashuv farqlanadi. 'I am going to visit my grandparents' niyat yoki rejani bildiradi. 'I am meeting friends at six' esa boshqa odam bilan kelishilgan aniq tuzilmani ko'rsatadi. Ikkala tuzilma ham kelajak ma'nosiga ega, lekin ularning ishonch darajasi farqlanadi. Rejaga sabab qo'shish javobni to'liq qiladi: because I want to relax. Savol shaklida yordamchi egadan oldin keladi: 'What are you doing tomorrow?'. Bu dars og'zaki reja taqdimotida ham shu shakllardan foydalanishga o'rgatadi.",
    "notes": [
        "Going to shaxsiy reja yoki niyatni bildiradi.",
        "Present Continuous qat'iy kelishuvni bildiradi.",
        "Savolda Are you ...? yoki What are you doing ...? tartibi kerak.",
    ],
    "exception": ("Kelishuv va niyat", "Faqat o'zingiz hal qilgan ish uchun going to, boshqa bilan kelishilgan ish uchun Present Continuous ishlatiladi.", "We are meeting friends at six.", "Biz soat oltida do'stlar bilan uchrashamiz."),
    "focus_uz": "kelajak rejalari",
    "rules": (
        "the speaking model uses going to for a plan and present continuous for an arrangement.",
        "are is required before going to because the subject is We.",
    ),
}
_SPECS["b1-future-u2-l2"] = {
    "detail": "Bashorat iboralarida urg'i ma'no va ohangni aniq etkazishga yordam beradi. Tomorrow so'zida urg'i ikkinchi bo'g'inga tushadi: toMORrow. Probably so'zida esa birinchi bo'g'in urg'uli: PRObably. Gapda odatda asosiy ma'noni ko'taradigan so'zlar, masalan rain, price, traffic, kuchliroq aytiladi. Agar hamma so'z bir xil urg'u bilan o'qilsa, nutq sun'iy va tushunish qiyin bo'lib tuyuladi. Urg'uni mashq qilishda so'zni bo'g'inlarga ajratib, keyin gap ichida ishlatib ko'rish foydali. Bu ko'nikma taqdimot va suhbatlarda ham muhim.",
    "notes": [
        "Tomorrow da urg'i ikkinchi bo'g'inda.",
        "Probably da urg'i birinchi bo'g'inda.",
        "Gapda asosiy ma'no so'zlariga urg'i bering.",
    ],
    "exception": ["Urg'u o'zgarishi", "Ba'zi so'zlar gapdagi vazifasiga qarab urg'uni o'zgartirishi mumkin.", "I think it will RAIN tomorrow.", "Ertaga yomg'ir yog'adi deb o'ylayman."],
    "focus_uz": "bashoratlarda so'z urg'isi",
    "rules": (
        "the stress in tomorrow falls on the second syllable: toMORrow.",
        "probably is stressed on the first syllable in standard British pronunciation.",
    ),
}
_SPECS["c1-fluency-u1-l1"] = {
    "detail": "Ilg'or lug'at darsida bog'lovchilarning aniq ma'nosi va grammatik xatti-harakati muhim. 'Despite' qaramay degan ma'noda keladi va undan keyin ot yoki gerund turadi: 'Despite the rain', lekin 'despite of' deyilmaydi. 'Nevertheless' gap boshida turadigan ravish bo'lib, oldingi fikrga qaramay qarshi natijani kiritadi. 'Consequently' natijani, 'however' esa qarama-qarshilikni bildiradi; ularni almashtirish butun jumlaning mantiqini buzadi. 'Moreover' qo'shimcha dalil, 'besides' esa ko'proq og'zaki qo'shimcha ma'no beradi. Masalan, 'The plan was ambitious; nevertheless, it succeeded' jumlasida muallif kutilmagan natijani ta'kidlaydi. Rasmiy yozuvda bog'lovchi tanlash fikr munosabatini aniq ko'rsatadi va o'quvchiga dalil bilan xulosa o'rtasidagi bog'liqlikni tushunishga yordam beradi.",
    "notes": [
        "Despite va in spite of ot yoki gerund oladi; although esa to'liq gap bilan keladi.",
        "Nevertheless ko'pincha gap boshida va vergul bilan ishlatiladi.",
        "Consequently natija signali, however esa qarashli qarama-qarshilik signalidir.",
    ],
    "exception": ("Despite of xatosi", "Despite dan keyin of qo'shimchasi kerak emas; to'g'ri shakl 'Despite the rain'.", "Despite the rain, the match continued.", "Yomg'irga qaramay, o'yin davom etdi."),
    "focus_uz": "yuqori daraja bog'lovchilari",
    "rules": (
        "despite means in spite of and takes a noun phrase, while therefore, moreover and besides express result or addition, not contrast.",
        "Despite is used before the noun phrase the rain, and nevertheless is a sentence adverb that introduces the contrasting result after the semicolon.",
    ),
}
_SPECS["c1-fluency-u1-l2"] = {
    "detail": "Fikr maqolasini o'qishda asosiy xulosa va muallifning munosabatini ajratish kerak. Matn odatda kirish qismida tezisni beradi, keyin bir yoki bir necha qarshi fikrni tan oladi va undan keyin o'z dalili bilan javob beradi. 'Admittedly' yoki 'Granted that' bilan boshlangan gap ko'pincha tan olish, 'however' bilan boshlangan gap esa javob qismidir. Savol yoki so'roq iborasi dalil bo'la olmaydi; haqiqiy dalil sifatida raqamlar, tadqiqot natijalari va aniq misollar qaraladi. Masalan, ishning kelajagi haqidagi maqolada muallif qisqa muddatli qiyinchiliklarni tan oladi, ammo 'the evidence suggests that investment in training produces long-term benefits' degan gap bilan asosiy xulosasini bildiradi. Bunday tuzilmani tushunish o'quvchiga muallif pozitsiyasini tasodifiy fikr bilan aralashtirmaslikka yordam beradi.",
    "notes": [
        "Avval tezisni toping, keyin har bir dalilning unga qanday xizmat qilishini aniqlang.",
        "Tan olish qismi muallifning asosiy fikriga qarshi emas, balki uni kuchaytiradi.",
        "Ritorik savol dalil emas, balki o'quvchida ta'sir yaratish vositasidir.",
    ],
    "exception": ("Raqamlar yo'qligi", "Maqolada raqamlar bo'lmasligi mumkin, lekin aniq misol va dalil iboralari ham ishonchli hisoblanadi.", "The evidence suggests a long-term benefit.", "Dalillar uzoq muddatli foyda borligini ko'rsatadi."),
    "focus_uz": "fikr maqolasida dalil va xulosa",
    "rules": (
        "the passage concludes that investment in training produces long-term benefits, so long-term benefit matches the writer's main conclusion.",
        "the passage says Admittedly before the counter-argument and then answers it, so the statement is true.",
    ),
}
_SPECS["c1-fluency-u2-l1"] = {
    "detail": "Ishontirish xati rasmiy uslub va aniq tuzilma talab qiladi. Birinchi gapda xat maqsadi aytiladi: 'I am writing to urge the council to improve...'. Keyin muammo tavsifi, dalil va mumkin bo'lgan yechim keltiriladi. Dalil sifatida shaxsiy kuzatuv yoki fakt ishlatilishi mumkin, lekin u aniq va tekshirib bo'ladigan bo'lishi kerak. Xat oxirida aniq so'rov turadi: masalan, oy oxirigacha javob olishni so'rash. 'I would appreciate...' iborasi so'rovni yumshata oladi. 'Yours faithfully' esa muallif ismi oldindan ma'lum bo'lmagan rasmiy xat uchun mos yakunlovchi ibora. 'Despite of the cost' kabi xatolar xatning uslubiy ishonchini pasaytiradi, chunki 'despite' dan keyin of kerak emas. Shuning uchun mazmun va til shakli bir xil darajada muhim.",
    "notes": [
        "Xat maqsadini birinchi jumlada ochiq ayting.",
        "Dalilsiz talab ishontirmaydi; har bir da'voga misol yoki fakt qo'shing.",
        "Yakundagi so'rov aniq muddat va harakatni o'z ichiga olsa yaxshi.",
    ],
    "exception": ("Despite va of", "Despite va in spite of farqiga e'tibor bering: 'despite the cost', lekin 'in spite of the cost'.", "Despite the cost, we decided to invest.", "Xarajatga qaramay, sarmoya kiritishga qaror qildik."),
    "focus_uz": "rasmiy ishontirish xati va despite",
    "rules": (
        "the model letter opens with the purpose, gives evidence about unsafe equipment, and closes with a specific request and formal sign-off.",
        "despite is followed directly by the noun phrase the cost; adding of after despite is incorrect.",
    ),
}
_SPECS["c1-fluency-u2-l2"] = {
    "detail": "Rasmiy muhokamada fikr bildirish oddiy suhbatdan farq qiladi. Mutlaq da'volar o'rniga 'it could be argued that', 'the data suggests' kabi ehtiyotkor iboralar ishlatiladi. Bular fikrni zaiflashtirmaydi, aksincha uning ilmiy va muvozanatli ekanini ko'rsatadi. Boshqa so'zlovchining fikriga 'Building on your point' yoki 'I take your point, but' bilan munosabat bildirish muloqot madaniyatini namoyish etadi. 'I reckon' yoki 'Yeah, sure' kabi og'zaki iboralar rasmiy muhitda mos kelmaydi. 'I would not go so far as to say...' iborasi qarshi fikrni keskin rad etmasdan yumshata oladi. Shuning uchun rasmiy muhokama tili aniqlik, xushmuomalalik va o'rinli ehtiyotkorlikni birlashtiradi. Bu ko'nikma bahsda o'z pozitsiyasini himoya qilishga ham, boshqa nuqtai nazarga hurmat ko'rsatishga ham yordam beradi.",
    "notes": [
        "Kuchli da'voni 'may', 'might' yoki 'could' bilan yumshating.",
        "Boshqa ishtirokchining fikriga havola qilish tinglashni ko'rsatadi.",
        "Rasmiy so'zlashuvda 'I agree with that point' kabi iboralar 'Yeah' o'rnini bosadi.",
    ],
    "exception": ("Ehtimol va ishonch", "Hedging har doim ham zaiflik emas; u dalil chegarasini to'g'ri ko'rsatadi.", "It could be argued that the policy is too rigid.", "Siyosat juda qattiq deb aytish mumkin."),
    "focus_uz": "rasmiy muhokama va ehtiyotkor iboralar",
    "rules": (
        "the model answer uses a hedging phrase, formal vocabulary and a balanced view with a concession about cost.",
        "It could be argued that is the most formal option; I reckon, I guess and Yeah, sure are informal.",
    ),
}
_SPECS["c1-professional-u1-l1"] = {
    "detail": "Muzokarani tinglashda asosiy maqsad so'zlarning o'zini emas, taklif va shartlarning bog'lanishini tushunishdir. Xaridor ko'pincha narxni pasaytirishni so'raydi, sotuvchi esa bunga evaziga shartnoma muddatini uzaytirish yoki yetkazib berishni qo'shishni taklif qiladi. 'If you lower the price, we will sign the contract' kabi birinchi shartli jumla shart va natijani bog'laydi. 'Provided that' va 'on condition that' ham shart kiritish vositalaridir. Tinglovchi har bir taklifni qaysi tomon qilganini alohida qayd etishi kerak, aks holda imtiyozlar aralashib ketadi. Matn asosida to'ldirish vazifasida 'contract' so'zi oldingi gapdagi 'we will sign' iborasi bilan bog'lanadi. Bunday tinglash kasbiy muloqotda kelishuv shartlarini noto'g'ri tushunishning oldini oladi.",
    "notes": [
        "Har bir 'if' bandini yozib oling, chunki u taklif ma'nosini o'zgartiradi.",
        "Xaridor va sotuvchining takliflarini alohida ustunlarga yozish foydali.",
        "Final concession, ya'ni oxirgi yon berish qaror qabul qilishga ishora qiladi.",
    ],
    "exception": ("Shart va natija", "Shart bajarilmasa, natija ham o'zgaradi; shuning uchun if bandini alohida tekshiring.", "If you lower the price, we will sign the contract.", "Narxni pasaytirsangiz, shartnomani imzolaymiz."),
    "focus_uz": "muzokaradagi shart va takliflar",
    "rules": (
        "the buyer asks for a lower price in the negotiation script, so that option matches the request.",
        "the script says we will sign the contract, so contract is the missing word.",
    ),
}
_SPECS["c1-professional-u1-l2"] = {
    "detail": "Shartlarni muhokama qilishda taklif, sabab va shart bir-biri bilan bog'lanishi kerak. 'We can offer a five percent discount if you extend the contract for two years' jumlasida chegirma taklifi uzaytirish sharti bilan bog'langan. Bunday tuzilma muzokarada kuchliroq tuyuladi, chunki har bir imtiyozning evazi ko'rsatilgan. Kelishuv yakunida 'Let us summarise the agreed delivery dates' degan jumla tushunmovchiliklarning oldini oladi. Tarjima vazifasida 'Agar narxni pasaytirsangiz' iborasi 'If you lower the price' shaklida beriladi; 'lower' bu yerda fe'l bo'lib, narxni kamaytirishni anglatadi. 'Immediately' esa darhol ma'nosini beradi va xat oxiriga qo'yiladi. Kasbiy ingliz tilida shartli gaplar, aniq raqamlar va xulosa iboralari birgalikda ishonchli muzokara nutqini yaratadi.",
    "notes": [
        "Taklifni sabab yoki shart bilan bog'lang, shunda u asosli tuyuladi.",
        "Kelishuv oxirida qabul qilingan shartlarni qisqacha takrorlang.",
        "Tarjimada shart bog'lovchisi if va asosiy gapdagi will mos kelishi kerak.",
    ],
    "exception": ("Taklif va talab", "Taklif imtiyozni bildiradi, talab esa majburiyatni; ikkalarini aralashtirmang.", "We can offer a five percent discount if you extend the contract.", "Shartnomani uzaytirsangiz, besh foiz chegirma beramiz."),
    "focus_uz": "shartli takliflar va kelishuv xulosasi",
    "rules": (
        "the model offer includes a clear discount, a conditional clause and a summary of the agreed terms.",
        "If you lower the price is the correct conditional structure for the Uzbek agar ... pasaytirsangiz clause, followed by we will sign immediately.",
    ),
}
_SPECS["c1-professional-u2-l1"] = {
    "detail": "Taqdimotlarda ohang xabarning ishonchliligiga ta'sir qiladi. Pasayuvchi ohang odatda gap tugaganligini va muallif aytgan fikriga ishonchini bildiradi: 'The results are clear.' Ko'tarilgan ohang esa tinglovchidan javob kutishni yoki fikrni hali tugatmaganligini ko'rsatishi mumkin: 'Any questions?' Savol oxiridagi rising tone ko'pincha javobga taklif bo'ladi. Pauza asosiy nuqtadan keyin qilinadi va tinglovchiga ma'lumotni qabul qilish uchun vaqt beradi. Agar ma'ruzachi har bir so'zni bir xil ohangda o'qisa, nutq tekis va jonsiz tuyuladi. Muhim faktlar, raqamlar va xulosa gaplari ohang jihatidan ajratilib turishi kerak. Shu sababli talaffuz mashqi faqat tovushlar bilan emas, balki gap oxiridagi ohang va pauza bilan ham bog'liq.",
    "notes": [
        "Falling tone xulosani mustahkamlaydi, rising tone esa savol yoki javob taklifini bildiradi.",
        "Asosiy nuqtadan keyin qisqa pauza tinglovchiga yordam beradi.",
        "Raqam va nomlarni aniq va sekin talaffuz qiling.",
    ],
    "exception": ("Savol va tasdiq", "Rising tone har doim savol emas; u noaniqlikni ham bildirishi mumkin, kontekst muhim.", "The results are clear.", "Natijalar aniq."),
    "focus_uz": "taqdimotdagi ohang va pauza",
    "rules": (
        "a rising tone at the end of a question usually invites the listener to respond rather than showing certainty.",
        "a falling tone at the end of a statement signals certainty and completeness.",
    ),
}
_SPECS["c1-professional-u2-l2"] = {
    "detail": "Kasbiy taqdimot tinglovchini yo'naltiradigan aniq tuzilmaga ega bo'lishi kerak. Ma'ruzachi avval rejani e'lon qiladi: 'Today I will outline two results.' Keyin 'First' va 'Second' bilan asosiy nuqtalarni beradi, oxirida 'To summarise' bilan xulosasini takrorlaydi. 'Turning to the second point' kabi o'tish iboralari bo'limlar orasidagi ko'prik vazifasini bajaradi. Yong'in xatosi sifatida ma'ruzachi avval tafsilotlarga o'tib ketishi yoki xulosasiz to'xtab qolishi mumkin. Yozuvdagi tasdiq savolida 'The speaker outlines three main points' degan gap matndagi 'two results' bilan mos kelmaydi, shuning uchun u noto'g'ri. Yaxshi taqdimot qisqa, ammo to'liq bo'ladi: reja, ikki asosiy nuqta va xulosa uning eng muhim qismlaridir. Bu tuzilma tinglovchiga eshitganlarini tartib bilan eslab qolishga yordam beradi.",
    "notes": [
        "Taqdimot boshida tinglovchiga necha nuqta aytilishini aytib bering.",
        "Bo'limlar orasida aniq o'tish iboralaridan foydalaning.",
        "Xulosa qisqa bo'lishi kerak, lekin asosiy xabarni takrorlashi shart.",
    ],
    "exception": ("Ikkita uchta emas", "Matnda ikki natija aytilgan bo'lsa, uch nuqta haqidagi tasdiq noto'g'ri hisoblanadi.", "Today I will outline two results.", "Bugun ikki natijani bayon qilaman."),
    "focus_uz": "taqdimot tuzilmasi va xulosa",
    "rules": (
        "the model presentation announces the structure, presents two points and ends with a clear summary.",
        "the script outlines two results, not three, so the statement is false.",
    ),
}
_SPECS["c1-mastery-u1-l1"] = {
    "detail": "Murakkab gap tuzilishida asosiy va bog'liq gaplarning munosabati aniq bo'lishi kerak. 'Although the task was difficult, we completed it on time' jumlasida although qarshi shartni kiritadi, asosiy gap esa natijani beradi. 'Although' va 'but' birga ishlatilmaydi, chunki ikkalasi ham qarama-qarshilikni bildiradi. Gap tartibini o'zgartirganda ham mantiq saqlanadi: 'We completed it on time although the task was difficult.' 'Not only did he come late, but he also forgot the file' konstruktsiyasida not only boshida kelganda auxiliary oldin, ega keyin turadi. Parallel tuzilmalarda elementlar bir xil grammatik shaklda bo'lishi kerak: 'reading and writing', lekin 'reading and to write' emas. Bunday qoidalar yozuvni aniq va ritmik qiladi, shuningdek o'quvchiga gapning asosiy ma'lumotini tez topishga yordam beradi.",
    "notes": [
        "Although bilan boshlangan gapda but ishlatilmaydi.",
        "Not only boshida kelsa, auxiliary va ega o'rin almashtiriladi.",
        "Parallel ro'yxatdagi barcha elementlar bir xil shaklda bo'lishi kerak.",
    ],
    "exception": ("Ikkala bog'lovchi", "Qarama-qarshilik uchun although yoki but dan faqat bittasini tanlang.", "Although it was raining, we went out.", "Yomg'ir yog'sa ham, biz chiqdik."),
    "focus_uz": "gap tuzilishi va parallelizm",
    "rules": (
        "the correct order starts with Although the task was difficult and then gives the main clause we completed it on time.",
        "although already expresses contrast, so but must be removed from the corrected sentence.",
    ),
}
_SPECS["c1-mastery-u1-l2"] = {
    "detail": "Uslub ustida ishlash takrorlanishni olib tashlash, parallel tuzilmani tiklash va aniq fe'l tanlashni o'z ichiga oladi. 'Each and every' yoki 'concise and effective' kabi juftliklarda ikki so'z bir xil ma'noni takrorlashi mumkin, lekin ba'zida ular turli jihatlarni ko'rsatadi. 'Not only did the plan save money, but it also reduced delays' jumlasida inversion to'g'ri qo'llanilgan: auxiliary did egadan oldin turadi. 'The data indicates a clear trend' kabi gaplarda 'says very much' o'rniga aniq fe'l ishlatish yozuvni kuchaytiradi. Vazifadagi model parcha takrorlarni olib tashlagan va ikki harakatni parallel shaklda bergan. Tahrir maqsadi matnni qisqartirish emas, balki uning ma'nosini saqlab, o'qishni osonlashtirishdir. Shuning uchun har bir o'zgartirishdan keyin asl ma'no buzilmaganligini tekshirish kerak.",
    "notes": [
        "Takror ma'noli so'zlarni olib tashlang, lekin muhim farqni saqlang.",
        "Not only bilan boshlangan gapda inversion shart.",
        "Vague fe'llar o'rniga indicates, suggests, reduces kabi aniq fe'llar tanlang.",
    ],
    "exception": ("Takror va juftlik", "Har bir juftlik takror emas; ba'zida ikki sifat turli xususiyatni bildiradi.", "The plan was concise and effective.", "Reja qisqa va samarali edi."),
    "focus_uz": "uslub tahriri va inversion",
    "rules": (
        "the revised model keeps the original meaning while removing repeated wording and using parallel structures.",
        "Not only did he come late is the correct inverted form, and but he also forgot completes the pair.",
    ),
}
_SPECS["c1-mastery-u2-l1"] = {
    "detail": "Iboralar va fe'l qo'shimchalari ko'pincha so'zma-so'z ma'no bermaydi. 'Put off' kechiktirmoq degan ma'noni beradi va undan keyin ot yoki gerund keladi: 'put off calling her'. 'Come up with' fikr topish, 'figure out' esa tushunib yetish ma'nosida ishlatiladi. 'On the same page' iborasi kelishuv holatini bildiradi; 'in the same page' deyish xato. 'Put off' bilan 'postpone' o'rtasida uslub farqi bor: birinchisi og'zakiroq, ikkinchisi rasmiyroq. Matching vazifasida iboraning birinchi ma'nosi tanlanadi: put off -> postpone, come up with -> think of. Bunday iboralarni kontekst bilan o'rganish ularning ma'nosini mustahkam o'rnatadi. Har bir ibora uchun bitta misol yozib, uning obyekt shaklini tekshirish foydali mashq hisoblanadi.",
    "notes": [
        "Put off dan keyin gerund keladi: put off calling, not put off to call.",
        "On the same page iborasida on predlogi ishlatiladi.",
        "Figure out murakkab narsani tushunish, come up with esa yangi g'oya yaratishni bildiradi.",
    ],
    "exception": ("Olmosh bilan", "Agar obyekt olmosh bo'lsa, u put va off orasiga qo'yiladi: put it off.", "She came up with a clever solution.", "U aqlli yechim topdi."),
    "focus_uz": "iboralar va fe'l qo'shimchalari",
    "rules": (
        "to put off means to postpone, matching the Uzbek kechiktirmoq meaning.",
        "each phrasal verb pairs with its core meaning: put off with postpone, come up with with think of, figure out with understand, and on the same page with in agreement.",
    ),
}
_SPECS["c1-mastery-u2-l2"] = {
    "detail": "Tarjimada so'zma-so'z moslik emas, balki ma'no, ohang va urg'i saqlanishi muhim. 'U o'z fikrini aniq va ishonchli tarzda ifoda etdi' jumlasini 'He expressed his idea clearly and confidently' deb tarjima qilish tabiiy, chunki 'express' va ravishlar ingliz tilida mos keladi. Matnni tushunishda asosiy g'oyani topish ham shunday yondashuvni talab qiladi: muzey haqidagi parchada asosiy g'oya yangi mahalliy tarix ko'rgazmasi ekani aytiladi. Chipta narxi yoki yopilgan bino haqida ma'lumot yo'q, shuning uchun ular noto'g'ri variantlardir. Rasmiylik darajasi ham xabarning bir qismi: 'He expressed his view' va 'He reckoned' bir xil ma'noda emas. Tarjimidan keyin collocation, ya'ni so'zlar birikuvini tekshirish kerak: 'express an idea' to'g'ri, 'say an idea' esa tabiiy emas.",
    "notes": [
        "Avval ma'noni, keyin uslub va ohangni saqlang.",
        "So'zma-so'z tarjima notabiiy birikmalar yaratishi mumkin.",
        "Matn variantlarini tanlashda faqat matnda mavjud dalilga tayaning.",
    ],
    "exception": ("View va idea", "View fikr yoki nuqtai nazar, idea esa g'oya ma'nosiga ega; kontekst mos so'zni belgilaydi.", "He expressed his idea clearly and confidently.", "U o'z fikrini aniq va ishonchli ifoda etdi."),
    "focus_uz": "tarjima nozikliklari va matn dalili",
    "rules": (
        "the passage announces a new exhibition of local history, so that option is the main idea and the other options are not mentioned.",
        "He expressed his idea clearly and confidently preserves the meaning, register and natural collocation of the Uzbek sentence.",
    ),
}

_SPECS["a2-travel-u1-l1"] = {
    "detail": "Transport va yo'l ko'rsatish darsida amaliy iboralar muhim. 'Take the train' yoki 'take the number 5 bus' transport tanlashni bildiradi. Yo'l so'raganda 'Go straight', 'Turn left', 'Turn right' kabi buyruqlar ishlatiladi. Manzilning yaqinligini 'It is two stops from here' yoki 'It is near the station' bilan ifodalash mumkin. Tinglash matnida poyezd uchinchi platformada ekani aytiladi, shuning uchun 'three' javobi matnga asoslanadi. 'Platform' so'zi oldida ko'pincha raqam turadi va u bekat ichidagi aniq joyni bildiradi. 'Train' esa chipta va jo'nash vaqti bilan bog'liq asosiy transport so'zidir. Yo'l ko'rsatishda harakat va joy predloglarini aralashtirmaslik kerak: 'turn left at the bank', lekin 'go to the station'. Bu iboralar sayohat paytida tushunarli muloqot qilish uchun asos bo'ladi.",
    "notes": [
        "Take the bus/train degan qoliplar transport vositasini tanlashda ishlatiladi.",
        "Turn left/right dan keyin joy yoki burchak ko'rsatiladi.",
        "Platform raqami va jo'nash vaqti e'lonlarda birga uchraydi.",
    ],
    "exception": ("Home oldida to yo'q", "I take the train home deyiladi, I take the train to home emas.", "Go straight and turn left at the bank.", "To'g'ri boring va bank oldida chapga buriling."),
    "focus_uz": "transport va yo'l ko'rsatish iboralari",
    "rules": (
        "the train is the transport mentioned in the travel conversation, so train is the correct answer.",
        "the announcement says platform three, so three is the number to write.",
    ),
}
_SPECS["a2-travel-u1-l2"] = {
    "detail": "Modal fe'llar qobiliyat, majburiyat, maslahat va ruxsatni ifodalaydi. 'Must' kuchli majburiyatni bildiradi: 'Passengers must show their tickets.' 'Must not' esa taqiq ma'nosida keladi va 'qilmaslik kerak' degan ma'noni beradi. 'Should' maslahat, 'can' qobiliyat yoki ruxsat, 'may' esa rasmiyroq ruxsat uchun ishlatiladi. Modal fe'llardan keyin fe'l asosiy shaklda turadi va uchinchi shaxsda -s qo'shilmaydi: 'She can speak', lekin 'She can speaks' emas. 'Must to go' ham xato, chunki must dan keyin to kerak emas. Yo'l va sayohat vaziyatlarida 'You must not miss the last train' kabi gaplar qoidalar va ogohlantirishlarni ifodalaydi. Shu qoidalar modal fe'llarni to'g'ri tanlashga va ularning kuch darajasini farqlashga yordam beradi.",
    "notes": [
        "Must kuchli majburiyat, should esa yumshoq maslahat bildiradi.",
        "Must not taqiq, do not have to esa zarurat yo'qligini anglatadi.",
        "Modal fe'ldan keyin doimo fe'lning asosiy shakli keladi.",
    ],
    "exception": ("Taqiq va zarurat", "Must not qilish taqiqlanganligini, need not esa qilish shart emasligini bildiradi.", "You must not miss the last train.", "Oxirgi poyezdni qoldirmasligingiz kerak."),
    "focus_uz": "modal fe'llar",
    "rules": (
        "passengers are required to show tickets, so must is the modal that expresses this strong obligation.",
        "missing the last train is prohibited or strongly warned against, so must not is the correct phrase.",
    ),
}
_SPECS["a2-travel-u2-l1"] = {
    "detail": "Mehmonxona bronlash xatida aniq ma'lumotlar muhim: sanalar, xona turi, mehmonlar soni va qo'shimcha so'rovlar. 'I would like to book a room for two nights, from 12 May to 14 May' degan gap maqsadni va muddatni bir jumlada beradi. 'Double room' ikki kishi uchun, 'single room' esa bir kishi uchun mo'ljallangan. 'Could you please tell me...' iborasi xushmuomala savol shaklidir; 'I want booking' esa xato, chunki would like dan keyin to + fe'l keladi. Xat oxirida tasdiqlashni so'rash va 'Yours faithfully' bilan yakunlash rasmiy uslubni saqlaydi. O'qish vazifasida faqat birinchi satrni emas, butun xatni skan qilish kerak, chunki narx va stansiya haqidagi savollar keyingi jumlalarda joylashgan bo'lishi mumkin.",
    "notes": [
        "Sanalar va xona turi xatning asosiy ma'lumotlaridir.",
        "Would like to book to'g'ri shakl; want booking noto'g'ri.",
        "Could you please savolni xushmuomala qiladi.",
    ],
    "exception": ("Double va single", "Double room ikki kishilik, single room bir kishilik xonani bildiradi.", "I would like to book a double room.", "Ikki kishilik xona bron qilmoqchiman."),
    "focus_uz": "bronlash xati va xushmuomala so'rovlar",
    "rules": (
        "the email says the guest needs a room for two nights, so two is the correct number.",
        "the model answer states the purpose, dates and room type with a polite would-like structure.",
    ),
}
_SPECS["a2-travel-u2-l2"] = {
    "detail": "Mehmonxonaga ro'yxatdan o'tish suhbatida mehmon avval bronlash haqida xabar beradi: 'I have a reservation under the name Karimov.' Keyin pasportini beradi va xona narxi hamda qulayliklar haqida so'raydi. 'I am have a reservation' xato, chunki am va have birga ishlatilmaydi. 'Could I have a quiet room, please?' so'rovi buyruq o'rniga xushmuomala shakldir. 'Breakfast is included in the room price' degan gap xizmat narxga kiritilganligini bildiradi. 'What time is check-out?' esa chiqish vaqtini so'rash uchun ishlatiladi. Tasdiq savolida nonushta narxga kiritilgani va chiqish vaqti soat o'n ekani aytilgan, shuning uchun javob to'g'ri. Bunday suhbatda qisqa, aniq va xushmuomala jumlalar eng samarali hisoblanadi.",
    "notes": [
        "Reservation under the name degan ibora bronlash uchun ishlatiladi.",
        "Could I have ..., please? xushmuomala so'rov shaklidir.",
        "Check-out chiqish vaqti, check-in esa kelib ro'yxatdan o'tish vaqtidir.",
    ],
    "exception": ("Included", "Included narxga kiritilgan degan ma'noda keladi va ko'pincha be yordamida ishlatiladi.", "Breakfast is included in the price.", "Nashto narxga kiritilgan."),
    "focus_uz": "mehmonxona suhbati va xushmuomalalik",
    "rules": (
        "the model conversation correctly starts with the reservation, shows the passport and asks polite questions about breakfast and check-out.",
        "the script says breakfast is included and check-out is at twelve, so the statement is true.",
    ),
}
_SPECS["a2-food-u1-l1"] = {
    "detail": "Oziq-ovqat va narxlar darsida sanaladigan va sanalmaydigan otlarni farqlash muhim. 'How much is this cheese?' bitta mahsulot narxini so'rash, 'How much are these apples?' esa ko'plik uchun to'g'ri shakldir. Non, sut va guruch kabi otlar sanalmaydi, shuning uchun ularni to'g'ridan-to'g'ri 'three bread' deb ishlatish xato. Buning o'rniga 'three loaves of bread', 'a litre of milk', 'a packet of rice' kabi o'lchov iboralari kerak. 'Price' so'zi narxni bildiradi va ko'pincha 'the price of' bilan keladi. Matching vazifasida a litre of sut, a loaf of non, a packet of guruch bilan bog'lanadi. Bu qoidalar bozorda yoki do'konda narx va miqdor haqida to'g'ri gapirishga yordam beradi.",
    "notes": [
        "How much is + birlik, How much are + ko'plik shakli.",
        "Bread, milk va rice uchun o'lchov iborasi ishlatiladi.",
        "Price narx, cheap arzon, expensive qimmat degan ma'nolarni beradi.",
    ],
    "exception": ("Ko'plik shakli", "Ko'plik ma'nosida ham sanalmaydigan ot o'zgarmaydi, o'lchov so'zi ko'plik bo'ladi: two loaves.", "A litre of milk costs two dollars.", "Bir litr sut ikki dollar turadi."),
    "focus_uz": "oziq-ovqat va miqdor iboralari",
    "rules": (
        "price is the word that means the amount of money something costs, matching the Uzbek narx.",
        "each quantity phrase matches its natural noun: a litre of milk, a loaf of bread, a packet of rice and a kilo of apples.",
    ),
}
_SPECS["a2-food-u1-l2"] = {
    "detail": "Solishtirish va eng yuqori daraja shakllari sifatlovchining uzunligiga bog'liq. Qisqa sifatlovchilarga -er va -est qo'shiladi: 'saltier', 'the cheapest'. Uzun sifatlovchilar oldida more va the most turadi: 'more expensive', 'the most interesting'. 'More taller' yoki 'the most cheap' xato, chunki qisqa sifatlovchi ikki shaklni birlashtirmaydi. Tenglikni bildirish uchun 'as + sifatlovchi + as' ishlatiladi: 'She is as tall as her sister.' Bu yerda sifatlovchi asosiy shaklda turadi. Vazifada sho'rva ikkinchisidan sho'rrroq bo'lgani uchun 'saltier', eng yaxshi non uchun esa 'the best' tanlanadi. Solishtirish shakllarini to'g'ri ishlatish narx, sifat va miqdorni aniq ifodalash imkonini beradi.",
    "notes": [
        "Qisqa sifatlovchilarga -er/-est, uzunlariga more/the most ishlatiladi.",
        "As ... as orasida sifatlovchi asosiy shaklda bo'ladi.",
        "Than faqat solishtirish shaklidan keyin keladi.",
    ],
    "exception": ("Yaxshi va yomon", "Good va bad nomuntazam sifatlovchilar: good-better-best, bad-worse-worst.", "My brother is taller than me.", "Akam mendan balandroq."),
    "focus_uz": "solishtirish va eng yuqori daraja",
    "rules": (
        "saltier is the comparative of the short adjective salty, and the best is the superlative of good.",
        "as tall as is the correct equal-comparison structure, with the adjective in its base form.",
    ),
}
_SPECS["a2-food-u2-l1"] = {
    "detail": "Retsept haqidagi suhbatni tushunishda miqdor va tartib bir xil muhim. Oshpaz avval piyoz va oz yog' qo'shadi, keyin un, suv va tuz bilan davom etadi. 'First', 'Then', 'After that', 'Finally' kabi so'zlar bosqichlarni tartibga soladi. 'Add', 'mix', 'pour', 'cook' kabi buyruq fe'llari harakatni bildiradi. Miqdor birligi ham ma'noga ta'sir qiladi: 'two cups of flour' bilan 'a spoon of flour' bir xil emas. Tinglash vazifasida un ikki stakan ekani va birinchi bosqichda piyoz bilan yog' qo'shilgani so'raladi. Agar faqat masalliqlarni yozib, tartib so'zlarini e'tiborsiz qoldirsak, javob noto'g'ri bo'lishi mumkin. Shuning uchun retseptni tinglayotganda har bir bosqichni raqamlab chiqish foydali usul hisoblanadi.",
    "notes": [
        "Sequence words harakat tartibini ko'rsatadi.",
        "Miqdor so'zlari cup, spoon, glass, litre kabi birliklardan iborat.",
        "Buyruq fe'llari retseptda sub'ektsiz ishlatiladi: Add the onions.",
    ],
    "exception": ("Spoon va cup", "Bu ikki o'lchov birligi farq qiladi; tinglashda ularni diqqat bilan ajrating.", "First, add the onions and a little oil.", "Avval piyoz va ozgina yog' qo'shing."),
    "focus_uz": "retsept bosqichlari va miqdorlar",
    "rules": (
        "the cook says two cups of flour, so cups is the quantity needed.",
        "the first step mentions onions and a little oil, so onions and oil is the correct answer.",
    ),
}
_SPECS["a2-food-u2-l2"] = {
    "detail": "Xarid ro'yxatini yozganda mahsulotlar guruhlarga ajratiladi va har birining miqdori yoniga yoziladi. 'I need one litre of milk, two loaves of bread, a kilo of apples and a packet of rice' degan jumlada barcha miqdor iboralari to'g'ri qo'llanilgan. Sut uchun litre, non uchun loaf, olma uchun kilo, guruch uchun packet mos keladi. Ro'yxat oxirida 'The total price is twelve dollars' kabi jumla bilan umumiy narx ko'rsatiladi. 'I need two milk' yoki 'I need many rice' deyish xato, chunki bu otlar sanalmaydi. Yozma vazifada model javob miqdorlarning barchasini o'z ichiga olgan va oxirida xaridni xulosalagan. Aniq ro'yxat do'konda vaqtni tejaydi hamda kerakli narsalarning unutilishining oldini oladi.",
    "notes": [
        "Miqdor iborasi ot oldida keladi: a kilo of apples.",
        "Sanalmaydigan otlar oldida many ishlatilmaydi.",
        "Umumiy narxni 'The total price is...' bilan yozing.",
    ],
    "exception": ("Ko'plik miqdor", "Bir necha birlik bo'lsa, o'lchov so'zi ko'pliklashadi: two loaves, two bottles.", "The total price is twelve dollars.", "Umumiy narx o'n ikki dollar."),
    "focus_uz": "xarid ro'yxati va miqdor iboralari",
    "rules": (
        "the model shopping list gives a quantity for every item and finishes with the total price.",
        "the answer uses one litre of milk and two loaves of bread, the correct measure words for milk and bread.",
    ),
}
_SPECS["a2-past-u1-l1"] = {
    "detail": "Past Simple o'tganda aniq vaqt ichida tugagan harakatlar uchun ishlatiladi. Muntazam fe'llarga -ed qo'shiladi: watched, visited. Nomuntazam fe'llarning ikkinchi shakli o'ziga xos bo'ladi: go-went, see-saw, call-called muntazam hisoblanadi. Inkor shakli 'did not + fe'l asosiy shakli' bilan yasaladi: 'He did not call me.' Savolda 'Did + ega + asosiy fe'l' tartibi keladi va fe'lga -ed qo'shilmaydi: 'Did you watch TV last night?' 'He didn't went' yoki 'Did you watched?' kabi xatolar keng tarqalgan. Vazifada chiptalar va 'did not call' shakllari to'g'ri qo'yilgan, savol esa did bilan boshlangan. Aniq o'tgan vaqt iboralari: yesterday, last night, in 2020 kabi so'zlar Past Simple bilan ishlatiladi.",
    "notes": [
        "Regular fe'llar -ed oladi, irregular fe'llar ikkinchi shaklda keladi.",
        "Did not dan keyin fe'l asosiy shaklda bo'ladi.",
        "Did savolida ham fe'l asosiy shaklni saqlaydi.",
    ],
    "exception": ("Went va go", "Went - go fe'lining o'tgan shakli; did not go deyiladi, did not went emas.", "I went to the park on Saturday.", "Shanba kuni bog'ga bordim."),
    "focus_uz": "Past Simple va aniq o'tgan vaqt",
    "rules": (
        "went is the past form of go, and did not call is the correct negative with the base verb after did not.",
        "the question needs Did + subject + base verb, so Did you watch TV last night is correct.",
    ),
}
_SPECS["a2-past-u1-l2"] = {
    "detail": "Past Continuous o'tgan bir paytda davom etayotgan harakatni bildiradi va was/were hamda -ing shaklidan tashkil topadi. 'She was walking home when it rained' jumlasida uzoq davom etgan yurish fon harakati, qisqa yomg'ir esa uni kesib o'tgan voqeadir. 'While' bilan kelgan band odatda davomli harakatni oladi: 'While I was watching TV, he arrived.' 'They was sleeping' xato, chunki they bilan were ishlatiladi. 'I was cook' ham xato, chunki was dan keyin -ing shakli kerak. Vazifada to'g'ri tartib She-was-walking-home-when-it-rained shaklida bo'lishi kerak. Ikkinchi vazifada fon harakati bo'lgani uchun 'was' tanlanadi. Past Continuous ko'pincha hikoyaga fon yaratish va bir harakatning ikkinchisi tomonidan uzilishini ko'rsatish uchun ishlatiladi.",
    "notes": [
        "Was/were dan keyin fe'l -ing shaklida keladi.",
        "They bilan were, I va he/she/it bilan was ishlatiladi.",
        "Past Simple qisqa uzilgan harakatni, Past Continuous esa davom etayotgan harakatni bildiradi.",
    ],
    "exception": ("While va when", "While bilan kelgan band odatda davomli harakatni, when bilan kelgan band esa qisqa uzilgan harakatni bildiradi.", "While I was watching TV, he arrived.", "Men televizor tomosha qilayotganda u keldi."),
    "focus_uz": "Past Continuous va uzilgan harakat",
    "rules": (
        "the correct order is She was walking home when it rained, with the continuous action first and the interrupting action after when.",
        "the background action was in progress, so was is the auxiliary needed before the -ing form.",
    ),
}
_SPECS["a2-past-u2-l1"] = {
    "detail": "Sayohat hikoyasini o'qishda voqealar tartibini vaqt iboralari orqali aniqlash kerak. 'Early in the morning', 'after lunch', 'in the evening', 'the next day' kabi iboralar harakatlarning ketma-ketligini ko'rsatadi. Matnda oila poyezdda sohilga borgani va bolalar chig'anoq yig'gani aytiladi. Savolga javob 'by train' bo'ladi, chunki 'travelled to the coast by train' degan gap mavjud. Ikkinchi tasdiq ham to'g'ri, chunki matnda bolalar sohilda chig'anoq yig'gani aniq yozilgan. Matnni so'zma-so'z tarjima qilish o'rniga asosiy harakat va vaqtni ajratib olish samaraliroq. Bu ko'nikma keyingi, uzunroq matnlarda ham kerakli ma'lumotni tez topishga yordam beradi.",
    "notes": [
        "Vaqt iboralari voqealar ketma-ketligini belgilaydi.",
        "Javob matndagi aniq gapga asoslanishi kerak.",
        "Har so'zni tarjima qilish o'rniga asosiy harakatni izlang.",
    ],
    "exception": ("Dalilsiz taxmin", "Matnda yo'q ma'lumotni taxmin qilish noto'g'ri; faqat yozilgan dalilga tayaning.", "We travelled to the coast by train.", "Biz sohilga poyezdda bordik."),
    "focus_uz": "o'qishda voqealar ketma-ketligi",
    "rules": (
        "the passage says the family travelled to the coast by train, so by train is the supported answer.",
        "the passage states that the children collected shells on the beach, so the statement is true.",
    ),
}
_SPECS["a2-past-u2-l2"] = {
    "detail": "O'tgan kun haqida hikoya qilishda Past Simple va vaqt iboralari birgalikda ishlatiladi. 'Yesterday I visited my grandparents' jumlasida aniq o'tgan vaqt va tugallangan harakat mavjud. Hikoyani boyitish uchun ketma-ket harakatlarni 'First', 'Then', 'In the evening' bilan bog'lash mumkin. Bitta inkor gap qo'shish nutqni tabiiyroq qiladi: 'I did not watch TV.' Vazifada 'visited' so'zi to'g'ri o'tgan zamon shakli sifatida tanlangan. Model javob esa ertalab turish, bozorga borish va bobosi bilan uchrashish kabi harakatlarni tartib bilan bayon etadi. 'Yesterday I go' yoki 'I didn't went' kabi xatolar asosiy qoidani buzadi: aniq vaqt bilan o'tgan zamon, did not dan keyin esa asosiy fe'l keladi.",
    "notes": [
        "Yesterday kabi so'zlar bilan Past Simple ishlatiladi.",
        "Ketma-ket harakatlarni vaqt iboralari bilan bog'lang.",
        "Inkor gap qo'shish hikoyani tabiiy qiladi.",
    ],
    "exception": ("Did not + base", "Did not dan keyin fe'lning asosiy shakli keladi: did not go, lekin did not went emas.", "I did not watch TV yesterday.", "Kecha televizor tomosha qilmadingman."),
    "focus_uz": "o'tgan kun haqida hikoya",
    "rules": (
        "visited is the regular past form needed for a completed action with yesterday.",
        "the model answer uses past tense verbs and time expressions in a clear sequence.",
    ),
}

_SPECS["b2-opinions-u1-l1"] = {
    "detail": "Fikr bildirish uchun ishlatiladigan iboralar gapdagi vazifasiga ko'ra farqlanadi. 'In my view' va 'As far as I am concerned' muallif pozitsiyasini bildiradi. 'Moreover' va 'Furthermore' oldingi fikrga qo'shimcha dalil qo'shadi. 'However' esa qarama-qarshi fikrni kiritadi va ko'pincha gap boshida vergul bilan turadi. 'Despite of' deyish xato, to'g'ri shakl 'despite the fact' yoki 'although' bilan to'liq gapdir. Matching vazifasida In my view fikr berish, Moreover qo'shimcha kiritish, However esa qarama-qarshilikni ifodalash bilan bog'lanadi. Fikr lug'atini bilish yozuvda va og'zaki nutqda fikrning rolini aniq ko'rsatadi. Shuningdek, 'In my opinion, I think' kabi takrorlanuvchi iboralardan qochish uslubni tozalaydi.",
    "notes": [
        "In my view dan keyin I think qo'shish ma'noni takrorlaydi.",
        "Moreover va Furthermore qo'shimcha dalil uchun ishlatiladi.",
        "However qarama-qarshilik signali, therefore esa natija signalidir.",
    ],
    "exception": ("Despite va although", "Despite ot yoki gerund, although esa to'liq gap oladi.", "However, the plan is costly.", "Biroq, reja qimmat."),
    "focus_uz": "fikr va bog'lovchi iboralar",
    "rules": (
        "However introduces a contrasting idea, which is the function needed in the sentence.",
        "In my view gives an opinion, Moreover adds support, and However signals contrast, matching their functions.",
    ),
}
_SPECS["b2-opinions-u1-l2"] = {
    "detail": "Fikr parchasi aniq bosh gap bilan boshlanishi va muvozanatli dalillar bilan rivojlanishi kerak. 'In my view, online learning is useful when it is combined with classroom teaching' degan jumlada muallif pozitsiyasi shart bilan birga berilgan. Keyingi jumlalarda 'One reason is that' bilan sabab va misol qo'shiladi, 'Therefore' bilan esa xulosa chiqariladi. Faqat fikrlarni ro'yxatlash yetarli emas; har bir fikr dalil bilan qo'llab-quvvatlanishi lozim. Matn oxiridagi o'qish savolida muallif maktab formalari bo'yicha tanlovga ruxsat berishni tavsiya qiladi, chunki bu jamoatchilik tuyg'usini saqlab, shaxsiy afzalliklarga hurmat ko'rsatadi. 'I reckon' kabi og'zaki iboralar yozma fikr parchasiga mos emas. Yaxshi parcha bosh gap, ikki sabab va xulosadan tashkil topadi.",
    "notes": [
        "Bosh gapda muallifning aniq pozitsiyasi bo'lishi kerak.",
        "Har bir sababga misol yoki dalil qo'shing.",
        "Xulosa 'Therefore' yoki 'Overall' bilan boshlanishi mumkin.",
    ],
    "exception": ("Fikr va dalil", "Fikr dalilsiz qolsa, ishontirmaydi; har bir da'voga asos qo'shing.", "One reason is that homework reduces free time.", "Sabablardan biri shuki, uy vazifasi bo'sh vaqtni kamaytiradi."),
    "focus_uz": "fikr parchasi tuzilishi",
    "rules": (
        "the model paragraph states a clear view, supports it with reasons and ends with a concluding sentence.",
        "the writer recommends allowing choice, so allowing choice matches the reading text.",
    ),
}
_SPECS["b2-opinions-u2-l1"] = {
    "detail": "Muhokamada xushmuomala rozilik va asosli norozilik muhim ko'nikma hisoblanadi. 'I agree that teamwork is important' degan gap rozilikni ifodalaydi, 'I see your point, but individual work also matters' esa qarshi fikrni yumshata oladi. 'I am not sure I agree, because...' iborasi keskin 'You are wrong' o'rniga ishlatiladi. Hamkorning fikriga havola qilish tinglayotganlikni ko'rsatadi va muhokamani davom ettiradi. 'What do you think about...?' savoli boshqa ishtirokchilarni jalb etadi. Uzoq monolog muhokama maqsadiga zid, chunki u o'zaro almashinuvni to'xtatadi. Vazifadagi model javob ham rozilik, ham yumshoq qarshi fikrni o'z ichiga oladi. Savolda 'opinion' so'zi fikr ma'nosini beradi va muhokama tilining asosiy tushunchasidir.",
    "notes": [
        "Qarshi fikrdan oldin 'I see your point, but' ishlatish yumshoqlik qo'shadi.",
        "Boshqa ishtirokchiga savol berish muhokamani jonlantiradi.",
        "Keskin rad etish o'rniga sabab bilan norozilik bildiring.",
    ],
    "exception": ("Rozilik iboralari", "I agree that va I agree with him bir xil ma'noda bo'lsa-da, keyingi tuzilma farq qiladi.", "I see your point, but the cost may be too high.", "Fikringizni tushunaman, ammo xarajat yuqori bo'lishi mumkin."),
    "focus_uz": "xushmuomala muhokama iboralari",
    "rules": (
        "the model answer politely agrees, presents a contrasting point with I see your point, but and invites further discussion.",
        "opinion means fikr and fits the question about responding to an idea in a discussion.",
    ),
}
_SPECS["b2-opinions-u2-l2"] = {
    "detail": "Bahs yozuvini tinglashda har bir so'zlovchining pozitsiyasini ajratish kerak. Signal iboralari, masalan 'on the other hand', qarshi tomondagi fikrni boshlaydi. 'It may be true that' yoki 'perhaps' kabi ehtimol iboralari muallif fikrining kuchini yumshata oladi. Birinchi so'zlovchi taklifni qo'llab-quvvatlasa, ikkinchisi uni to'liq rad etmay, xarajat haqida xavotir bildirishi mumkin. Vazifada ikkinchi so'zlovchining asosiy xavotiri cost ekani so'raladi. Ikkinchi tasdiq esa noto'g'ri, chunki matnda muallif ehtiyotkorlik bilan gapiradi va fikrni mutlaq shaklda rad etmaydi. Tinglovchi har bir ovoz uchun qisqa yorliq yozib, ularning argumentlarini alohida kuzatishi kerak. Bu usul murakkab bahslarda ma'ruzachilarning pozitsiyasini aralashtirib yuborishning oldini oladi.",
    "notes": [
        "Qarama-qarshilik signallariga e'tibor bering.",
        "May, might va perhaps fikrning ehtimolligini bildiradi.",
        "Har bir so'zlovchining argumentini alohida qayd eting.",
    ],
    "exception": ("Qisman norozilik", "Ehtiyotkor norozilik to'liq rad etish emas; kontekstni diqqat bilan o'qing.", "On the other hand, the plan may be expensive.", "Boshqa tomondan, reja qimmat bo'lishi mumkin."),
    "focus_uz": "bahs tinglash va pozitsiyalar",
    "rules": (
        "the second speaker's main concern is the cost of the plan, so cost is the correct word.",
        "the speaker hedges the statement, so saying the view is completely rejected is false.",
    ),
}
_SPECS["b2-culture-u1-l1"] = {
    "detail": "Film sharhini o'qishda fakt va bahoni farqlash kerak. 'The story follows a young teacher' degan gap fakt, 'the acting is excellent' esa bahodir. Sharh muallifi aktyorlikni maqtaydi, oxirini esa oldindan ma'lum deb tanqid qiladi. Umumiy tavsiya oxirgi parchada beriladi: film realizmni yoqtiradigan tomoshabinlarga tavsiya etiladi. 'Moving' ta'sirli, 'predictable' oldindan ma'lum, 'sentimental' esa hisobli degan ma'nolarni beradi. Vazifada 'the acting' javobi to'g'ri, chunki matnda 'the acting is excellent throughout' deyilgan. Sharhda narration va opinion birga keladi; faqat hikoyani qayta hikoya qilish muallifning bahosini tushunishga yordam bermaydi. Shuning uchun sifatlovchilar va tavsiya gaplari alohida ajratib o'qilishi kerak.",
    "notes": [
        "Baholovchi sifatlovchilar muallif pozitsiyasini ko'rsatadi.",
        "Yakuniy tavsiya sharhning umumiy bahosini beradi.",
        "Faktni bahodan ajratish o'qishni aniq qiladi.",
    ],
    "exception": ("Predictable", "Predictable degan so'z oldindan ma'lum bo'lgan degan ma'noni beradi va sharhda tanqid sifatida ishlatiladi.", "The ending feels predictable.", "Oxiri oldindan ma'lum bo'lib tuyuladi."),
    "focus_uz": "film sharhida fakt va baho",
    "rules": (
        "the review praises the acting, so the acting is the correct answer.",
        "a review gives an opinion about a film, book or performance, not a recipe, map or ticket.",
    ),
}
_SPECS["b2-culture-u1-l2"] = {
    "detail": "Sharh yozishda qisqa tavsif, kuchli tomon, zaif tomon va tavsiya bo'lishi kerak. 'The story follows a young teacher who moves to a rural village' degan gap syujetni tanishtiradi. Keyin aktyorlik va fotografiya maqtaladi, oxirgi qism esa oldindan ma'lum bo'lgan tugash haqida tanqidni o'z ichiga oladi. 'Overall, it is a thoughtful film' degan xulosa muvozanatni saqlaydi va aniq tavsiya bilan tugaydi. Faqat syujetni qayta aytish sharh emas; muallifning bahosi va sabablari muhim. Tarjima vazifasida 'Film juda ta'sirli va qiziqarli edi' jumlasi 'The film was very moving and interesting' shaklida beriladi, chunki 'moving' ta'sirli degan ma'noga ega. Yaxshi sharh ijobiy va salbiy jihatlarni birga ko'rsatib, o'quvchiga tanlov qilishda yordam beradi.",
    "notes": [
        "Avval qisqa tavsif, keyin baho, oxirida tavsiya yozing.",
        "Ijobiy va salbiy fikrlar muvozanatli bo'lishi kerak.",
        "Moving ta'sirli, thoughtful chuqur ma'noli degan ma'nolarni beradi.",
    ],
    "exception": ("Sharh va hikoya", "Sharhda baho muhim; faqat voqealarni aytib berish yetarli emas.", "I would recommend it to viewers who enjoy realistic drama.", "Realistik dramani yoqtiradigan tomoshabinlarga tavsiya qilaman."),
    "focus_uz": "sharh yozish va baholash",
    "rules": (
        "the model review gives a brief description, mentions strengths and a weakness, and ends with a recommendation.",
        "moving and interesting accurately translate ta'sirli va qiziqarli with the past tense was.",
    ),
}
_SPECS["b2-culture-u2-l1"] = {
    "detail": "Ommaviy axborot lug'atida headline, article, review, audience va broadcast kabi so'zlar uchraydi. Headline maqolaning sarlavhasi, review esa film yoki kitob haqidagi baholi matndir. Audience tomoshabinlar yoki tinglovchilar guruhini bildiradi. 'News' ko'plik ko'rinishiga qaramay birlik fe'l oladi: 'The news is interesting.' 'A news' deyish ham xato, uning o'rniga 'a piece of news' yoki 'an article' ishlatiladi. Matching vazifasida headline sarlavha, audience tomoshabinlar, broadcast eshittirish, journalist esa yangilik muallifi bilan bog'lanadi. Bu so'zlar media matnlarini tushunishda va ular haqida gapirishda asos bo'ladi. Ularni kontekstda o'rganish so'zlarning vazifasini farqlashni osonlashtiradi.",
    "notes": [
        "Headline maqola sarlavhasi, article esa maqolaning o'zi.",
        "News bilan birlik fe'l ishlatiladi.",
        "Review fikr bildiradi, news esa xabar beradi.",
    ],
    "exception": ("A news", "News sanalmaydigan ot bo'lgani uchun a news deyilmaydi; an article yoki a piece of news ishlatiladi.", "I read an interesting article.", "Men qiziqarli maqola o'qidim."),
    "focus_uz": "ommaviy axborot so'zlari",
    "rules": (
        "a headline is the title of a newspaper article, which matches the Uzbek sarlavha.",
        "each media word matches its definition: headline, audience, broadcast and journalist.",
    ),
}
_SPECS["b2-culture-u2-l2"] = {
    "detail": "Nisbiy gaplar ot haqida qo'shimcha ma'lumot beradi va ikki gapni birlashtiradi. Odamlar uchun 'who' yoki 'that', narsalar uchun 'which' yoki 'that', joylar uchun 'where', egalik uchun esa 'whose' ishlatiladi. 'The writer who won the prize is from Uzbekistan' jumlasida who odamga ishora qiladi. 'The man which called you' noto'g'ri, chunki man odam va undan keyin 'who' keladi. Izohlovchi nisbiy gaplarda vergul ishlatiladi: 'My friend, who lives in London, is visiting me.' Aniqlovchi nisbiy gaplarda esa vergul kerak emas. Vazifada to'g'ri javob who, tuzatish esa 'The man who called you is my uncle' shaklida bo'ladi. Nisbiy gaplar yozuvni ixchamlashtiradi va ma'lumotni tabiiy bog'laydi.",
    "notes": [
        "Who odamlar, which narsalar uchun ishlatiladi.",
        "Where joy bilan, whose egalik bilan bog'lanadi.",
        "Vergul izohlovchi nisbiy gapda ishlatiladi.",
    ],
    "exception": ("That va which", "Aniqlovchi nisbiy gaplarda that va which ko'pincha almashinadi, lekin izohlovchi gapda faqat which ishlatiladi.", "The book which I read was useful.", "O'qigan kitobim foydali edi."),
    "focus_uz": "nisbiy gaplar va nisbiy olmoshlar",
    "rules": (
        "who refers to the writer, a person, so who is the correct relative pronoun.",
        "the man is a person, so who replaces the incorrect which in the corrected sentence.",
    ),
}
_SPECS["b2-advanced-grammar-u1-l1"] = {
    "detail": "Past Perfect bir o'tgan harakatning ikkinchi o'tgan harakatdan oldin tugaganligini ko'rsatadi. U 'had + past participle' shaklida yasaladi: 'The film had already started.' Vazifada 'When we arrived, the film had already started' va 'They had not finished the report' shakllari to'g'ri. 'When I arrived, the film already started' deyish xato, chunki oldin sodir bo'lgan harakat uchun Past Perfect kerak. 'Already', 'just', 'never' kabi so'zlar vaqt tartibini aniqlashtiradi. Savol shaklida 'Had + ega + past participle' tartibi keladi: 'Had you finished dinner when he called?' Inkorda 'had not' yoki qisqartma 'hadn't' ishlatiladi. Past Simple keyingi harakatni bildiradi, Past Perfect esa undan oldingisini. Bu farq hikoyada voqealar tartibini aniq ko'rsatadi.",
    "notes": [
        "Had dan keyin past participle shakli keladi.",
        "Oldin tugagan harakat Past Perfect, keyingisi Past Simple bo'ladi.",
        "Already va just ko'pincha Past Perfect bilan ishlatiladi.",
    ],
    "exception": ("Had finish", "Had dan keyin fe'lning o'tgan participle shakli keladi: had finished, not had finish.", "He had finished his work.", "U ishini tugatgan edi."),
    "focus_uz": "Past Perfect va voqealar tartibi",
    "rules": (
        "had started shows the film began before the arrival, and had not finished is the correct negative past perfect form.",
        "already started must become had already started because the earlier past action needs Past Perfect.",
    ),
}
_SPECS["b2-advanced-grammar-u1-l2"] = {
    "detail": "Past Perfect Continuous o'tgan bir nuqtagacha davom etgan harakatning uzunligini ta'kidlaydi. U 'had been + verb-ing' shaklida yasaladi: 'She had been waiting for an hour.' Vazifadagi so'z tartibi ham shu qoidaga asoslanadi. 'He was tired because he had been studying all night' jumlasida charchash natijasi, butun oqshom o'qish esa sabab va davomli harakatdir. 'She had waiting' yoki 'They had been work' xato, chunki had been dan keyin -ing shakli shart. 'For' davr uzunligini, 'since' esa boshlanish nuqtasini bildiradi. Past Perfect esa natija yoki tugallikni ta'kidlaydi. Shuning uchun ikki zamon o'rtasidagi tanlov harakatning davom etganligiga bog'liq. Bu zamon ko'pincha sabab-natija munosabatini tushuntirish uchun ishlatiladi.",
    "notes": [
        "Had been dan keyin doimo -ing shakli keladi.",
        "For davr, since esa boshlanish vaqtini bildiradi.",
        "Ko'rinadigan natija bilan davomli harakat bog'lanadi.",
    ],
    "exception": ("For va since", "For davr uzunligini, since esa boshlanish nuqtasini bildiradi; ikkalarining ma'nosi farq qiladi.", "It had been raining for hours.", "Bir necha soat yomg'ir yog'ayotgan edi."),
    "focus_uz": "Past Perfect Continuous va davomiylik",
    "rules": (
        "the correct order is She had been waiting for an hour, with had been before the -ing verb.",
        "had been studying shows the activity continued all night and explains why he was tired.",
    ),
}
_SPECS["b2-advanced-grammar-u2-l1"] = {
    "detail": "Passiv sifat harakat bajaruvchisidan ko'ra harakatning o'ziga e'tibor qaratish uchun ishlatiladi. U 'be + past participle' shaklida yasaladi va zamonga qarab be shakli o'zgaradi: 'English is spoken', 'The bridge was built'. 'The letter was wrote' xato, chunki was dan keyin write ning o'tgan participle shakli written keladi. Agent muhim bo'lsa, 'by + agent' qo'shiladi: 'The window was broken by the wind.' 'by she' emas, 'by her' deyiladi, chunki by dan keyin ob'ekt shakli turadi. Faol gapdagi to'ldiruvchi passiv gapda ega bo'ladi. Vazifada 'is spoken' va 'was built' shakllari zamonga mos ravishda tanlanadi. Passiv sifat rasmiy yozuvda, hisobotlarda va jarayon tavsiflarida keng qo'llaniladi.",
    "notes": [
        "Passivda be + past participle ishlatiladi.",
        "Agent kerak bo'lsa, by bilan qo'shiladi.",
        "By dan keyin ob'ekt shakli: by her, by him, by them.",
    ],
    "exception": ("Wrote va written", "Wrote fe'lning o'tgan shakli, written esa o'tgan participle; passivda written kerak.", "The letter was written by him.", "Xat u tomonidan yozilgan."),
    "focus_uz": "Passiv sifat va past participle",
    "rules": (
        "written is the past participle needed after was, so The letter was written by him is correct.",
        "is spoken uses the present passive for a general fact, and was built uses the past passive for a completed event in 1995.",
    ),
}
_SPECS["b2-advanced-grammar-u2-l2"] = {
    "detail": "Bilvosita nutqda so'zlangan gap to'g'ridan-to'g'ri takrorlanmay, ega va zamon o'zgarishlari bilan beriladi. Asosiy fe'l o'tgan zamon bo'lsa, hozirgi zamon o'tgan zamonlarga siljiydi: 'I am tired' -> 'She said that she was tired.' Joy va vaqt iboralari ham o'zgaradi: today -> that day, here -> there. Bilvosita savolda so'roq tartibi saqlanmaydi: 'Where do you live?' -> 'They asked where we lived.' Buyruqlar esa 'told + obyekt + to + fe'l' shaklida beriladi: 'He told me to close the door.' 'He said that he is tired' yoki 'She asked where do I live' kabi xatolar keng uchraydi. Vazifada was va lived shakllari, so'z tartibida esa He told me to close the door to'g'ri keladi. Bilvosita nutq hisobotlar va hikoyalarda muhim rol o'ynaydi.",
    "notes": [
        "Asosiy fe'l o'tgan bo'lsa, zamon siljiydi.",
        "Bilvosita savolda auxiliary oldin kelmaydi.",
        "Buyruqlar told/asked + obyekt + to infinitive bilan beriladi.",
    ],
    "exception": ("Do you live", "Bilvosita savolda so'roq tartibi o'zgaradi: where do you live emas, where you lived.", "They asked where we lived.", "Ular qayerda yashashimizni so'radilar."),
    "focus_uz": "bilvosita nutq va zamon siljishi",
    "rules": (
        "was and lived follow the past reporting verb and the indirect question word order.",
        "the correct order is He told me to close the door, using told + object + to infinitive.",
    ),
}


# Additive upgrade lessons use the same enrichment schema.
from .academy_upgrade import ENRICHMENT_SPECS as _UPGRADE_SPECS

_SPECS.update(_UPGRADE_SPECS)


LESSON_ENRICHMENTS = {
    lesson["id"]: {
        "detailed_explanation_uz": _SPECS[lesson["id"]]["detail"],
        "usage_notes_uz": list(_SPECS[lesson["id"]]["notes"]),
        "exception_notes": _exception_notes(
            lesson, _SPECS[lesson["id"]]["exception"], _SPECS[lesson["id"]]["focus_uz"]
        ),
        "formula_table": _formula_table(lesson),
        "homework": _homework(lesson["title_uz"], _SPECS[lesson["id"]]["focus_uz"]),
        "answer_explanations": _answer_explanations(
            lesson["id"], _SPECS[lesson["id"]]["rules"]
        ),
    }
    for lesson in LESSONS
}


def enrich_lesson(lesson):
    """Return a deep copy of a lesson with the enrichment fields attached."""
    enrichment = LESSON_ENRICHMENTS.get(lesson["id"])
    if enrichment is None:
        raise ValueError(f"No enrichment for lesson {lesson['id']}")
    result = deepcopy(lesson)
    for key in ENRICHMENT_KEYS:
        result[key] = deepcopy(enrichment[key])
    # Answer notes are rebuilt at request time so they follow the active UI
    # language (the cached catalogue copy is intentionally EN-only).
    spec = _SPECS.get(lesson["id"])
    if spec and "rules" in spec:
        result["answer_explanations"] = _answer_explanations(
            lesson["id"], spec["rules"]
        )
    result["homework"] = _localized_homework(lesson)
    _localized_deep_dive(lesson, result)
    return result


def validate_lesson_enrichments():
    """Raise ``ValueError`` if enrichment coverage or field shape is invalid."""
    if not LESSONS:
        raise ValueError("The curriculum must contain lessons")
    lesson_ids = [lesson["id"] for lesson in LESSONS]
    if len(set(lesson_ids)) != len(lesson_ids):
        raise ValueError("Lesson ids must be unique")
    if set(LESSON_ENRICHMENTS) != set(lesson_ids):
        raise ValueError("LESSON_ENRICHMENTS must cover every lesson id exactly")

    for lesson in LESSONS:
        lesson_id = lesson["id"]
        item = LESSON_ENRICHMENTS[lesson_id]
        if not isinstance(item, dict) or set(item) != ENRICHMENT_KEYS:
            raise ValueError(f"Wrong enrichment key set for {lesson_id}")
        detail = item["detailed_explanation_uz"]
        if not _nonempty(detail) or len(detail) < 350:
            raise ValueError(f"Detailed explanation for {lesson_id} is too short")
        notes = item["usage_notes_uz"]
        if not isinstance(notes, list) or not 3 <= len(notes) <= 5 or not all(_nonempty(note) for note in notes):
            raise ValueError(f"Usage notes for {lesson_id} are invalid")
        exceptions = item["exception_notes"]
        if not isinstance(exceptions, list) or not 2 <= len(exceptions) <= 4:
            raise ValueError(f"Exception notes for {lesson_id} are invalid")
        for note in exceptions:
            if set(note) != {"title_uz", "detail_uz", "example", "example_uz"} or not all(_nonempty(v) for v in note.values()):
                raise ValueError(f"Malformed exception note in {lesson_id}")
        formulas = item["formula_table"]
        if not isinstance(formulas, list) or not 3 <= len(formulas) <= 6:
            raise ValueError(f"Formula table for {lesson_id} is invalid")
        for row in formulas:
            if set(row) != {"form", "pattern", "example", "example_uz"} or not all(_nonempty(v) for v in row.values()):
                raise ValueError(f"Malformed formula row in {lesson_id}")
        homework = item["homework"]
        if len(homework) != 3 or len({row.get("task") for row in homework if isinstance(row, dict)}) != 3:
            raise ValueError(f"Homework for {lesson_id} must contain three unique items")
        for row in homework:
            if set(row) != {"task", "task_uz", "answer_guidance"} or not all(_nonempty(v) for v in row.values()):
                raise ValueError(f"Malformed homework item in {lesson_id}")
        explanations = item["answer_explanations"]
        exercise_ids = [ex["id"] for ex in _EXERCISES_BY_LESSON[lesson_id]]
        if len(exercise_ids) < 2 or set(explanations) != set(exercise_ids):
            raise ValueError(f"Answer explanations for {lesson_id} must cover every exercise")
        for ex in _EXERCISES_BY_LESSON[lesson_id]:
            pair = explanations[ex["id"]]
            answer = _format_answer(_model_or_answer(ex))
            if set(pair) != {"correct", "incorrect"}:
                raise ValueError(f"Malformed answer explanation for {ex['id']}")
            if not all(_nonempty(text) for text in pair.values()):
                raise ValueError(f"Empty answer explanation for {ex['id']}")
            if answer not in pair["correct"] or answer not in pair["incorrect"]:
                raise ValueError(f"Answer explanation for {ex['id']} does not mention the answer")

    enriched = enrich_lesson(_LESSON_BY_ID[lesson_ids[0]])
    if not ENRICHMENT_KEYS.issubset(enriched) or enriched["title"] != _LESSON_BY_ID[lesson_ids[0]]["title"]:
        raise ValueError("enrich_lesson() must preserve the lesson and add all fields")


validate_lesson_enrichments()
