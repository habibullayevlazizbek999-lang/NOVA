"""Original, framework-independent practice content for exams and skills labs.

This module is content-only. It never describes a real audio recording: every
listening item is based on an existing transcript in :mod:`english.content` and
is meant to be played back as browser-generated (synthesized) speech.

All tasks are original practice materials. They are not copied from official
IELTS or CEFR papers and are not an official certificate or score report.
"""

from . import content


# ---------------------------------------------------------------------------
# Shared constants and small builders
# ---------------------------------------------------------------------------

_PLACEMENT_SKILLS = ("grammar", "vocabulary", "reading", "listening")
_LEVEL_CODES = ("A1", "A2", "B1", "B2", "C1")
_IELTS_SECTION_TITLES = (
    "Listening",
    "Reading",
    "Writing Task 1",
    "Writing Task 2",
    "Speaking Part 1",
    "Speaking Part 2",
    "Speaking Part 3",
)

AUDIO_LABEL_UZ = "Sintezlangan nutq (transkriptdan)"

AUDIO_NOTE_UZ = (
    "Audio transkript asosida brauzerda sintez qilingan nutqdir; "
    "haqiqiy ovoz yozuvi yo'q. Ijro tugmasi "
    "'Sintezlangan nutq (transkriptdan)' deb belgilanishi kerak."
)

_OBJECTIVE_TYPES = frozenset((
    "multiple_choice", "fill_blanks", "sentence_ordering", "translation",
    "true_false", "matching", "reading_comprehension", "grammar_correction",
    "vocabulary_test",
))

_FORBIDDEN_AUDIO_CLAIMS = (
    "haqiqiy yozuv mavjud",
    "haqiqiy ovoz yozuvi mavjud",
    "haqiqiy audio yozuvi bor",
    "asli yozuv mavjud",
    "real recording",
    "real audio available",
    "original recording available",
)


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _check_unique(items, label, key="id"):
    ids = [item[key] for item in items]
    _require(len(ids) == len(set(ids)), "Duplicate id in %s" % label)


def _options(pairs):
    return [{"value": value, "label": label} for value, label in pairs]


def _exercise(ex_id, lesson_id, kind, skill, prompt, prompt_uz, explanation_uz,
              points=10, **extra):
    """Build a NEW objective exercise with feedback and an Uzbek explanation."""
    exercise = {
        "id": ex_id,
        "lesson_id": lesson_id,
        "type": kind,
        "skill": skill,
        "prompt": prompt,
        "prompt_uz": prompt_uz,
        "points": points,
        "feedback_correct": "To'g'ri javob. " + explanation_uz,
        "feedback_incorrect": "Hali to'g'ri emas. " + explanation_uz,
        "explanation_uz": explanation_uz,
    }
    exercise.update(extra)
    return exercise


def _mc(ex_id, lesson_id, skill, prompt, prompt_uz, options, answer,
        explanation_uz, points=10, **extra):
    exercise = _exercise(ex_id, lesson_id, "multiple_choice", skill, prompt,
                         prompt_uz, explanation_uz, points, **extra)
    exercise["options"] = _options(options)
    exercise["answer"] = answer
    return exercise


def _fill(ex_id, lesson_id, skill, prompt, prompt_uz, answer, explanation_uz,
          points=10, acceptable=None, **extra):
    exercise = _exercise(ex_id, lesson_id, "fill_blanks", skill, prompt,
                         prompt_uz, explanation_uz, points, **extra)
    exercise["answer"] = answer
    exercise["acceptable"] = acceptable or []
    return exercise


def _tf(ex_id, lesson_id, skill, prompt, prompt_uz, answer, explanation_uz,
        points=10, **extra):
    exercise = _exercise(ex_id, lesson_id, "true_false", skill, prompt,
                         prompt_uz, explanation_uz, points, **extra)
    exercise["answer"] = bool(answer)
    return exercise


def _gc(ex_id, lesson_id, skill, prompt, prompt_uz, answer, explanation_uz,
        points=10, acceptable=None, **extra):
    exercise = _exercise(ex_id, lesson_id, "grammar_correction", skill, prompt,
                         prompt_uz, explanation_uz, points, **extra)
    exercise["answer"] = answer
    exercise["acceptable"] = acceptable or []
    return exercise


def _vt(ex_id, lesson_id, skill, prompt, prompt_uz, options, answer,
        explanation_uz, points=10, **extra):
    exercise = _exercise(ex_id, lesson_id, "vocabulary_test", skill, prompt,
                         prompt_uz, explanation_uz, points, **extra)
    exercise["options"] = _options(options)
    exercise["answer"] = answer
    return exercise


def _rc(ex_id, lesson_id, prompt, prompt_uz, passage_id, options, answer,
        explanation_uz, points=10, **extra):
    exercise = _exercise(ex_id, lesson_id, "reading_comprehension", "reading",
                         prompt, prompt_uz, explanation_uz, points, **extra)
    exercise["passage_id"] = passage_id
    exercise["options"] = _options(options)
    exercise["answer"] = answer
    return exercise


def _order(ex_id, lesson_id, skill, prompt, prompt_uz, tokens, answer,
           explanation_uz, points=10, **extra):
    exercise = _exercise(ex_id, lesson_id, "sentence_ordering", skill, prompt,
                         prompt_uz, explanation_uz, points, **extra)
    exercise["tokens"] = [{"value": token, "label": token} for token in tokens]
    exercise["answer"] = list(answer)
    return exercise


def _match(ex_id, lesson_id, skill, prompt, prompt_uz, pairs, explanation_uz,
           points=15, **extra):
    exercise = _exercise(ex_id, lesson_id, "matching", skill, prompt,
                         prompt_uz, explanation_uz, points, **extra)
    exercise["pairs"] = [{"left": left, "right": right} for left, right in pairs]
    exercise["answer"] = {left: right for left, right in pairs}
    return exercise


def _translate(ex_id, lesson_id, skill, prompt, prompt_uz, answer,
               explanation_uz, points=15, acceptable=None, **extra):
    exercise = _exercise(ex_id, lesson_id, "translation", skill, prompt,
                         prompt_uz, explanation_uz, points, **extra)
    exercise["answer"] = answer
    exercise["acceptable"] = acceptable or []
    return exercise


def _plc(index):
    return "plc-pq%02d" % index


def _pq(index, skill, difficulty, level_hint, exercise, explanation_uz):
    return {
        "id": "pq%02d" % index,
        "skill": skill,
        "difficulty": difficulty,
        "level_hint": level_hint,
        "exercise": exercise,
        "explanation_uz": explanation_uz,
    }


def _exam_rubric(rows):
    return [
        {"criterion": criterion, "criterion_uz": criterion_uz,
         "band_6": band_6, "band_7": band_7, "band_8": band_8}
        for criterion, criterion_uz, band_6, band_7, band_8 in rows
    ]


def _lab_rubric(rows):
    return [
        {"criterion": criterion, "criterion_uz": criterion_uz,
         "weak": weak, "good": good, "strong": strong}
        for criterion, criterion_uz, weak, good, strong in rows
    ]


def _ielts_task(task_id, section, title, title_uz, duration_seconds,
                instructions_uz, exercise_ids, prompt, prompt_uz, model_answer,
                checklist, rubric, answer_explanations, audio_note_uz=""):
    return {
        "id": task_id,
        "section": section,
        "title": title,
        "title_uz": title_uz,
        "duration_seconds": duration_seconds,
        "instructions_uz": instructions_uz,
        "exercise_ids": list(exercise_ids),
        "prompt": prompt,
        "prompt_uz": prompt_uz,
        "model_answer": model_answer,
        "checklist": list(checklist),
        "rubric": rubric,
        "answer_explanations": dict(answer_explanations),
        "audio_note_uz": audio_note_uz,
    }


def _cefr_task(task_id, skill, level, title, title_uz, duration_seconds,
               instructions_uz, prompt, prompt_uz, exercise_ids, model_answer,
               checklist, rubric, answer_explanations, audio_note_uz=""):
    # The instructions are used by the UI as guidance; the public task schema
    # keeps them separate from the prompt, so they are not stored as a key.
    return {
        "id": task_id,
        "skill": skill,
        "level": level,
        "title": title,
        "title_uz": title_uz,
        "duration_seconds": duration_seconds,
        "prompt": prompt,
        "prompt_uz": prompt_uz,
        "exercise_ids": list(exercise_ids),
        "model_answer": model_answer,
        "checklist": list(checklist),
        "rubric": rubric,
        "answer_explanations": dict(answer_explanations),
        "audio_note_uz": audio_note_uz,
    }


def _writing_lab(entry_id, level, type_name, prompt, prompt_uz, vocabulary,
                 plan, model_answer, rubric_rows, grammar_checks,
                 band_descriptor_uz):
    return {
        "id": entry_id,
        "level": level,
        "type": type_name,
        "prompt": prompt,
        "prompt_uz": prompt_uz,
        "topic_vocabulary": [
            {"word": word, "translation": translation, "example": example}
            for word, translation, example in vocabulary
        ],
        "paragraph_plan": [
            {"stage": stage, "stage_uz": stage_uz, "guidance_uz": guidance_uz}
            for stage, stage_uz, guidance_uz in plan
        ],
        "model_answer": model_answer,
        "rubric": _lab_rubric(rubric_rows),
        "grammar_checks": [
            {"prompt": check_prompt, "prompt_uz": check_prompt_uz,
             "answer": answer, "explanation_uz": explanation_uz}
            for check_prompt, check_prompt_uz, answer, explanation_uz
            in grammar_checks
        ],
        "band_descriptor_uz": band_descriptor_uz,
    }


def _speaking_lab(entry_id, level, part, prompt, prompt_uz, model_response,
                  pronunciation_guidance_uz, follow_up_questions, self_check):
    return {
        "id": entry_id,
        "level": level,
        "part": part,
        "prompt": prompt,
        "prompt_uz": prompt_uz,
        "model_response": model_response,
        "pronunciation_guidance_uz": pronunciation_guidance_uz,
        "follow_up_questions": list(follow_up_questions),
        "self_check": list(self_check),
    }


def _listening_lab(entry_id, level, script_id, focus_uz, strategy_uz,
                   question_ids, transcript_note_uz=AUDIO_NOTE_UZ):
    return {
        "id": entry_id,
        "level": level,
        "script_id": script_id,
        "focus_uz": focus_uz,
        "strategy_uz": strategy_uz,
        "questions": list(question_ids),
        "transcript_note_uz": transcript_note_uz,
    }


# Populated in sections below so the data stays easy to review and extend.
PLACEMENT_QUESTIONS = []
PLACEMENT_CONFIG = {}
IELTS_TASKS = []
CEFR_TASKS = []
WRITING_LAB = []
SPEAKING_LAB = []
LISTENING_LAB = []

# ---------------------------------------------------------------------------
# Placement question bank (32 original objective items)
# ---------------------------------------------------------------------------

PLACEMENT_QUESTIONS.extend([
    # Grammar
    _pq(1, "grammar", 1, "A1",
        _fill(_plc(1), "a1-basic-grammar-u1-l1", "grammar",
              "Complete: He ___ (work) in a bank.",
              "To'ldiring: He ___ (work) in a bank.",
              "works", "He/she/it bilan oddiy hozirgi zamonda fe'lga -s qo'shiladi.",
              acceptable=[["Works"]]),
        "Uchinchi shaxs birlikda Present Simple fe'li 'works' bo'ladi."),
    _pq(2, "grammar", 1, "A1",
        _mc(_plc(2), "a1-foundations-u1-l2", "grammar",
            "Choose the correct article: She is ___ engineer.",
            "To'g'ri artiklni tanlang: She is ___ engineer.",
            [("an", "an"), ("a", "a"), ("the", "the"), ("zero", "no article")],
            "an", "Unli tovush bilan boshlanadigan so'z oldidan 'an' ishlatiladi."),
        "'Engineer' unli tovush bilan boshlangani uchun 'an' kerak."),
    _pq(3, "grammar", 2, "A2",
        _gc(_plc(3), "a2-past-u1-l1", "grammar",
            "Correct the mistake: Did you watched TV last night?",
            "Xatoni tuzating: Did you watched TV last night?",
            "Did you watch TV last night?",
            "Did bilan savolda asosiy fe'l o'tgan shaklda emas, asosiy shaklda keladi.",
            acceptable=["Did you watch TV last night?"]),
        "Did savolida fe'l 'watch' shaklida bo'lishi kerak."),
    _pq(4, "grammar", 2, "A2",
        _fill(_plc(4), "a1-foundations-u2-l2", "grammar",
              "Fill in: We meet ___ 5 o'clock. My birthday is ___ May.",
              "To'ldiring: We meet ___ 5 o'clock. My birthday is ___ May.",
              ["at", "in"], "Aniq soat bilan 'at', oy nomi bilan 'in' ishlatiladi."),
        "Soat uchun at, oy uchun in to'g'ri predloglardir."),
    _pq(5, "grammar", 3, "B1",
        _mc(_plc(5), "b1-experience-u1-l1", "grammar",
            "Choose the correct form: Have you ever ___ a horse?",
            "To'g'ri shaklni tanlang: Have you ever ___ a horse?",
            [("ridden", "ridden"), ("ride", "ride"), ("rode", "rode"),
             ("riding", "riding")], "ridden",
            "Have dan keyin o'tgan participle shakli, ya'ni 'ridden' kerak."),
        "Present Perfect savolida 'have + past participle' tuzilmasi ishlatiladi."),
    _pq(6, "grammar", 3, "B1",
        _gc(_plc(6), "b1-future-u1-l2", "grammar",
            "Correct the mistake: If it will rain, we will stay home.",
            "Xatoni tuzating: If it will rain, we will stay home.",
            "If it rains, we will stay home.",
            "Birinchi shartli gapning shart qismida hozirgi zamon ishlatiladi."),
        "If bandida 'will' emas, 'rains' keladi."),
    _pq(7, "grammar", 4, "B2",
        _gc(_plc(7), "b2-advanced-grammar-u2-l1", "grammar",
            "Correct the mistake: The letter was wrote by him.",
            "Xatoni tuzating: The letter was wrote by him.",
            "The letter was written by him.",
            "Passiv sifatda 'be + past participle' kerak: write -> wrote -> written."),
        "Passivda 'was written' to'g'ri shakldir."),
    _pq(8, "grammar", 5, "C1",
        _gc(_plc(8), "c1-mastery-u1-l2", "grammar",
            "Correct the mistake: Not only he came late, but also forgot the file.",
            "Xatoni tuzating: Not only he came late, but also forgot the file.",
            "Not only did he come late, but he also forgot the file.",
            "'Not only' boshida kelganda inversiya va parallel tuzilma talab qilinadi."),
        "Inversiya bilan 'did he come' va 'but he also forgot' kerak."),

    # Vocabulary
    _pq(9, "vocabulary", 1, "A1",
        _vt(_plc(9), "a1-foundations-u1-l1", "vocabulary",
            "Which word is a greeting?",
            "Qaysi so'z salomlashish iborasidir?",
            [("hello", "Hello"), ("chair", "Chair"), ("window", "Window"),
             ("book", "Book")], "hello",
            "'Hello' dastlabki salomlashish iborasidir."),
        "Salomlashish so'zi 'hello'."),
    _pq(10, "vocabulary", 1, "A1",
        _fill(_plc(10), "a1-daily-life-u2-l1", "vocabulary",
              "Complete: My father's sister is my ____.",
              "To'ldiring: My father's sister is my ____.",
              "aunt", "Otaning singlisi yoki akasining xotini 'aunt' deb ataladi.",
              acceptable=[["Aunt"]]),
        "Ota tomondan ayol qarindosh 'aunt'."),
    _pq(11, "vocabulary", 2, "A2",
        _vt(_plc(11), "a2-travel-u1-l1", "vocabulary",
            "Which vehicle travels on tracks?",
            "Qaysi transport rels bo'ylab harakatlanadi?",
            [("train", "Train"), ("bus", "Bus"), ("taxi", "Taxi"),
             ("bicycle", "Bicycle")], "train",
            "Poyezd rels bo'ylab harakatlanadigan transportdir."),
        "Rels bo'ylab yuradigan transport 'train'."),
    _pq(12, "vocabulary", 2, "A2",
        _match(_plc(12), "a2-food-u1-l1", "vocabulary",
               "Match the quantity phrase with the food item.",
               "Miqdor iborasini mahsulot bilan ulang.",
               [("a litre of", "milk"), ("a loaf of", "bread"),
                ("a packet of", "rice"), ("a kilo of", "apples")],
               "Har bir miqdor iborasi ma'lum mahsulot bilan birga keladi."),
        "a litre of milk, a loaf of bread, a packet of rice, a kilo of apples."),
    _pq(13, "vocabulary", 3, "B1",
        _vt(_plc(13), "b1-work-u1-l1", "vocabulary",
            "A person you work with is a ...",
            "Birga ishlaydigan odam sizning ... bo'ladi.",
            [("colleague", "Colleague"), ("customer", "Customer"),
             ("neighbour", "Neighbour"), ("relative", "Relative")], "colleague",
            "'Colleague' bir xil ish joyida ishlaydigan kishini bildiradi."),
        "Ishdosh so'zi inglizcha 'colleague'."),
    _pq(14, "vocabulary", 3, "B1",
        _match(_plc(14), "b1-work-u1-l1", "vocabulary",
               "Match the verb with the workplace phrase.",
               "Fe'lni ish iborasi bilan ulang.",
               [("apply for", "a job"), ("attend", "a meeting"),
                ("meet", "a deadline"), ("write", "a report")],
               "Ish iboralarida fe'l va to'ldiruvchi mos kelishi kerak."),
        "apply for a job, attend a meeting, meet a deadline, write a report."),
    _pq(15, "vocabulary", 4, "B2",
        _vt(_plc(15), "b2-opinions-u1-l1", "vocabulary",
            "Which linker introduces a contrasting idea?",
            "Qaysi bog'lovchi qarama-qarshi fikrni kiritadi?",
            [("However", "However"), ("Moreover", "Moreover"),
             ("Therefore", "Therefore"), ("Also", "Also")], "However",
            "'However' qarama-qarshi fikrga o'tish uchun ishlatiladi."),
        "Qarama-qarshilik bog'lovchisi 'However'."),
    _pq(16, "vocabulary", 5, "C1",
        _vt(_plc(16), "c1-fluency-u1-l1", "vocabulary",
            "Which word means 'in spite of'?",
            "Qaysi so'z 'qaramay' degan ma'noni bildiradi?",
            [("despite", "Despite"), ("therefore", "Therefore"),
             ("moreover", "Moreover"), ("besides", "Besides")], "despite",
            "'Despite' istisno yoki qaramalik ma'nosini bildiradi."),
        "'In spite of' ma'nosi 'despite' bilan ifodalanadi."),

    # Reading
    _pq(17, "reading", 1, "A1",
        _rc(_plc(17), "a1-daily-life-u1-l1",
            "What time does Ali go to school?",
            "Ali maktabga soat nechada boradi?",
            "p01", [("at seven", "At seven"), ("at eight", "At eight"),
                    ("at nine", "At nine"), ("at six", "At six")], "at eight",
            "Matnda 'I go to school at eight' deyilgan."),
        "Matndagi 'at eight' iborasi javobni beradi."),
    _pq(18, "reading", 1, "A1",
        _tf(_plc(18), "a1-daily-life-u1-l1", "reading",
            "According to the passage, Ali gets up at seven.",
            "Matnga ko'ra, Ali yettida turadi.", True,
            "Matn birinchi gapida 'I get up at seven o'clock' deyilgan.",
            passage_id="p01"),
        "Bu ma'lumot matnda to'g'ridan-to'g'ri keltirilgan."),
    _pq(19, "reading", 2, "A2",
        _rc(_plc(19), "a2-travel-u2-l1",
            "How many nights does the guest want to stay?",
            "Mehmon necha kech qolmoqchi?",
            "p03", [("one", "One"), ("two", "Two"), ("three", "Three"),
                    ("four", "Four")], "two",
            "Xatda 'I would like to book a room for two nights' deyilgan."),
        "Bron xatida ikki kech ko'rsatilgan."),
    _pq(20, "reading", 2, "A2",
        _rc(_plc(20), "a2-past-u2-l1",
            "How did the family travel to the coast?",
            "Oila sohilga qanday borgan?",
            "p02", [("by train", "By train"), ("by plane", "By plane"),
                    ("by bus", "By bus"), ("by car", "By car")], "by train",
            "Matn 'travelled to the coast by train' deb boshlanadi."),
        "Sohilga poyezd bilan borganliklari aytilgan."),
    _pq(21, "reading", 3, "B1",
        _rc(_plc(21), "b1-work-u1-l2",
            "Which skill is required for the job?",
            "Ish uchun qaysi ko'nikma talab qilinadi?",
            "p04", [("communication", "Communication"),
                    ("cooking", "Cooking"), ("sailing", "Sailing"),
                    ("gardening", "Gardening")], "communication",
            "E'londa 'Essential requirements are good communication skills' deyilgan."),
        "Asosiy talab sifatida muloqot ko'nikmasi keltirilgan."),
    _pq(22, "reading", 3, "B1",
        _rc(_plc(22), "b1-experience-u2-l2",
            "What does the library offer in the evening?",
            "Kutubxona oqshomda nima taklif qiladi?",
            "p05", [("reading clubs", "Reading clubs"),
                    ("free meals", "Free meals"),
                    ("sports classes", "Sports classes"),
                    ("travel tickets", "Travel tickets")], "reading clubs",
            "Matnda 'Every Tuesday evening the library hosts reading clubs' deyilgan."),
        "Oqshom faoliyati sifatida o'qish klublari tilga olinadi."),
    _pq(23, "reading", 4, "B2",
        _rc(_plc(23), "b2-opinions-u1-l2",
            "What does the writer recommend about school uniforms?",
            "Muallif maktab formalari haqida nima tavsiya qiladi?",
            "p07", [("allowing choice", "Allowing choice"),
                    ("banning all uniforms", "Banning all uniforms"),
                    ("making them free", "Making them free"),
                    ("ending school", "Ending school")], "allowing choice",
            "Muallif 'schools should allow a choice' deb yozadi."),
        "Tanlovga ruxsat berish tavsiya etilgan."),
    _pq(24, "reading", 5, "C1",
        _rc(_plc(24), "c1-fluency-u1-l2",
            "What is the writer's main conclusion about the policy?",
            "Muallif siyosat bo'yicha asosiy xulosasi nima?",
            "p09", [("long-term benefit", "Long-term benefit"),
                    ("immediate failure", "Immediate failure"),
                    ("no change", "No change"),
                    ("higher costs only", "Higher costs only")], "long-term benefit",
            "Matn xulosasida 'investment in training produces long-term benefits' deyilgan."),
        "Asosiy xulosa uzoq muddatli foyda ekanligi ko'rsatilgan."),

    # Listening (transcript-based, browser-synthesized playback only)
    _pq(25, "listening", 1, "A1",
        _tf(_plc(25), "a1-basic-grammar-u2-l2", "listening",
            "The speaker says she is from Tashkent.",
            "Ma'ruzachi Toshkentdan ekanligini aytadi.", True,
            "Transkriptda 'I am from Tashkent' deyilgan.",
            script_id="s01", audio_label_uz=AUDIO_LABEL_UZ,
            audio_note_uz=AUDIO_NOTE_UZ),
        "Bu fakt transkriptning ikkinchi gapida mavjud."),
    _pq(26, "listening", 2, "A1",
        _mc(_plc(26), "a1-basic-grammar-u2-l2", "listening",
            "Where does the speaker study?",
            "Ma'ruzachi qayerda o'qiydi?",
            [("at a language school", "At a language school"),
             ("at a university", "At a university"),
             ("at home", "At home"),
             ("at a sports club", "At a sports club")], "at a language school",
            "Transkriptda 'I study at a language school near my home' deyilgan.",
            script_id="s01", audio_label_uz=AUDIO_LABEL_UZ,
            audio_note_uz=AUDIO_NOTE_UZ),
        "O'qish joyi sifatida til maktabi aytilgan."),
    _pq(27, "listening", 2, "A2",
        _fill(_plc(27), "a2-food-u2-l1", "listening",
              "Complete from the transcript: Add two ____ of flour.",
              "Transkript asosida to'ldiring: Add two ____ of flour.",
              "cups", "Transkriptda 'add two cups of flour' deyilgan.",
              acceptable=[["Cups"]], script_id="s03",
              audio_label_uz=AUDIO_LABEL_UZ, audio_note_uz=AUDIO_NOTE_UZ),
        "Un miqdori ikki stakan (two cups) ekanligi aytilgan."),
    _pq(28, "listening", 2, "A2",
        _mc(_plc(28), "a2-travel-u1-l1", "listening",
            "Which platform is the train arriving at?",
            "Poyezd qaysi platformaga keladi?",
            [("three", "Three"), ("one", "One"), ("five", "Five"),
             ("eight", "Eight")], "three",
            "E'lonning birinchi gapida 'arriving at platform three' deyilgan.",
            script_id="s05", audio_label_uz=AUDIO_LABEL_UZ,
            audio_note_uz=AUDIO_NOTE_UZ),
        "Platform raqami uch (three) ekanligi e'lon qilingan."),
    _pq(29, "listening", 3, "B1",
        _fill(_plc(29), "b1-experience-u2-l1", "listening",
              "Complete from the transcript: She goes swimming ____ a week.",
              "Transkript asosida to'ldiring: She goes swimming ____ a week.",
              "twice", "Transkriptning birinchi gapida 'twice a week' deyilgan.",
              acceptable=[["Twice"]], script_id="s06",
              audio_label_uz=AUDIO_LABEL_UZ, audio_note_uz=AUDIO_NOTE_UZ),
        "Suzish chastotasi haftada ikki marta."),
    _pq(30, "listening", 4, "B2",
        _mc(_plc(30), "b2-opinions-u2-l2", "listening",
            "What is the main concern in the debate clip?",
            "Bahs parchasidagi asosiy tashvish nima?",
            [("cost", "Cost"), ("weather", "Weather"),
             ("transport", "Transport"), ("music", "Music")], "cost",
            "Transkript 'The proposal is too expensive' bilan boshlanadi.",
            script_id="s08", audio_label_uz=AUDIO_LABEL_UZ,
            audio_note_uz=AUDIO_NOTE_UZ),
        "Asosiy tashvish taklifning narxi (cost)."),
    _pq(31, "listening", 5, "C1",
        _fill(_plc(31), "c1-professional-u1-l1", "listening",
              "Complete from the transcript: If you lower the price, we will sign the ____ today.",
              "Transkript asosida to'ldiring: If you lower the price, we will sign the ____ today.",
              "contract", "Transkriptda 'we will sign the contract today' deyilgan.",
              acceptable=[["Contract"]], script_id="s09",
              audio_label_uz=AUDIO_LABEL_UZ, audio_note_uz=AUDIO_NOTE_UZ),
        "Shartnoma (contract) shu kuni imzolanishi aytilgan."),
    _pq(32, "listening", 5, "C1",
        _tf(_plc(32), "c1-professional-u2-l2", "listening",
            "The speaker outlines three main points in the presentation opening.",
            "Ma'ruzachi taqdimot boshida uch asosiy nuqtani e'lon qiladi.", True,
            "Transkriptda 'Today I will outline three points' deyilgan.",
            script_id="s10", audio_label_uz=AUDIO_LABEL_UZ,
            audio_note_uz=AUDIO_NOTE_UZ),
        "Taqdimot rejasida uch nuqta ko'rsatilgan."),
])


# ---------------------------------------------------------------------------
# Placement configuration
# ---------------------------------------------------------------------------

PLACEMENT_CONFIG = {
    "levels": list(_LEVEL_CODES),
    "thresholds": [
        {"max_score": 20, "level": "A1", "label_uz": "Boshlang'ich (A1)"},
        {"max_score": 40, "level": "A2", "label_uz": "Elementar (A2)"},
        {"max_score": 60, "level": "B1", "label_uz": "O'rta (B1)"},
        {"max_score": 80, "level": "B2", "label_uz": "O'rta yuqori (B2)"},
        {"max_score": 100, "level": "C1", "label_uz": "Yuqori (C1)"},
    ],
    "skills": {
        "grammar": {"label_uz": "Grammatika", "weight": 1.0},
        "vocabulary": {"label_uz": "Lug'at", "weight": 1.0},
        "reading": {"label_uz": "O'qish", "weight": 1.0},
        "listening": {"label_uz": "Tinglash", "weight": 1.0},
    },
    "limitations_uz": [
        "Bu joylashtirish testi rasmiy CEFR sertifikati emas va xalqaro tan olingan baho hisoblanmaydi.",
        "Natija faqat ushbu oyintiq savollar bankiga asoslangan taxminiy daraja ko'rsatkichidir.",
        "Tinglash savollari transkript asosida brauzerda sintez qilingan nutq bilan ijro etiladi; haqiqiy yozuv ishlatilmaydi.",
        "Test yozma va og'zaki ishlab chiqarish ko'nikmalarining to'liq bahosini bermaydi.",
        "Texnik muammolar yoki chalg'itish natijani noto'g'ri ko'rsatishi mumkin; o'qituvchi bahosi bilan tasdiqlang.",
    ],
    "adaptive_rules": {
        "min_difficulty": 1,
        "max_difficulty": 5,
        "correct": {
            "delta": 1,
            "rule_uz": "To'g'ri javobdan keyin keyingi savol qiyinligi bir pog'ona oshiriladi.",
        },
        "incorrect": {
            "delta": -1,
            "rule_uz": "Noto'g'ri javobdan keyin keyingi savol qiyinligi bir pog'ona pasaytiriladi.",
        },
        "streak": {
            "length": 3,
            "delta": 1,
            "rule_uz": "Ketma-ket uch to'g'ri javobdan keyin qiyinlik qo'shimcha bir pog'ona oshadi.",
        },
        "skill_rotation_uz": "Ko'nikmalar navbatma-navbat beriladi; qiyinlik chegaraga yetganda o'zgarishsiz qoladi.",
    },
}

# ---------------------------------------------------------------------------
# IELTS-style practice tasks (original questions only)
# ---------------------------------------------------------------------------

IELTS_TASKS.extend([
    _ielts_task(
        "ielts-lib-listen-01", "Listening",
        "Hobbies conversation: specific information",
        "Hobbi haqidagi suhbat: aniq ma'lumot",
        300,
        "Transkript asosida brauzerda sintez qilingan nutqni tinglang. Javoblaringizni faqat transkriptdagi ma'lumot bilan asoslang.",
        ["ex-b1-experience-u2-l1-1", "ex-b1-experience-u2-l1-2"],
        "Listen to the conversation about hobbies. Complete the frequency note and decide whether the attitude statement is true or false.",
        "Hobbi haqidagi suhbatni tinglang. Chastota haqidagi izohni to'ldiring va munosabat haqidagi gapning to'g'riligini aniqlang.",
        "She goes swimming twice a week. The man does not enjoy cooking.",
        ["Writes the exact frequency phrase", "Checks the attitude against the transcript", "Uses only information that is stated"],
        _exam_rubric([
            ("Listening accuracy", "Tinglash aniqligi",
             "Identifies one explicit detail with support.",
             "Identifies both required details accurately.",
             "Identifies details and explains the wording that proves them."),
            ("Evidence from transcript", "Transkriptdagi dalil",
             "Refers generally to the topic.",
             "Quotes or paraphrases the relevant line.",
             "Links each answer to a precise transcript phrase."),
            ("Strategy use", "Strategiya qo'llash",
             "Guesses when unsure.",
             "Listens for key words before answering.",
             "Predicts likely answer types and checks them while listening."),
        ]),
        {
            "ex-b1-experience-u2-l1-1": "'twice a week' is stated directly in the transcript.",
            "ex-b1-experience-u2-l1-2": "The man says he has never liked cooking, so the statement is false.",
        },
        AUDIO_NOTE_UZ,
    ),
    _ielts_task(
        "ielts-lib-listen-02", "Listening",
        "A recipe conversation: sequence and quantity",
        "Retsept suhbati: tartib va miqdor",
        300,
        "Brauzer transkriptdan sintez qilgan nutqni tinglang. Tartib so'zlariga va miqdor iboralariga e'tibor bering.",
        ["ex-a2-food-u2-l1-1", "ex-a2-food-u2-l1-2"],
        "Listen to the cooking conversation. Identify what is added first and the amount of flour used.",
        "Oshpaz suhbatini tinglang. Avval nima qo'shilganligini va qancha un ishlatilganligini aniqlang.",
        "The cook adds onions and oil first, and then adds two cups of flour.",
        ["Identifies the first action", "Records the correct quantity", "Keeps the order of the steps clear"],
        _exam_rubric([
            ("Listening accuracy", "Tinglash aniqligi",
             "Recognises one familiar quantity word.",
             "Identifies the first ingredient and the quantity.",
             "Identifies both details and the sequencing language."),
            ("Evidence from transcript", "Transkriptdagi dalil",
             "Relies on general knowledge of recipes.",
             "Matches answers to 'First' and 'Then'.",
             "Explains how 'First' and 'two cups' signal the answers."),
            ("Strategy use", "Strategiya qo'llash",
             "Tries to translate every word.",
             "Listens for numbers and sequencing words.",
             "Predicts nouns after number words and verifies them."),
        ]),
        {
            "ex-a2-food-u2-l1-1": "The transcript says 'add two cups of flour'.",
            "ex-a2-food-u2-l1-2": "The transcript starts with 'First, add the onions and a little oil'.",
        },
        AUDIO_NOTE_UZ,
    ),
    _ielts_task(
        "ielts-lib-listen-03", "Listening",
        "A negotiation: condition and agreement",
        "Muzokara: shart va kelishuv",
        360,
        "Sintezlangan nutqni tinglang. Narx taklifi va sotuvchi qo'shgan shartni ajrating.",
        ["ex-c1-professional-u1-l1-1", "ex-c1-professional-u1-l1-2"],
        "Listen to the negotiation and identify the buyer's request and the exact word in the agreed contract sentence.",
        "Muzokarani tinglang va xaridorning talabini hamda kelishilgan gapdagi so'zni aniqlang.",
        "The buyer asks for a lower price; the agreed sentence ends with 'we will sign the contract today'.",
        ["Separates the request from the condition", "Writes the missing noun exactly", "Uses formal listening notes"],
        _exam_rubric([
            ("Listening accuracy", "Tinglash aniqligi",
             "Catches the general topic of the discussion.",
             "Identifies the request and the key noun.",
             "Identifies both and explains the conditional relationship."),
            ("Evidence from transcript", "Transkriptdagi dalil",
             "Summarises loosely.",
             "Uses the exact conditional sentence.",
             "Explains how 'provided that' introduces the seller's condition."),
            ("Strategy use", "Strategiya qo'llash",
             "Listens for isolated words only.",
             "Focuses on conditional clauses.",
             "Tracks who makes each offer and records it in notes."),
        ]),
        {
            "ex-c1-professional-u1-l1-1": "The buyer says the price is higher than the budget and asks for a better rate.",
            "ex-c1-professional-u1-l1-2": "The exact phrase is 'we will sign the contract today'.",
        },
        AUDIO_NOTE_UZ,
    ),
    _ielts_task(
        "ielts-lib-read-01", "Reading",
        "A job advertisement: essential requirements",
        "Ish e'loni: asosiy talablar",
        480,
        "Matnni skanerlab, asosiy talab va ariza materiallarini toping. Javoblaringizni matndagi iboralar bilan asoslang.",
        ["ex-b1-work-u1-l2-1", "ex-b1-work-u1-l2-2"],
        "Read the job advertisement and find the required skill and the document that should accompany the CV.",
        "Ish e'lonini o'qib, talab qilingan ko'nikma va CV bilan yuboriladigan hujjatni toping.",
        "Good communication skills are essential, and applicants should send a short cover letter.",
        ["Finds the word 'Essential'", "Identifies the extra document", "Avoids using outside knowledge"],
        _exam_rubric([
            ("Reading accuracy", "O'qish aniqligi",
             "Finds one detail after rereading.",
             "Finds both requested details.",
             "Finds both and distinguishes essential from desirable."),
            ("Text evidence", "Matndagi dalil",
             "Gives an answer without a quote.",
             "Points to the relevant sentence.",
             "Explains the exact wording that makes the answer certain."),
            ("Skimming and scanning", "Skimming va scanning",
             "Reads every word slowly.",
             "Scans for key nouns first.",
             "Predicts the answer form, then verifies it in the text."),
        ]),
        {
            "ex-b1-work-u1-l2-1": "'Essential requirements are good communication skills' gives the answer.",
            "ex-b1-work-u1-l2-2": "The text says applicants should send a CV and a short cover letter.",
        },
    ),
    _ielts_task(
        "ielts-lib-read-02", "Reading",
        "A film review: reviewer's judgement",
        "Film sharhi: muallif bahosi",
        480,
        "Sharhni o'qing. Maqtov va tanqidni farqlang, muallifning umumiy bahosini aniqlang.",
        ["ex-b2-culture-u1-l1-1"],
        "Read the film review and identify what the reviewer praises about the film.",
        "Film sharhini o'qib, muallif filmda nimani maqtaganligini aniqlang.",
        "The reviewer praises the acting and describes it as excellent throughout.",
        ["Finds the positive evaluation", "Does not confuse praise with criticism", "Supports the answer with a quote"],
        _exam_rubric([
            ("Reading accuracy", "O'qish aniqligi",
             "Identifies a general positive word.",
             "Identifies the exact feature praised.",
             "Identifies the feature and contrasts it with the criticism."),
            ("Text evidence", "Matndagi dalil",
             "Uses the title as evidence.",
             "Quotes 'the acting is excellent'.",
             "Explains how 'Even so' introduces the overall judgement."),
            ("Skimming and scanning", "Skimming va scanning",
             "Reads line by line without a plan.",
             "Scans for evaluative adjectives.",
             "Separates positive and negative language before answering."),
        ]),
        {
            "ex-b2-culture-u1-l1-1": "The review states 'the acting is excellent throughout'.",
        },
    ),
    _ielts_task(
        "ielts-lib-read-03", "Reading",
        "An opinion article: conclusion and concession",
        "Fikr maqolasi: xulosa va tan olish",
        600,
        "Maqolani o'qing. Muallifning asosiy xulosasi bilan qarshi fikrni farqlang.",
        ["ex-c1-fluency-u1-l2-1", "ex-c1-fluency-u1-l2-2"],
        "Read the article about automation and identify the writer's main conclusion and the way an opposing view is handled.",
        "Avtomatlashtirish haqidagi maqolani o'qib, muallifning asosiy xulosasini va qarshi fikrga munosabatini aniqlang.",
        "The conclusion favours long-term benefit from training, and the writer acknowledges critics before answering them.",
        ["Identifies the concluding sentence", "Recognises a concession", "Keeps contrasting views separate"],
        _exam_rubric([
            ("Reading accuracy", "O'qish aniqligi",
             "Finds a detail in the first paragraph.",
             "Finds the main conclusion and the concession.",
             "Explains the function of 'Admittedly', 'However' and 'Critics reply'."),
            ("Text evidence", "Matndagi dalil",
             "Paraphrases the whole text loosely.",
             "Uses the conclusion sentence as evidence.",
             "Tracks the argument from concession to rebuttal to conclusion."),
            ("Skimming and scanning", "Skimming va scanning",
             "Translates each sentence.",
             "Looks for discourse markers first.",
             "Maps the argument structure before answering detail questions."),
        ]),
        {
            "ex-c1-fluency-u1-l2-1": "The report concludes that investment in training produces long-term benefits.",
            "ex-c1-fluency-u1-l2-2": "'Admittedly' and 'Critics reply' show that an opposing view is acknowledged and answered.",
        },
    ),

    _ielts_task(
        "ielts-lib-w1-01", "Writing Task 1",
        "A formal email about a training course",
        "O'quv kursi haqida rasmiy xat",
        1200,
        "Kamida 150 so'z yozing. Maqsadni birinchi gapda ayting, barcha so'ralgan ma'lumotlarni qamrab oling va rasmiy salom hamda imzo ishlating.",
        [],
        "Write a formal email to a course provider asking about next year's English course: dates, total price, certificate and whether materials are included.",
        "Kurs tashkilotchisiga kelasi yilgi ingliz tili kursi haqida sana, umumiy narx, sertifikat va materiallar kiritilganligini so'rab rasmiy xat yozing.",
        "Dear Sir/Madam, I am writing to ask about the English course planned for next year. Could you please send the dates, the total price and details of the certificate? I would also like to know whether the course materials are included in that price. I would be grateful for a reply before the end of the month. Thank you for your help. Yours faithfully, Aziz Karimov",
        ["States the purpose in the first sentence", "Covers all four requested points", "Uses a formal greeting and closing"],
        _exam_rubric([
            ("Task achievement", "Vazifa bajarilishi",
             "Covers two points with limited detail.",
             "Covers all points with a clear purpose.",
             "Covers all points and adds a polite, relevant closing request."),
            ("Coherence and cohesion", "Izchillik va bog'lanish",
             "Uses simple linking with frequent repetition.",
             "Organises the email into clear paragraphs.",
             "Uses precise linkers and natural paragraph progression."),
            ("Lexical and grammatical control", "Lug'at va grammatika",
             "Uses basic vocabulary with some errors.",
             "Uses formal vocabulary and mostly accurate structures.",
             "Uses a wide range of polite forms with almost no errors."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-w1-02", "Writing Task 1",
        "A hotel booking confirmation letter",
        "Mehmonxona bronini tasdiqlovchi xat",
        1080,
        "Bron tafsilotlarini aniq yozing, bitta savol bering va xushmuomala til ishlating.",
        [],
        "Write a short formal letter to a hotel confirming a two-night booking from 12 May and asking whether breakfast is included.",
        "12 Maydan boshlab ikki kechlik bronni tasdiqlab, nashto kiritilganligini so'rab mehmonxonaga qisqa rasmiy xat yozing.",
        "Dear Sir/Madam, I am writing to confirm my booking for two nights from 12 May. Could you please tell me whether breakfast is included in the room price? I will arrive in the evening and would appreciate a quiet room if possible. Thank you for your assistance. Yours faithfully, Laylo Azizova",
        ["Confirms the dates clearly", "Asks one direct question", "Maintains a polite formal tone"],
        _exam_rubric([
            ("Task achievement", "Vazifa bajarilishi",
             "Mentions the booking but omits a detail.",
             "Confirms the booking and asks the question.",
             "Adds a relevant practical detail without going off topic."),
            ("Coherence and cohesion", "Izchillik va bog'lanish",
             "Uses short, disconnected sentences.",
             "Uses a clear opening, question and closing.",
             "Uses smooth reference words such as 'the booking' and 'that price'."),
            ("Lexical and grammatical control", "Lug'at va grammatika",
             "Uses informal phrasing.",
             "Uses suitable formal phrases.",
             "Uses precise indirect questions and accurate polite forms."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-w2-01", "Writing Task 2",
        "Online learning and classroom study",
        "Onlayn ta'lim va sinfdagi dars",
        1800,
        "Kamida 250 so'zlik insho yozing. Ikkala fikrni muhokama qiling, keyin o'z fikringizni aniq bayon qiling.",
        [],
        "Some learners prefer online courses because they are flexible; others value classroom teaching. Discuss both views and give your own opinion.",
        "Ba'zi o'quvchilar moslashuvchanligi uchun onlayn kurslarni afzal ko'radi; boshqalari sinfdagi darsni qadrlaydi. Ikkala fikrni muhokama qilib, o'z fikringizni bering.",
        "Online courses are flexible: learners can pause a recording and review difficult points at their own pace. This helps people who work or live far from a college. Classroom teaching, however, gives immediate feedback and regular contact with a teacher. Group tasks also train communication skills that are hard to develop alone. In my view, neither format is complete by itself. The strongest programmes use short online lessons for independent practice and keep classroom time for discussion, questions and projects. Therefore, institutions should design blended courses rather than choose only one method.",
        ["Discusses both views", "States a clear personal opinion", "Ends with a reasoned conclusion"],
        _exam_rubric([
            ("Task response", "Vazifaga javob",
             "Presents one view only or repeats the question.",
             "Discusses both views and states an opinion.",
             "Develops each view with relevant examples and a clear conclusion."),
            ("Coherence and cohesion", "Izchillik va bog'lanish",
             "Uses mechanical linkers only.",
             "Uses clear topic sentences and paragraphing.",
             "Uses precise referencing and a logical progression of ideas."),
            ("Lexical resource", "Lug'at boyligi",
             "Uses a narrow, repetitive vocabulary.",
             "Uses topic vocabulary accurately.",
             "Uses precise, less common collocations with controlled meaning."),
            ("Grammatical accuracy", "Grammatika aniqligi",
             "Frequent errors confuse meaning.",
             "Uses a mix of simple and complex structures accurately.",
             "Uses varied structures with only occasional minor slips."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-w2-02", "Writing Task 2",
        "Reducing city traffic",
        "Shahar tirbandligini kamaytirish",
        1800,
        "Muammoni tan oling, ikki yechimni tahlil qiling va o'z tavsiyangizni asoslang.",
        [],
        "City traffic is increasing. Some people believe that building more roads is the best solution. To what extent do you agree or disagree?",
        "Shahar tirbandligi ortib bormoqda. Ba'zilar yangi yo'llar qurish eng yaxshi yechim deb hisoblaydi. Qanchalik rozisiz yoki rozi emassiz?",
        "Building new roads can reduce congestion for a short time, but it often encourages more people to drive. A wider road fills again once it becomes convenient. Better buses, reliable timetables and safe cycle lanes offer a more lasting answer because they give commuters a real choice. Employers can also help by allowing some staff to work from home two days a week. I therefore disagree that roads alone are the best solution. A combination of better public transport and flexible working reduces the number of journeys without expensive construction.",
        ["Gives a clear position", "Explains why roads alone are insufficient", "Supports the alternative solutions"],
        _exam_rubric([
            ("Task response", "Vazifaga javob",
             "Gives an opinion without reasons.",
             "Gives a clear position with relevant reasons.",
             "Fully answers the question and weighs the alternatives."),
            ("Coherence and cohesion", "Izchillik va bog'lanish",
             "Ideas are listed without order.",
             "Uses clear paragraphs and linkers.",
             "Uses a controlled argument with clear progression."),
            ("Lexical resource", "Lug'at boyligi",
             "Repeats the word 'traffic'.",
             "Uses accurate transport vocabulary.",
             "Uses precise collocations such as 'reliable timetables'."),
            ("Grammatical accuracy", "Grammatika aniqligi",
             "Errors interrupt understanding.",
             "Uses accurate complex sentences.",
             "Uses varied structures with high accuracy."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-w2-03", "Writing Task 2",
        "Lifelong learning for workers",
        "Ishchilar uchun umrbod ta'lim",
        1800,
        "Dalil va qarshi fikr keltirib, umrbod ta'limning ahamiyatini asoslang.",
        [],
        "In many careers, skills become outdated quickly. Why is lifelong learning important for workers, and how can employers support it?",
        "Ko'p kasblarda ko'nikmalar tez eskiradi. Ishchilar uchun umrbod ta'lim nima uchun muhim va ish beruvchilar uni qanday qo'llab-quvvatlashi mumkin?",
        "Lifelong learning helps workers adapt when tools and processes change. Without regular updates, confident employees may suddenly find their experience less useful. Short courses and practical workshops build new skills without requiring a full degree. Employers can support this by paying for training, timetabling study hours and recognising completed certificates in promotion decisions. Admittedly, studying alongside a full-time job is demanding. Nevertheless, the cost of doing nothing is higher, because teams become less able to solve new problems. In conclusion, continuous training is a shared responsibility that benefits both workers and organisations.",
        ["Answers both parts of the question", "Includes a concession", "Ends with a clear conclusion"],
        _exam_rubric([
            ("Task response", "Vazifaga javob",
             "Answers only one part of the question.",
             "Answers both parts with relevant support.",
             "Develops both parts and gives a balanced conclusion."),
            ("Coherence and cohesion", "Izchillik va bog'lanish",
             "Uses simple list-like structure.",
             "Uses logical paragraphing and linkers.",
             "Uses clear progression from problem to solution to conclusion."),
            ("Lexical resource", "Lug'at boyligi",
             "Uses limited work vocabulary.",
             "Uses topic vocabulary accurately.",
             "Uses precise vocabulary such as 'timetabling study hours'."),
            ("Grammatical accuracy", "Grammatika aniqligi",
             "Frequent basic errors.",
             "Mostly accurate complex structures.",
             "Accurate and varied structures with effective hedging."),
        ]),
        {},
    ),
])

IELTS_TASKS.extend([
    _ielts_task(
        "ielts-lib-s1-01", "Speaking Part 1",
        "Short answers about your hometown",
        "Tug'ilgan shahringiz haqida qisqa javoblar",
        180,
        "Har bir savolga to'g'ridan-to'g'ri javob bering va bir qo'shimcha tafsilot qo'shing. Oddiy, aniq til ishlating.",
        [],
        "Answer three short questions: Where are you from? What is it famous for? Do you like living there?",
        "Uch qisqa savolga javob bering: qayerdansiz? Shahringiz nimasi bilan mashhur? U yerda yashashni yoqtirasizmi?",
        "I am from Bukhara. It is famous for its old buildings and history. I like living there because the streets are quiet and my family is nearby.",
        ["Answers each question directly", "Adds one detail per answer", "Uses everyday vocabulary naturally"],
        _exam_rubric([
            ("Fluency and coherence", "Ravonlik va izchillik",
             "Gives very short answers with long pauses.",
             "Answers all questions and extends one answer.",
             "Links ideas naturally and maintains an easy flow."),
            ("Lexical resource", "Lug'at boyligi",
             "Uses only basic words.",
             "Uses suitable everyday vocabulary.",
             "Uses precise descriptive vocabulary without sounding memorised."),
            ("Grammatical accuracy and pronunciation", "Grammatika va talaffuz",
             "Frequent errors and unclear sounds.",
             "Mostly accurate sentences and clear speech.",
             "Accurate structures with effective stress and intonation."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-s1-02", "Speaking Part 1",
        "Short answers about your daily routine",
        "Kundalik tartib haqida qisqa javoblar",
        180,
        "Vaqt iboralarini ishlatib, kundalik harakatlaringizni qisqa va aniq tasvirlang.",
        [],
        "Answer questions about your typical morning and what you do after it.",
        "Odatdagi ertalabingiz va undan keyin qiladigan ishlaringiz haqidagi savollarga javob bering.",
        "I usually get up at six and have breakfast with my family. After that I study English for an hour. In the afternoon I do my homework and help my mother in the kitchen.",
        ["Uses present simple for routines", "Includes time expressions", "Extends answers with a detail"],
        _exam_rubric([
            ("Fluency and coherence", "Ravonlik va izchillik",
             "Answers with single words.",
             "Gives full answers in a logical order.",
             "Sequences the day naturally with clear time markers."),
            ("Lexical resource", "Lug'at boyligi",
             "Repeats basic verbs.",
             "Uses routine vocabulary accurately.",
             "Uses natural collocations such as 'have breakfast'."),
            ("Grammatical accuracy and pronunciation", "Grammatika va talaffuz",
             "Confuses tenses frequently.",
             "Uses present simple accurately.",
             "Uses accurate structures and clear word stress."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-s2-01", "Speaking Part 2",
        "A person who has helped you",
        "Sizga yordam bergan odam",
        240,
        "Bir daqiqa atrofida gapiring. Odammi, nima qilganligini va natijani qisqa reja bilan bayon qiling.",
        [],
        "Talk for about one minute about a person who has helped you. Say who the person is, what they did and how you felt afterwards.",
        "Sizga yordam bergan odam haqida bir daqiqa gapiring. U kimligini, nima qilganligini va keyin o'zingizni qanday his qilganingizni ayting.",
        "I would like to talk about my aunt. She helped me prepare for my first English exam. Every evening she listened to me read and corrected my pronunciation patiently. She never made me feel embarrassed when I made mistakes. Thanks to her, I became much more confident and passed the exam.",
        ["Names the person", "Explains the action", "Mentions the result"],
        _exam_rubric([
            ("Fluency and coherence", "Ravonlik va izchillik",
             "Stops often and loses the thread.",
             "Keeps a clear beginning, middle and end.",
             "Develops the story smoothly with natural signposting."),
            ("Lexical resource", "Lug'at boyligi",
             "Uses a small set of words.",
             "Uses descriptive vocabulary accurately.",
             "Uses precise, natural phrasing without memorised language."),
            ("Grammatical accuracy and pronunciation", "Grammatika va talaffuz",
             "Errors and unclear pronunciation interrupt speech.",
             "Uses accurate sentences and is easy to follow.",
             "Uses varied structures with clear stress and intonation."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-s2-02", "Speaking Part 2",
        "A place you would like to visit",
        "Bormoqchi bo'lgan joyingiz",
        240,
        "Joy nomi, sabablar va rejangizni o'z ichiga olgan bir daqiqaliq nutq tayyorlang.",
        [],
        "Talk for about one minute about a place you would like to visit. Say where it is, why you want to go and what you would do there.",
        "Bormoqchi bo'lgan joyingiz haqida bir daqiqa gapiring. U qayerda ekanligini, nega bormoqchi ekanligingizni va u yerda nima qilardingiz, deb ayting.",
        "I would like to visit Samarkand. It is in the south of Uzbekistan and it is famous for its blue tiles and old buildings. I want to travel there with my family next spring. I think the history would be fascinating, and I would enjoy walking through the old streets and learning about the trade routes.",
        ["Names and locates the place", "Gives at least two reasons", "Describes planned activities"],
        _exam_rubric([
            ("Fluency and coherence", "Ravonlik va izchillik",
             "Gives disconnected phrases.",
             "Keeps a clear structure for the whole talk.",
             "Develops each point with natural expansion."),
            ("Lexical resource", "Lug'at boyligi",
             "Uses basic place vocabulary.",
             "Uses accurate descriptive words.",
             "Uses precise collocations such as 'old trade routes'."),
            ("Grammatical accuracy and pronunciation", "Grammatika va talaffuz",
             "Frequent errors impede meaning.",
             "Uses mostly accurate future forms.",
             "Uses varied structures and clear pronunciation of place names."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-s3-01", "Speaking Part 3",
        "Technology and the way people learn",
        "Texnologiya va odamlarning o'qish usuli",
        300,
        "Abstrakt savolga ehtiyotkor javob bering: bir tomondan foydasi, ikkinchi tomondan cheklovi haqida gapiring.",
        [],
        "Discuss whether technology changes the way people learn. Give a balanced answer with a reason.",
        "Texnologiya odamlarning o'qish usulini o'zgartiradimi, deb muhokama qiling. Sabab bilan muvozanatli javob bering.",
        "It could be argued that technology gives learners more independence, because they can review material at a convenient time. On the other hand, it may reduce direct contact with teachers, especially for younger students. In my view, the best results come from using digital tools to support classroom teaching rather than replace it.",
        ["Uses a hedging phrase", "Presents two sides", "States a clear overall view"],
        _exam_rubric([
            ("Fluency and coherence", "Ravonlik va izchillik",
             "Gives a short, unbalanced answer.",
             "Organises two sides and an opinion.",
             "Develops the discussion with clear logical links."),
            ("Lexical resource", "Lug'at boyligi",
             "Uses general words only.",
             "Uses topic vocabulary accurately.",
             "Uses precise abstract vocabulary and hedging expressions."),
            ("Grammatical accuracy and pronunciation", "Grammatika va talaffuz",
             "Frequent errors reduce clarity.",
             "Uses complex structures accurately.",
             "Uses advanced structures with confident, clear delivery."),
        ]),
        {},
    ),
    _ielts_task(
        "ielts-lib-s3-02", "Speaking Part 3",
        "Lifelong learning in modern workplaces",
        "Zamonaviy ish joylarida umrbod ta'lim",
        300,
        "Rasmiy ohangni saqlang, fikrni yumshating va aniq sabab keltiring.",
        [],
        "Discuss why continuous training matters in modern workplaces and who should pay for it.",
        "Zamonaviy ish joylarida uzluksiz ta'lim nima uchun muhimligini va uni kim to'lashi kerakligini muhokama qiling.",
        "It could be argued that continuous training is essential because tools change quickly and yesterday's methods may not solve today's problems. Nevertheless, long degrees are unrealistic for most workers, so short courses are probably the better option. As for funding, I would say employers should contribute, although workers also have a responsibility to keep their skills current.",
        ["Uses hedging language", "Gives reasons", "Keeps a formal tone"],
        _exam_rubric([
            ("Fluency and coherence", "Ravonlik va izchillik",
             "Answers in isolated sentences.",
             "Develops a clear position with support.",
             "Handles the abstract topic with smooth, extended answers."),
            ("Lexical resource", "Lug'at boyligi",
             "Uses repeated basic words.",
             "Uses work-related vocabulary accurately.",
             "Uses precise abstract nouns and hedging collocations."),
            ("Grammatical accuracy and pronunciation", "Grammatika va talaffuz",
             "Errors often obscure meaning.",
             "Uses accurate complex sentences.",
             "Uses a wide range of structures with clear, assured pronunciation."),
        ]),
        {},
    ),
])

# ---------------------------------------------------------------------------
# CEFR-style practice tasks (original, level-graded)
# ---------------------------------------------------------------------------

CEFR_TASKS.extend([
    _cefr_task(
        "cefr-lib-read-a1", "reading", "A1",
        "Finding times in a short text",
        "Qisqa matnda vaqtlarni topish",
        300,
        "Matnni o'qing va vaqt hamda oddiy harakatlarni toping. Har bir javobni matndagi so'z bilan asoslang.",
        "Read the short school-day text and answer the questions about times and actions.",
        "Maktab kuni haqidagi qisqa matnni o'qing va vaqt hamda harakatlar haqidagi savollarga javob bering.",
        ["ex-a1-daily-life-u1-l1-1", "ex-a1-daily-life-u1-l1-2"],
        "Ali goes to school at eight and gets up at seven.",
        ["Finds a time expression", "Checks the statement against the text", "Uses no outside information"],
        _exam_rubric([
            ("Understanding detail", "Tafsilotni tushunish",
             "Finds one time after rereading.",
             "Finds both details correctly.",
             "Finds details and points to the exact sentence."),
            ("Text support", "Matn asosi",
             "Guesses without support.",
             "Uses the relevant sentence.",
             "Explains the wording that proves each answer."),
            ("Reading strategy", "O'qish strategiyasi",
             "Translates every word.",
             "Scans for numbers and time words.",
             "Predicts the answer type and then checks it."),
        ]),
        {
            "ex-a1-daily-life-u1-l1-1": "'I go to school at eight' gives the time.",
            "ex-a1-daily-life-u1-l1-2": "The first sentence says 'I get up at seven o'clock'.",
        },
    ),
    _cefr_task(
        "cefr-lib-read-a2", "reading", "A2",
        "A hotel booking email: key details",
        "Mehmonxona bron xati: asosiy ma'lumotlar",
        360,
        "Xatni skanerlab, necha kech va qanday xona so'ralganligini toping.",
        "Read the hotel booking email and find the length of stay and the room type.",
        "Mehmonxona bron xatini o'qing va qolish muddati hamda xona turini toping.",
        ["ex-a2-travel-u2-l1-1"],
        "The guest wants a double room for two nights.",
        ["Identifies the number of nights", "Identifies the room type", "Uses only the email"],
        _exam_rubric([
            ("Understanding detail", "Tafsilotni tushunish",
             "Finds one detail with help.",
             "Finds both details.",
             "Finds both and explains the supporting phrase."),
            ("Text support", "Matn asosi",
             "Answers from memory.",
             "Points to the booking sentence.",
             "Explains how 'from 12 May to 14 May' proves two nights."),
            ("Reading strategy", "O'qish strategiyasi",
             "Reads slowly without focus.",
             "Scans for numbers and room words.",
             "Skims for purpose, then scans for details."),
        ]),
        {
            "ex-a2-travel-u2-l1-1": "The email says 'I would like to book a room for two nights'.",
        },
    ),
    _cefr_task(
        "cefr-lib-read-b1", "reading", "B1",
        "A job advert: requirements and documents",
        "Ish e'loni: talablar va hujjatlar",
        420,
        "E'lonni o'qing, asosiy va qo'shimcha talablarni farqlang.",
        "Read the job advertisement and identify an essential requirement and the required application documents.",
        "Ish e'lonini o'qib, asosiy talab va talab qilingan hujjatlarni aniqlang.",
        ["ex-b1-work-u1-l2-1"],
        "Good communication skills are essential and applicants send a CV with a cover letter.",
        ["Distinguishes essential from desirable", "Names the documents", "Supports the answer with a quote"],
        _exam_rubric([
            ("Understanding detail", "Tafsilotni tushunish",
             "Finds a general fact.",
             "Finds the essential requirement and documents.",
             "Explains the difference between essential and desirable."),
            ("Text support", "Matn asosi",
             "Uses outside knowledge.",
             "Quotes the relevant sentence.",
             "Tracks how the advert presents requirements and benefits."),
            ("Reading strategy", "O'qish strategiyasi",
             "Reads line by line with no plan.",
             "Scans for 'Essential' and 'Applicants'.",
             "Uses headings and key words to predict the layout."),
        ]),
        {
            "ex-b1-work-u1-l2-1": "'Essential requirements are good communication skills' gives the answer.",
        },
    ),
    _cefr_task(
        "cefr-lib-read-b2", "reading", "B2",
        "An opinion letter: writer's recommendation",
        "Fikr xati: muallif tavsiyasi",
        480,
        "Fikr va dalilni farqlab, muallifning tavsiyasini aniqlang.",
        "Read the letter about school uniforms and identify the writer's recommended compromise.",
        "Maktab formalari haqidagi xatni o'qib, muallif tavsiya qilgan murosani aniqlang.",
        ["ex-b2-opinions-u1-l2-2"],
        "The writer recommends allowing a simple uniform with comfortable alternatives.",
        ["Identifies the main view", "Separates opposing views", "Uses evidence from the text"],
        _exam_rubric([
            ("Understanding argument", "Fikrni tushunish",
             "Summarises the topic generally.",
             "Identifies the recommendation.",
             "Explains how opposing views lead to the compromise."),
            ("Text support", "Matn asosi",
             "Gives an unsupported opinion.",
             "Uses the recommendation sentence.",
             "Explains the function of 'In my view' and 'This compromise'."),
            ("Reading strategy", "O'qish strategiyasi",
             "Translates every sentence.",
             "Scans for opinion markers.",
             "Maps the argument structure before choosing an answer."),
        ]),
        {
            "ex-b2-opinions-u1-l2-2": "'schools should allow a choice' states the recommendation.",
        },
    ),
    _cefr_task(
        "cefr-lib-read-c1", "reading", "C1",
        "A report extract: argument structure",
        "Hisobot parchasi: fikr tuzilishi",
        600,
        "Asosiy xulosa, tan olish va qarshi fikrning vazifasini tahlil qiling.",
        "Read the report extract about the future of work and analyse its conclusion and concession.",
        "Ishning kelajagi haqidagi hisobot parchasini o'qib, xulosa va tan olish qismini tahlil qiling.",
        ["ex-c1-fluency-u1-l2-1", "ex-c1-fluency-u1-l2-2"],
        "The report concludes that retraining brings long-term benefits while acknowledging critics.",
        ["Identifies the conclusion", "Recognises the concession", "Tracks the rebuttal"],
        _exam_rubric([
            ("Critical understanding", "Tanqidiy tushunish",
             "Finds a surface detail only.",
             "Identifies conclusion and concession.",
             "Explains how concession and rebuttal build the conclusion."),
            ("Text support", "Matn asosi",
             "Uses a general impression.",
             "Quotes the concluding sentence.",
             "Refers to several discourse markers as evidence."),
            ("Reading strategy", "O'qish strategiyasi",
             "Reads linearly without a plan.",
             "Scans for discourse markers.",
             "Builds a rhetorical map of the whole argument."),
        ]),
        {
            "ex-c1-fluency-u1-l2-1": "The conclusion says investment in training produces long-term benefits.",
            "ex-c1-fluency-u1-l2-2": "The writer acknowledges an opposing view and then answers it.",
        },
    ),
    _cefr_task(
        "cefr-lib-listen-a1", "listening", "A1",
        "Personal details in a short introduction",
        "Qisqa tanishtiruvdagi shaxsiy ma'lumotlar",
        240,
        "Transkript asosida sintez qilingan nutqni tinglang. Ism, shahar va o'qish joyiga e'tibor bering.",
        "Listen to the short introduction and check where the speaker is from and where she studies.",
        "Qisqa tanishtiruvni tinglang va ma'ruzachining qayerdanligi hamda qayerda o'qishini aniqlang.",
        ["ex-a1-basic-grammar-u2-l2-1", "ex-a1-basic-grammar-u2-l2-2"],
        "The speaker is from Tashkent and studies at a language school.",
        ["Listens for place names", "Completes the exact word", "Checks against the transcript"],
        _exam_rubric([
            ("Listening accuracy", "Tinglash aniqligi",
             "Recognises one familiar word.",
             "Identifies both details.",
             "Identifies details and names the proving phrases."),
            ("Evidence from transcript", "Transkriptdagi dalil",
             "Guesses from context.",
             "Uses the matching line.",
             "Quotes the exact lines after checking."),
            ("Strategy use", "Strategiya qo'llash",
             "Tries to understand every word.",
             "Listens for key nouns.",
             "Predicts names and places before listening."),
        ]),
        {
            "ex-a1-basic-grammar-u2-l2-1": "'I am from Tashkent' confirms the statement.",
            "ex-a1-basic-grammar-u2-l2-2": "The missing word is 'language' in 'a language school'.",
        },
        AUDIO_NOTE_UZ,
    ),
    _cefr_task(
        "cefr-lib-listen-a2", "listening", "A2",
        "Following a recipe conversation",
        "Retsept suhbatini kuzatish",
        240,
        "Tartib va miqdor so'zlarini tinglab ajrating.",
        "Listen to the recipe conversation and identify the first step and the amount of flour.",
        "Retsept suhbatini tinglang va birinchi bosqich hamda un miqdorini aniqlang.",
        ["ex-a2-food-u2-l1-1", "ex-a2-food-u2-l1-2"],
        "Onions and oil go first; two cups of flour are added later.",
        ["Catches sequencing words", "Catches the number", "Keeps the steps in order"],
        _exam_rubric([
            ("Listening accuracy", "Tinglash aniqligi",
             "Understands one step.",
             "Understands both required details.",
             "Understands the full sequence and explains it."),
            ("Evidence from transcript", "Transkriptdagi dalil",
             "Relies on general knowledge.",
             "Uses 'First' and 'Then' as evidence.",
             "Explains the exact wording of both steps."),
            ("Strategy use", "Strategiya qo'llash",
             "Listens for isolated words.",
             "Notices sequencing signals.",
             "Predicts ingredients and verifies them."),
        ]),
        {
            "ex-a2-food-u2-l1-1": "The transcript says 'add two cups of flour'.",
            "ex-a2-food-u2-l1-2": "The first step is 'add the onions and a little oil'.",
        },
        AUDIO_NOTE_UZ,
    ),
    _cefr_task(
        "cefr-lib-listen-b1", "listening", "B1",
        "Hobbies conversation: frequency and attitude",
        "Hobbi suhbati: chastota va munosabat",
        300,
        "Chastota iboralari va ijobiy yoki salbiy munosabat ifodalarini ajrating.",
        "Listen to the conversation and find the swimming frequency and the man's attitude to cooking.",
        "Suhbatni tinglang va suzish chastotasi hamda erkakning ovqatga munosabatini aniqlang.",
        ["ex-b1-experience-u2-l1-1", "ex-b1-experience-u2-l1-2"],
        "She swims twice a week; the man does not enjoy cooking.",
        ["Identifies frequency", "Identifies attitude", "Checks the exact wording"],
        _exam_rubric([
            ("Listening accuracy", "Tinglash aniqligi",
             "Catches one explicit detail.",
             "Catches both details.",
             "Catches both and explains the negative wording."),
            ("Evidence from transcript", "Transkriptdagi dalil",
             "Uses a vague impression.",
             "Uses 'have never liked cooking' as evidence.",
             "Links each answer to a specific phrase."),
            ("Strategy use", "Strategiya qo'llash",
             "Translates while listening.",
             "Listens for frequency and attitude markers.",
             "Predicts possible answers before playback."),
        ]),
        {
            "ex-b1-experience-u2-l1-1": "'twice a week' is said at the start.",
            "ex-b1-experience-u2-l1-2": "'I have never liked cooking' makes the statement false.",
        },
        AUDIO_NOTE_UZ,
    ),
    _cefr_task(
        "cefr-lib-listen-b2", "listening", "B2",
        "A debate clip: main concern and position",
        "Bahs parchasi: asosiy tashvish va pozitsiya",
        360,
        "Asosiy g'oya va ikkinchi darajali tafsilotni farqlang. Ehtiyotkorlik ifodalariga e'tibor bering.",
        "Listen to the debate clip and identify the main concern and whether the proposal is rejected completely.",
        "Bahs parchasini tinglang va asosiy tashvishni hamda taklif butunlay rad etilganligini aniqlang.",
        ["ex-b2-opinions-u2-l2-1", "ex-b2-opinions-u2-l2-2"],
        "Cost is the main concern; the second speaker suggests testing the plan rather than rejecting it.",
        ["Identifies the main idea", "Does not overstate the position", "Uses hedging cues"],
        _exam_rubric([
            ("Listening accuracy", "Tinglash aniqligi",
             "Recognises the topic only.",
             "Identifies both the concern and the position.",
             "Explains the difference between criticism and rejection."),
            ("Evidence from transcript", "Transkriptdagi dalil",
             "Guesses from the title.",
             "Uses 'too expensive' and 'test it' as evidence.",
             "Explains how 'I am not saying...' signals a qualified view."),
            ("Strategy use", "Strategiya qo'llash",
             "Focuses on single words.",
             "Listens for discourse markers.",
             "Distinguishes main claim from supporting detail."),
        ]),
        {
            "ex-b2-opinions-u2-l2-1": "The clip opens with 'The proposal is too expensive'.",
            "ex-b2-opinions-u2-l2-2": "The speaker says 'we should test it before rejecting it completely'.",
        },
        AUDIO_NOTE_UZ,
    ),
    _cefr_task(
        "cefr-lib-listen-c1", "listening", "C1",
        "A negotiation: precise conditions",
        "Muzokara: aniq shartlar",
        360,
        "Shartli gaplarni tinglab, taklif va qo'shimcha shartni ajrating.",
        "Listen to the negotiation and identify the buyer's request and the missing noun in the agreement sentence.",
        "Muzokarani tinglang va xaridor talabi hamda kelishuv gapidagi yetishmayotgan so'zni aniqlang.",
        ["ex-c1-professional-u1-l1-1", "ex-c1-professional-u1-l1-2"],
        "The buyer wants a lower price; the agreement refers to signing the contract.",
        ["Tracks conditional offers", "Writes the exact noun", "Separates request from condition"],
        _exam_rubric([
            ("Listening accuracy", "Tinglash aniqligi",
             "Understands the general situation.",
             "Identifies request and missing noun.",
             "Identifies all terms and explains their relationship."),
            ("Evidence from transcript", "Transkriptdagi dalil",
             "Uses a rough summary.",
             "Uses the conditional sentence.",
             "Explains 'provided that' and 'Agreed' as signals."),
            ("Strategy use", "Strategiya qo'llash",
             "Listens word by word.",
             "Focuses on conditional structures.",
             "Notes each speaker's offer and checks the final summary."),
        ]),
        {
            "ex-c1-professional-u1-l1-1": "The buyer asks whether a better rate is possible.",
            "ex-c1-professional-u1-l1-2": "The exact phrase is 'we will sign the contract today'.",
        },
        AUDIO_NOTE_UZ,
    ),
])

CEFR_TASKS.extend([
    _cefr_task(
        "cefr-lib-write-a1", "writing", "A1",
        "Five sentences about my family",
        "Oilam haqida besh gap",
        600,
        "Oddiy gaplar yozing. Oila a'zolari soni va ikki kishining kasbini qo'shing.",
        "Write five simple sentences about your family: how many people there are and what two of them do.",
        "Oilangiz haqida besh oddiy gap yozing: necha kishi borligi va ikki kishining kasbi.",
        [],
        "There are four people in my family. My father is a driver. My mother is a nurse. My sister is a student. We live in Tashkent.",
        ["Uses 'There are...'", "Describes two people", "Uses correct He/She forms"],
        _exam_rubric([
            ("Task completion", "Vazifa bajarilishi",
             "Writes fewer than five sentences.",
             "Writes five relevant sentences.",
             "Writes five sentences and adds a personal closing detail."),
            ("Vocabulary and grammar", "Lug'at va grammatika",
             "Frequent errors confuse meaning.",
             "Uses basic family vocabulary accurately.",
             "Uses accurate forms with only minor slips."),
            ("Clarity", "Aniqlik",
             "Ideas are unclear.",
             "Each sentence is easy to understand.",
             "Writes with consistent punctuation and clear order."),
        ]),
        {},
    ),
    _cefr_task(
        "cefr-lib-write-b2", "writing", "B2",
        "An opinion paragraph about online learning",
        "Onlayn ta'lim haqida fikr parchasi",
        900,
        "Fikrni birinchi gapda ayting, ikki sabab keltiring va xulosa bilan tugating.",
        "Write a 120-word opinion paragraph about online learning with two reasons and a conclusion.",
        "Onlayn ta'lim haqida ikki sabab va xulosa bilan 120 so'zlik fikr parchasi yozing.",
        [],
        "In my view, online learning works best when it supports classroom teaching. One reason is that students can review lessons at their own pace. Moreover, recorded classes help people who miss a session. However, online study requires self-discipline. Therefore, schools should offer a balanced approach.",
        ["Clear opinion in the first sentence", "Two reasons", "Concluding sentence"],
        _exam_rubric([
            ("Task completion", "Vazifa bajarilishi",
             "Gives an opinion without reasons.",
             "Gives an opinion, two reasons and a conclusion.",
             "Develops each reason with a precise example."),
            ("Vocabulary and grammar", "Lug'at va grammatika",
             "Uses repetitive language with errors.",
             "Uses accurate opinion language and linkers.",
             "Uses precise linkers and varied structures."),
            ("Coherence", "Izchillik",
             "Sentences are disconnected.",
             "Paragraph follows a clear plan.",
             "Uses smooth progression and clear referencing."),
        ]),
        {},
    ),
    _cefr_task(
        "cefr-lib-write-c1", "writing", "C1",
        "A persuasive letter to the council",
        "Hokimiyatga ishontirish xati",
        1200,
        "Maqsadni birinchi gapda ayting, dalil keltiring va aniq talab bilan yakunlang.",
        "Write a persuasive letter asking the council to improve a local park. Include evidence and a specific request.",
        "Mahalliy bog'ni yaxshilashni so'rab hokimiyatga ishontirish xati yozing. Dalil va aniq talab qo'shing.",
        [],
        "Dear Sir/Madam, I am writing to urge the council to renew the equipment in our local park. The evidence indicates that safe play areas encourage children to exercise regularly. Last year two old machines were closed for repairs, leaving fewer options for families. A modest investment would benefit many residents. I would appreciate a response by the end of the month. Yours faithfully, Dilshod Rahimov",
        ["Purpose in the first sentence", "Evidence included", "Specific request at the end"],
        _exam_rubric([
            ("Task completion", "Vazifa bajarilishi",
             "States a request with little support.",
             "Includes purpose, evidence and a specific request.",
             "Presents a fully persuasive case with a realistic recommendation."),
            ("Vocabulary and grammar", "Lug'at va grammatika",
             "Uses informal or inaccurate wording.",
             "Uses formal, accurate language.",
             "Uses precise hedging and persuasive vocabulary."),
            ("Coherence", "Izchillik",
             "Points are listed without order.",
             "Clear progression from problem to evidence to request.",
             "Uses sophisticated referencing and paragraph control."),
        ]),
        {},
    ),
    _cefr_task(
        "cefr-lib-speak-a2", "speaking", "A2",
        "Asking for directions politely",
        "Xushmuomalalik bilan yo'l so'rash",
        180,
        "Xushmuomala boshlash, aniq savol va minnatdorchilik ishlating.",
        "Ask for directions to the nearest station and thank the speaker.",
        "Eng yaqin stansiyaga yo'l so'rab, so'zlovchiga rahmat ayting.",
        [],
        "Excuse me, how can I get to the station? Is it far from here? Thank you for your help.",
        ["Polite opening", "Clear question", "Thanks the speaker"],
        _exam_rubric([
            ("Task completion", "Vazifa bajarilishi",
             "Asks one unclear question.",
             "Asks clearly and thanks the speaker.",
             "Adds a relevant follow-up question."),
            ("Vocabulary and grammar", "Lug'at va grammatika",
             "Uses memorised fragments with errors.",
             "Uses accurate directional language.",
             "Uses natural phrasing and correct question forms."),
            ("Pronunciation", "Talaffuz",
             "Speech is often unclear.",
             "Clear enough to be understood.",
             "Clear stress and rising intonation in questions."),
        ]),
        {},
    ),
    _cefr_task(
        "cefr-lib-speak-b1", "speaking", "B1",
        "Talking about an experience",
        "Tajriba haqida gapirish",
        240,
        "Present Perfect bilan boshlang va Past Simple bilan ikki tafsilot qo'shing.",
        "Describe one experience you have had and add two details with Past Simple.",
        "Boshdan kechirgan tajribangizni ayting va o'tgan zamonda ikki tafsilot qo'shing.",
        [],
        "I have visited Istanbul twice. I went there last year with my sister and we stayed for five days. We walked along the Bosphorus and tried local food.",
        ["Present Perfect introduction", "Past Simple details", "Speaks for at least 30 seconds"],
        _exam_rubric([
            ("Task completion", "Vazifa bajarilishi",
             "Gives only a short statement.",
             "Introduces an experience and gives details.",
             "Develops the story with a personal reflection."),
            ("Vocabulary and grammar", "Lug'at va grammatika",
             "Confuses the two past tenses.",
             "Uses both tenses accurately.",
             "Uses a range of accurate structures and time expressions."),
            ("Pronunciation", "Talaffuz",
             "Frequent pauses and unclear words.",
             "Speech is generally clear.",
             "Uses clear chunking and sentence stress."),
        ]),
        {},
    ),
    _cefr_task(
        "cefr-lib-speak-c1", "speaking", "C1",
        "A short professional presentation",
        "Qisqa kasbiy taqdimot",
        300,
        "Rejani e'lon qiling, ikki nuqta keltiring va xulosa bilan tugating.",
        "Deliver a one-minute presentation with an outline, two points and a conclusion.",
        "Reja, ikki nuqta va xulosa bilan bir daqiqaliq taqdimot bering.",
        [],
        "Today I will outline two results. First, costs fell by ten percent. Second, delivery time improved by three days. To summarise, the project is on schedule and the next step is to review customer feedback.",
        ["Announces the structure", "Presents two points", "Ends with a summary"],
        _exam_rubric([
            ("Task completion", "Vazifa bajarilishi",
             "Misses the outline or conclusion.",
             "Includes outline, two points and conclusion.",
             "Adds a clear recommendation in the conclusion."),
            ("Vocabulary and grammar", "Lug'at va grammatika",
             "Uses informal or vague language.",
             "Uses precise professional vocabulary.",
             "Uses advanced structures with controlled accuracy."),
            ("Pronunciation", "Talaffuz",
             "Unclear delivery interrupts meaning.",
             "Clear delivery with appropriate pauses.",
             "Confident stress, intonation and signposting."),
        ]),
        {},
    ),
])

# ---------------------------------------------------------------------------
# Writing laboratory
# ---------------------------------------------------------------------------

WRITING_LAB.extend([
    _writing_lab(
        "wl-01", "A1", "paragraph",
        "Write five sentences about your family.",
        "Oilangiz haqida besh gap yozing.",
        [("family", "oila", "There are four people in my family."),
         ("father", "ota", "My father is a driver."),
         ("mother", "ona", "My mother is a nurse."),
         ("sister", "singil", "My sister is a student."),
         ("together", "birgalikda", "We spend time together on Sundays.")],
        [("Opening", "Boshlanish", "There are ... people in my family."),
         ("Details", "Tafsilotlar", "Describe two people with He/She is ..."),
         ("Closing", "Xulosa", "Add one sentence about what you do together.")],
        "There are four people in my family. My father is a driver. My mother is a nurse. My sister is a student. We have dinner together every evening.",
        [("Content", "Mazmun", "Fewer than five sentences.", "Five relevant sentences.", "Five sentences plus a personal detail."),
         ("Grammar", "Grammatika", "Many He/She errors.", "Mostly correct forms.", "Accurate forms throughout."),
         ("Vocabulary", "Lug'at", "Very limited words.", "Clear family vocabulary.", "Natural, precise word choices."),
         ("Mechanics", "Yozish qoidalari", "Frequent punctuation errors.", "Mostly correct punctuation.", "Consistent capitals and full stops.")],
        [("Complete: There ___ four people in my family.", "To'ldiring: There ___ four people in my family.", "are", "Ko'plik uchun 'there are' ishlatiladi."),
         ("Complete: My father ___ a driver.", "To'ldiring: My father ___ a driver.", "is", "Uchinchi shaxs birlikda 'is' kerak."),
         ("Correct: My mother work in a hospital.", "Tuzating: My mother work in a hospital.", "My mother works in a hospital.", "She bilan fe'lga -s qo'shiladi.")],
        "A1: short, simple sentences with familiar words and clear meaning.",
    ),
    _writing_lab(
        "wl-02", "A1", "paragraph",
        "Write a short note about your daily routine.",
        "Kundalik tartibingiz haqida qisqa xabar yozing.",
        [("routine", "tartib", "This is my daily routine."),
         ("get up", "turmoq", "I get up at six."),
         ("breakfast", "nonushta", "I have breakfast at seven."),
         ("homework", "uy vazifasi", "I do my homework in the afternoon."),
         ("o'clock", "soat", "I go to bed at ten o'clock.")],
        [("Time opening", "Vaqt bilan boshlash", "Start with the first action of the day."),
         ("Sequence", "Tartib", "Use then, after that and time expressions."),
         ("Ending", "Yakun", "Finish with an evening action.")],
        "I get up at six o'clock. Then I have breakfast at seven. After that I go to school at eight. I do my homework in the afternoon. I go to bed at ten.",
        [("Content", "Mazmun", "Few routine actions.", "Four or more actions in order.", "A complete day with clear times."),
         ("Grammar", "Grammatika", "Tense errors confuse meaning.", "Present simple mostly accurate.", "Accurate present simple with time phrases."),
         ("Vocabulary", "Lug'at", "Repeats basic verbs.", "Uses routine vocabulary.", "Uses natural time expressions."),
         ("Coherence", "Izchillik", "Actions are unordered.", "Clear chronological order.", "Smooth sequencing with linkers.")],
        [("Complete: I ___ up at six.", "To'ldiring: I ___ up at six.", "get", "I bilan asosiy fe'l shakli ishlatiladi."),
         ("Choose: I go to school ___ eight.", "Tanlang: I go to school ___ eight.", "at", "Aniq soat bilan 'at' ishlatiladi."),
         ("Correct: Then I goes home.", "Tuzating: Then I goes home.", "Then I go home.", "I bilan fe'lga -s qo'shilmaydi.")],
        "A1: simple chronological notes with times and familiar verbs.",
    ),
    _writing_lab(
        "wl-03", "A2", "email",
        "Write a short email to a hotel asking about a room.",
        "Xona haqida so'rab mehmonxonaga qisqa xat yozing.",
        [("booking", "bron", "I would like to book a room."),
         ("nights", "kechalar", "I need a room for two nights."),
         ("breakfast", "nashto", "Is breakfast included?"),
         ("station", "stansiya", "Is there a station near the hotel?"),
         ("confirmation", "tasdiq", "Could you send a confirmation?")],
        [("Greeting", "Salomlashish", "Use Dear Sir/Madam for a formal email."),
         ("Purpose and questions", "Maqsad va savollar", "State the booking and ask two questions."),
         ("Closing", "Yakun", "Thank the reader and use Yours faithfully.")],
        "Dear Sir/Madam, I would like to book a room for two nights from 12 May. Is breakfast included in the price? Also, is there a train station near the hotel? Could you send the confirmation by email? Thank you for your help. Yours faithfully, Aziz Karimov",
        [("Content", "Mazmun", "Missing the booking details.", "Purpose and two questions included.", "All details plus a polite closing."),
         ("Register", "Uslub", "Too informal.", "Appropriate formal email.", "Consistently polite and formal."),
         ("Grammar", "Grammatika", "Question forms unclear.", "Accurate indirect questions.", "Accurate and varied question forms."),
         ("Layout", "Tuzilma", "No greeting or closing.", "Greeting and closing present.", "Clear paragraphing and signature.")],
        [("Complete: I would like ___ book a room.", "To'ldiring: I would like ___ book a room.", "to", "'would like to' + asosiy fe'l."),
         ("Choose: ___ breakfast included?", "Tanlang: ___ breakfast included?", "Is", "Savol shaklida 'Is' boshlovchi bo'ladi."),
         ("Correct: Could you sends the confirmation?", "Tuzating: Could you sends the confirmation?", "Could you send the confirmation?", "Modal dan keyin asosiy fe'l keladi.")],
        "A2: short, polite emails with clear purpose and simple questions.",
    ),
    _writing_lab(
        "wl-04", "A2", "paragraph",
        "Write six sentences about your last weekend.",
        "O'tgan dam olish kunlaringiz haqida olti gap yozing.",
        [("weekend", "dam olish kunlari", "Last weekend was busy."),
         ("visited", "tashrif buyurdim", "I visited my grandparents."),
         ("market", "bozor", "We went to the market."),
         ("evening", "oqshom", "In the evening I watched a film."),
         ("tired", "charchagan", "I was tired but happy.")],
        [("Opening", "Boshlanish", "Say when the events happened."),
         ("Actions", "Harakatlar", "Use past verbs in chronological order."),
         ("Reflection", "Munosabat", "End with a feeling or short comment.")],
        "Last Saturday I visited my grandparents. We had lunch together. In the afternoon I went to the park. On Sunday I studied English and watched a film. I was tired but happy in the evening.",
        [("Content", "Mazmun", "Fewer than six sentences.", "Six relevant sentences.", "Six sentences with a personal reflection."),
         ("Grammar", "Grammatika", "Many present tense errors.", "Past verbs mostly accurate.", "Accurate past tense and time expressions."),
         ("Vocabulary", "Lug'at", "Very limited word choice.", "Clear everyday vocabulary.", "Precise details and natural phrasing."),
         ("Coherence", "Izchillik", "Random order of events.", "Clear time order.", "Smooth sequence with time linkers.")],
        [("Complete: Yesterday I ___ to the park.", "To'ldiring: Yesterday I ___ to the park.", "went", "Aniq o'tgan vaqt bilan o'tgan zamon kerak."),
         ("Choose: We ___ lunch together.", "Tanlang: We ___ lunch together.", "had", "have ning o'tgan shakli 'had'."),
         ("Correct: I didn't went to school.", "Tuzating: I didn't went to school.", "I didn't go to school.", "didn't dan keyin asosiy fe'l keladi.")],
        "A2: connected past-tense narratives with clear time markers.",
    ),
    _writing_lab(
        "wl-05", "A2", "report",
        "Write a short price report from a local market.",
        "Mahalliy bozordan narxlar haqida qisqa hisobot yozing.",
        [("price", "narx", "The price of milk is two dollars."),
         ("compare", "solishtirmoq", "I compared three shops."),
         ("cheapest", "eng arzon", "The market is the cheapest."),
         ("quality", "sifat", "The quality is good."),
         ("total", "jami", "The total is eighteen dollars.")],
        [("Introduction", "Kirish", "Say what you compared."),
         ("Findings", "Natijalar", "List at least three prices with comparatives."),
         ("Conclusion", "Xulosa", "State the best value and the total.")],
        "I compared prices in three shops. Milk costs two dollars in the market and three dollars in the corner shop. Bread is cheaper in the market too. The quality of the bread is good. The total for five items is eighteen dollars.",
        [("Content", "Mazmun", "Few prices given.", "Three prices and a conclusion.", "Clear comparison and a justified recommendation."),
         ("Grammar", "Grammatika", "Comparative errors.", "Mostly correct comparatives.", "Accurate comparatives and superlatives."),
         ("Vocabulary", "Lug'at", "Repeats 'price'.", "Uses shopping vocabulary.", "Uses precise quantity and value words."),
         ("Structure", "Tuzilma", "No clear sections.", "Introduction, findings and conclusion.", "Clear report format with a summary.")],
        [("Complete: This bread is ___ than that one.", "To'ldiring: This bread is ___ than that one.", "cheaper", "Qisqa sifatlovchiga -er qo'shiladi."),
         ("Choose: It is ___ shop in town.", "Tanlang: It is ___ shop in town.", "the cheapest", "Eng yuqori daraja 'the cheapest'."),
         ("Correct: The total are eighteen dollars.", "Tuzating: The total are eighteen dollars.", "The total is eighteen dollars.", "'Total' birlik ot, shuning uchun 'is'.")],
        "A2: simple factual reports with comparisons and a clear conclusion.",
    ),
    _writing_lab(
        "wl-06", "B1", "email",
        "Write a formal email asking about a training course.",
        "O'quv kursi haqida ma'lumot so'rab rasmiy xat yozing.",
        [("course", "kurs", "I am writing to ask about the course."),
         ("dates", "sanalar", "Could you send the dates?"),
         ("fee", "to'lov", "What is the total fee?"),
         ("certificate", "sertifikat", "Is a certificate included?"),
         ("materials", "materiallar", "Are the materials provided?")],
        [("Purpose", "Maqsad", "Open with 'I am writing to ask about...'."),
         ("Questions", "Savollar", "Ask at least three polite questions."),
         ("Closing", "Yakun", "Use 'Yours faithfully' with a full name.")],
        "Dear Sir/Madam, I am writing to ask about the training course in September. Could you please send the dates, the total fee and information about the certificate? I would also like to know whether materials are provided. Thank you for your help. Yours faithfully, Aziz Karimov",
        [("Content", "Mazmun", "Fewer than three questions.", "Purpose and three questions.", "All details with a polite closing request."),
         ("Register", "Uslub", "Informal greeting.", "Formal greeting and closing.", "Consistently formal and polite."),
         ("Grammar", "Grammatika", "Indirect questions inaccurate.", "Mostly correct question forms.", "Accurate indirect and polite questions."),
         ("Clarity", "Aniqlik", "Unclear purpose.", "Purpose stated in sentence one.", "Purpose and requests easy to scan.")],
        [("Complete: I am writing ___ ask about the course.", "To'ldiring: I am writing ___ ask about the course.", "to", "Maqsadni 'to + fe'l' bilan ifodalaymiz."),
         ("Correct: Please send informations.", "Tuzating: Please send informations.", "Please send information.", "'Information' sanalmaydigan ot."),
         ("Choose: ___ you please send the dates?", "Tanlang: ___ you please send the dates?", "Could", "Xushmuomala so'rov uchun 'Could you please'.")],
        "B1: clear formal emails with indirect questions and polite requests.",
    ),
])

WRITING_LAB.extend([
    _writing_lab(
        "wl-07", "B1", "essay",
        "Write an opinion essay about homework.",
        "Uy vazifasi haqida fikr inshosi yozing.",
        [("opinion", "fikr", "In my view, homework is useful."),
         ("practice", "mashq", "It gives students extra practice."),
         ("balance", "muvozanat", "A balanced approach works best."),
         ("however", "biroq", "However, too much homework is tiring."),
         ("therefore", "shuning uchun", "Therefore, teachers should set short tasks.")],
        [("Thesis", "Tezis", "State your opinion in the first paragraph."),
         ("Body", "Asosiy qism", "Give two reasons with examples."),
         ("Conclusion", "Xulosa", "Restate your view with a recommendation.")],
        "In my view, homework is useful when it is short and focused. It gives students extra practice, and it helps parents see what their children are learning. However, too much homework leaves no time for reading or rest. Therefore, teachers should set brief tasks that review the lesson rather than long exercises. This balance supports learning without exhausting students.",
        [("Content", "Mazmun", "Opinion without support.", "Opinion with two reasons.", "Opinion, reasons, example and recommendation."),
         ("Coherence", "Izchillik", "Ideas are disconnected.", "Clear paragraph structure.", "Logical progression with precise linkers."),
         ("Vocabulary", "Lug'at", "Repetitive wording.", "Accurate opinion vocabulary.", "Precise, topic-specific vocabulary."),
         ("Grammar", "Grammatika", "Frequent errors.", "Mostly accurate complex sentences.", "Accurate range of structures.")],
        [("Complete: In my ___, homework is useful.", "To'ldiring: In my ___, homework is useful.", "view", "Fikr iborasi 'In my view'."),
         ("Choose: ___, too much homework is tiring.", "Tanlang: ___, too much homework is tiring.", "However", "Qarama-qarshi fikr uchun 'However'."),
         ("Correct: Students needs short tasks.", "Tuzating: Students needs short tasks.", "Students need short tasks.", "Ko'plik sub'ekt bilan 'need'.")],
        "B1: opinion essays with a clear thesis, reasons and a conclusion.",
    ),
    _writing_lab(
        "wl-08", "B2", "task1",
        "Write a formal letter to a local newspaper about public transport.",
        "Jamoat transporti haqida mahalliy gazetaga rasmiy xat yozing.",
        [("congestion", "tirbandlik", "Congestion is a serious problem."),
         ("service", "xizmat", "The bus service is slow."),
         ("solution", "yechim", "More cars are not the solution."),
         ("investment", "sarmoya", "The city should invest in bus lanes."),
         ("passengers", "yo'lovchilar", "Thousands of passengers would benefit.")],
        [("Reference", "Haqoroq", "Refer to the recent article."),
         ("Argument", "Dalil", "Agree partly, then explain your solution."),
         ("Recommendation", "Tavsiya", "End with practical measures.")],
        "Dear Sir/Madam, I am writing to comment on the recent article about city buses. I agree that the service is slow, but adding more roads is not the answer. The city should create dedicated bus lanes and publish a reliable timetable. In addition, employers could allow staff to work from home twice a week. These measures would help thousands of passengers without expensive construction. Yours faithfully, Laylo Azizova",
        [("Content", "Mazmun", "No clear position.", "Position and one solution.", "Balanced argument with two practical measures."),
         ("Register", "Uslub", "Informal tone.", "Formal letter conventions.", "Consistently formal and persuasive."),
         ("Coherence", "Izchillik", "Ideas are scattered.", "Clear letter structure.", "Smooth progression with precise linkers."),
         ("Vocabulary", "Lug'at", "Simple transport words.", "Accurate topic vocabulary.", "Precise collocations such as 'dedicated bus lanes'.")],
        [("Complete: I am writing ___ comment on the article.", "To'ldiring: I am writing ___ comment on the article.", "to", "Maqsad ifodasi 'to + fe'l'."),
         ("Correct: The city should invests in buses.", "Tuzating: The city should invests in buses.", "The city should invest in buses.", "Modal dan keyin asosiy fe'l."),
         ("Choose: ___ addition, employers could help.", "Tanlang: ___ addition, employers could help.", "In", "Qo'shimcha fikr uchun 'In addition'.")],
        "B2: formal letters that refer to an issue, argue a view and recommend action.",
    ),
    _writing_lab(
        "wl-09", "B2", "task2",
        "Write an essay about reducing city traffic.",
        "Shahar tirbandligini kamaytirish haqida insho yozing.",
        [("traffic", "tirbandlik", "Traffic is increasing in many cities."),
         ("commuters", "yo'lovchilar", "Commuters need reliable options."),
         ("public transport", "jamoat transporti", "Public transport must be affordable."),
         ("remote work", "masofaviy ish", "Remote work reduces journeys."),
         ("sustainable", "barqaror", "This is a sustainable solution.")],
        [("Position", "Pozitsiya", "State clearly whether you agree that roads are the best answer."),
         ("Arguments", "Dalillar", "Explain why roads alone fail and offer alternatives."),
         ("Conclusion", "Xulosa", "Give a final recommendation.")],
        "Traffic is increasing in many cities, and building more roads is often suggested as the answer. In my view, this only helps for a short time because wider roads encourage more driving. Better buses, safe cycle lanes and reliable timetables give commuters a real alternative. In addition, remote work can remove several journeys each week. Therefore, cities should invest in public transport and flexible working rather than rely on new roads alone.",
        [("Content", "Mazmun", "Gives an unsupported opinion.", "Clear position with reasons.", "Fully developed argument with alternatives."),
         ("Coherence", "Izchillik", "No paragraph plan.", "Clear argument structure.", "Logical progression and precise referencing."),
         ("Vocabulary", "Lug'at", "Repeats 'traffic'.", "Accurate transport vocabulary.", "Precise, topic-specific collocations."),
         ("Grammar", "Grammatika", "Errors confuse meaning.", "Mostly accurate complex sentences.", "Accurate and varied advanced structures.")],
        [("Complete: Building roads ___ not solve the problem.", "To'ldiring: Building roads ___ not solve the problem.", "will", "Kelajak bashorati uchun 'will'."),
         ("Correct: Commuters needs reliable buses.", "Tuzating: Commuters needs reliable buses.", "Commuters need reliable buses.", "Ko'plik sub'ektga 'need'."),
         ("Choose: ___ , roads alone are not enough.", "Tanlang: ___ , roads alone are not enough.", "Therefore", "Xulosa uchun 'Therefore' mos.")],
        "B2: discursive essays with clear position, developed arguments and conclusion.",
    ),
    _writing_lab(
        "wl-10", "B2", "report",
        "Write a short report about library facilities.",
        "Kutubxona imkoniyatlari haqida qisqa hisobot yozing.",
        [("facilities", "imkoniyatlar", "The library has useful facilities."),
         ("borrow", "qarz olmoq", "Members can borrow five books."),
         ("computer room", "kompyuter xonasi", "There are three computer rooms."),
         ("reading club", "o'qish klubi", "A reading club meets on Tuesdays."),
         ("recommendation", "tavsiya", "I recommend more evening hours.")],
        [("Introduction", "Kirish", "State the purpose of the report."),
         ("Findings", "Natijalar", "List the main facilities with facts."),
         ("Recommendation", "Tavsiya", "End with one practical improvement.")],
        "This report describes the facilities of the city library. The library has books, newspapers and three computer rooms. Members can borrow up to five books for two weeks. A reading club meets every Tuesday evening. I recommend extending the opening hours on Fridays so that students can study after school.",
        [("Content", "Mazmun", "Few facts included.", "Main facilities listed.", "Clear facts plus a justified recommendation."),
         ("Structure", "Tuzilma", "No report format.", "Introduction, findings, recommendation.", "Clear headings and professional tone."),
         ("Vocabulary", "Lug'at", "Limited vocabulary.", "Accurate facility vocabulary.", "Precise factual vocabulary."),
         ("Grammar", "Grammatika", "Frequent errors.", "Mostly accurate structures.", "Accurate passive and modal forms.")],
        [("Complete: Members can ___ five books.", "To'ldiring: Members can ___ five books.", "borrow", "Modal dan keyin asosiy fe'l."),
         ("Choose: There ___ three computer rooms.", "Tanlang: There ___ three computer rooms.", "are", "Ko'plik uchun 'there are'."),
         ("Correct: I recommend to extend the hours.", "Tuzating: I recommend to extend the hours.", "I recommend extending the hours.", "'Recommend' dan keyin gerund keladi.")],
        "B2: factual reports with findings and a clear recommendation.",
    ),
    _writing_lab(
        "wl-11", "C1", "essay",
        "Write an essay on the value of lifelong learning.",
        "Umrbod ta'limning qadri haqida insho yozing.",
        [("employability", "ishga yaroqlilik", "Training improves employability."),
         ("concession", "tan olish", "Admittedly, studying is demanding."),
         ("evidence", "dalil", "The evidence suggests long-term benefits."),
         ("adapt", "moslashmoq", "Workers must adapt to new tools."),
         ("investment", "sarmoya", "Public investment supports courses.")],
        [("Thesis", "Tezis", "Present a clear, nuanced claim."),
         ("Development", "Rivojlantirish", "Concede a counter-argument, then rebut it."),
         ("Conclusion", "Xulosa", "Recommend a balanced shared responsibility.")],
        "Lifelong learning is no longer an optional extra; it is a practical necessity. Admittedly, studying alongside work requires time and discipline. Nevertheless, the evidence suggests that regular training improves confidence and employability. Employers benefit because staff adapt more easily to new tools. Governments should therefore support affordable courses. In contrast, policies that protect outdated roles leave workers unprepared. The most effective approach combines personal responsibility with public investment.",
        [("Content", "Mazmun", "Simple claim without nuance.", "Clear thesis with a concession.", "Nuanced argument with rebuttal and recommendation."),
         ("Coherence", "Izchillik", "Weak paragraph links.", "Clear progression of ideas.", "Sophisticated referencing and paragraph control."),
         ("Vocabulary", "Lug'at", "General vocabulary.", "Accurate abstract vocabulary.", "Precise, register-appropriate collocations."),
         ("Grammar", "Grammatika", "Frequent basic errors.", "Accurate complex structures.", "Wide range of accurate advanced structures.")],
        [("Complete: ___ the cost, we decided to invest.", "To'ldiring: ___ the cost, we decided to invest.", "Despite", "'Despite' dan keyin 'of' kerak emas."),
         ("Choose: It could be ___ that training helps.", "Tanlang: It could be ___ that training helps.", "argued", "Ehtiyotkor fikr uchun 'It could be argued'."),
         ("Correct: Despite of the cost, we invested.", "Tuzating: Despite of the cost, we invested.", "Despite the cost, we invested.", "'Despite' oldidan yoki keyinidan 'of' ishlatilmaydi.")],
        "C1: nuanced essays with concessions, hedging and precise vocabulary.",
    ),
    _writing_lab(
        "wl-12", "C1", "task2",
        "Write an essay about technology and professional work.",
        "Texnologiya va kasbiy ish haqida insho yozing.",
        [("automation", "avtomatlashtirish", "Automation changes routine tasks."),
         ("retraining", "qayta o'qitish", "Retraining improves flexibility."),
         ("productivity", "mahsuldorlik", "Productivity can rise sharply."),
         ("critics", "tanqidchilar", "Critics warn about job losses."),
         ("policy", "siyosat", "A sensible policy supports transitions.")],
        [("Framing", "Doiraga olish", "Introduce the debate without overstating it."),
         ("Analysis", "Tahlil", "Weigh benefits against risks with evidence."),
         ("Conclusion", "Xulosa", "Propose a balanced policy response.")],
        "Automation is often presented as a threat to professional work, but the evidence is more balanced. It may remove routine tasks, while creating demand for people who can interpret data and manage tools. Critics are right to warn that the transition is difficult for some workers. However, companies that invest in retraining tend to report higher productivity and greater loyalty. A sensible policy would combine affordable courses with support during transitions, rather than protecting outdated roles indefinitely.",
        [("Content", "Mazmun", "One-sided argument.", "Balanced view with evidence.", "Fully developed analysis and policy recommendation."),
         ("Coherence", "Izchillik", "Weak logical links.", "Clear argument structure.", "Sophisticated progression and referencing."),
         ("Vocabulary", "Lug'at", "Generic wording.", "Accurate topic vocabulary.", "Precise abstract and professional vocabulary."),
         ("Grammar", "Grammatika", "Errors impede clarity.", "Mostly accurate complex sentences.", "Accurate hedging and varied advanced structures.")],
        [("Complete: Critics are right ___ warn about job losses.", "To'ldiring: Critics are right ___ warn about job losses.", "to", "'Right to + fe'l' tuzilmasi."),
         ("Choose: Productivity ___ rise sharply.", "Tanlang: Productivity ___ rise sharply.", "can", "Imkoniyat uchun modal 'can'."),
         ("Correct: The evidence are balanced.", "Tuzating: The evidence are balanced.", "The evidence is balanced.", "'Evidence' sanalmaydigan ot, 'is' kerak.")],
        "C1: advanced discursive writing with hedging and balanced analysis.",
    ),
])

# ---------------------------------------------------------------------------
# Speaking laboratory
# ---------------------------------------------------------------------------

SPEAKING_LAB.extend([
    _speaking_lab(
        "sl-01", "A1", "Part 1",
        "Introduce yourself: name, country and one interest.",
        "O'zingizni tanishtiring: ism, mamlakat va bitta qiziqish.",
        "Hi, I am Anvar and I am from Uzbekistan. I study English and I like football.",
        "Har bir gapni to'liq tugating; 'Anvar' va 'Uzbekistan' so'zlaridagi urg'uga e'tibor bering.",
        ["What is your name?", "Where are you from?", "What do you like doing?"],
        ["I said my name", "I said my country", "I added one interest"],
    ),
    _speaking_lab(
        "sl-02", "A1", "Part 1",
        "Describe your family in four sentences.",
        "Oilangizni to'rt gap bilan tasvirlang.",
        "There are four people in my family. My father works in a bank. My mother is a teacher. I have one sister.",
        "'There are' ni bir nafasda ayting; 'father' va 'mother' dagi /ð/ tovushini aniq talaffuz qiling.",
        ["How many people are in your family?", "What does your father do?", "Do you have any brothers or sisters?"],
        ["I gave the family size", "I described two people", "My He/She forms were correct"],
    ),
    _speaking_lab(
        "sl-03", "A2", "Part 1",
        "Talk about your morning routine.",
        "Ertalabki tartibingiz haqida gapiring.",
        "I usually get up at six. I have breakfast at seven and then I go to school at eight.",
        "Vaqt iboralarida urg'ini 'SIX', 'SEVEN', 'EIGHT' ga qo'ying; gaplar orasida qisqa pauza qiling.",
        ["What time do you get up?", "What do you have for breakfast?", "How do you go to school?"],
        ["I used present simple", "I included times", "My pronunciation was clear"],
    ),
    _speaking_lab(
        "sl-04", "A2", "Part 2",
        "Describe three things you did yesterday.",
        "Kecha qilgan uch ishingizni tasvirlang.",
        "Yesterday I got up at seven, went to the market and visited my grandmother in the evening.",
        "O'tgan fe'llarning oxiridagi -ed tovushini ajrating: 'visited' uch bo'g'in bilan aytiladi.",
        ["Where did you go first?", "Who did you visit?", "What time did you finish?"],
        ["I used past tense verbs", "I gave three actions", "I used a time expression"],
    ),
    _speaking_lab(
        "sl-05", "A2", "General",
        "Ask for directions to the nearest station.",
        "Eng yaqin stansiyaga yo'l so'rang.",
        "Excuse me, how can I get to the station? Is it far from here? Thank you for your help.",
        "Savol oxirida ohangni biroz ko'taring; 'Excuse me' iborasini tabiiy, xushmuomala ohangda ayting.",
        ["Is the station far?", "Which street should I take?", "Can I walk there?"],
        ["I used a polite opening", "My question was clear", "I thanked the speaker"],
    ),
    _speaking_lab(
        "sl-06", "B1", "Part 1",
        "Talk about an experience you would like to try.",
        "Sinab ko'rishni xohlagan tajribangiz haqida gapiring.",
        "I have never flown in a hot air balloon, but I would love to try it. I think the views would be amazing.",
        "'have never' ni bog'lab ayting; 'would love' dagi 'would' qisqa, ammo aniq eshitilishi kerak.",
        ["Why would you like to try it?", "When would you do it?", "Who would you go with?"],
        ["I used Present Perfect", "I gave a reason", "I spoke for about 30 seconds"],
    ),
    _speaking_lab(
        "sl-07", "B1", "Part 2",
        "Describe a place you visited recently.",
        "Yaqinda tashrif buyurgan joyingizni tasvirlang.",
        "Last month I visited a museum near my home. It had old photographs and a short audio guide. I spent two hours there and learned a lot about the city.",
        "Joy nomlaridagi urg'ini oldindan rejalashtiring; uzun gaplarni qisqa guruhlarga bo'lib ayting.",
        ["What did you see there?", "How long did you stay?", "Would you go again?"],
        ["I named the place", "I gave two details", "I used past tense accurately"],
    ),
    _speaking_lab(
        "sl-08", "B1", "Part 3",
        "Give your opinion about homework with two reasons.",
        "Uy vazifasi haqida ikki sabab bilan fikr bildiring.",
        "In my view, homework is useful if it is short. It gives students extra practice, and it helps parents see what children are learning. However, too much homework leaves no time for reading.",
        "'In my view' dan keyin qisqa pauza qiling; 'However' bilan ohang o'zgarishini ko'rsating.",
        ["Is all homework useful?", "How much homework is reasonable?", "Should teachers mark every task?"],
        ["I stated an opinion", "I gave two reasons", "I added a balanced comment"],
    ),
    _speaking_lab(
        "sl-09", "B2", "Part 2",
        "Talk for one minute about a person who helped you.",
        "Sizga yordam bergan odam haqida bir daqiqa gapiring.",
        "I would like to talk about my aunt. She helped me prepare for my first English exam. Every evening she listened to me read and corrected my pronunciation patiently. Thanks to her, I became much more confident.",
        "Hikoyani uch qismga bo'ling: kim, nima qildi, natija. 'Patiently' so'zidagi urg'inchi bo'g'inni aniq ayting.",
        ["What exactly did she do?", "How long did she help you?", "How did you feel afterwards?"],
        ["I named the person", "I explained the action", "I mentioned the result"],
    ),
    _speaking_lab(
        "sl-10", "B2", "Part 3",
        "Agree politely, then add a different point.",
        "Xushmuomala rozilashing, keyin boshqa fikr qo'shing.",
        "I agree that the plan is useful. I see your point, but we should also consider the cost.",
        "'I see your point, but' iborasida 'but' oldidan kichik pauza va yumshoq ohang ishlating.",
        ["What cost concerns you?", "What would you change in the plan?", "Do you agree with the whole idea?"],
        ["I used an agreement phrase", "I disagreed politely", "I added a new idea"],
    ),
    _speaking_lab(
        "sl-11", "C1", "Part 3",
        "Respond to a formal question with a hedged opinion.",
        "Rasmiy savolga ehtiyotkor fikr bilan javob bering.",
        "It could be argued that the policy is effective, although the long-term results are not yet clear. I would not go so far as to say it has failed.",
        "Hedging iboralarini ('could', 'may', 'although') tekis ohangda ayting; yakuniy fikrda urg'ini 'not' ga qo'ying.",
        ["What evidence supports your view?", "How long should we wait?", "Would you recommend changing the policy?"],
        ["I used hedging language", "I gave a balanced view", "I kept a formal tone"],
    ),
    _speaking_lab(
        "sl-12", "C1", "General",
        "Deliver a one-minute professional presentation.",
        "Bir daqiqaliq kasbiy taqdimot bering.",
        "Today I will outline two results. First, costs fell by ten percent. Second, delivery time improved by three days. To summarise, the project is on schedule.",
        "Rejani e'lon qilganda past ohang, nuqtalarni sanog'anda esa aniq urg'u ishlating; 'To summarise' bilan ohang pasayadi.",
        ["What was the first result?", "What was the second result?", "What is the next step?"],
        ["I announced the structure", "I presented two points", "I ended with a summary"],
    ),
])

# ---------------------------------------------------------------------------
# Listening laboratory (transcript-based practice)
# ---------------------------------------------------------------------------

LISTENING_LAB.extend([
    _listening_lab("ll-01", "A1", "s01",
                   "Shaxsiy ma'lumotlarni ajratib olish.",
                   "Ism, shahar va o'qish joyi kabi asosiy so'zlarni oldindan taxmin qiling.",
                   ["ex-a1-basic-grammar-u2-l2-1", "ex-a1-basic-grammar-u2-l2-2"]),
    _listening_lab("ll-02", "A1", "s01",
                   "Yosh va manfaatlar haqidagi tafsilotlarni tekshirish.",
                   "Raqam va qiziqish so'zlarini eshitib, transkript bilan solishtiring.",
                   ["ex-a1-basic-grammar-u2-l2-1", "ex-a1-basic-grammar-u2-l2-2"]),
    _listening_lab("ll-03", "A2", "s03",
                   "Tartib iboralarini (first, then, finally) tushunish.",
                   "Har bir bosqich oldidagi tartib so'zini belgilang keyin javob bering.",
                   ["ex-a2-food-u2-l1-2"]),
    _listening_lab("ll-04", "A2", "s03",
                   "Miqdor iboralarini eshitib yozish.",
                   "Sonlardan keyin keladigan otlarga e'tibor bering.",
                   ["ex-a2-food-u2-l1-1"]),
    _listening_lab("ll-05", "A2", "s04",
                   "Mehmonxona shartlarini tushunish.",
                   "Xona narxi, nashto va chiqish vaqtini alohida yozib oling.",
                   ["ex-a2-travel-u2-l2-2"]),
    _listening_lab("ll-06", "A2", "s05",
                   "E'lonlardagi platforma va vaqt ma'lumotlari.",
                   "E'lon boshidagi asosiy xabarni, keyin raqamlarni tinglang.",
                   ["ex-a2-travel-u1-l1-2"]),
    _listening_lab("ll-07", "B1", "s06",
                   "Chastota va munosabat ifodalari.",
                   "'twice a week' va 'have never liked' kabi iboralarni ajrating.",
                   ["ex-b1-experience-u2-l1-1", "ex-b1-experience-u2-l1-2"]),
    _listening_lab("ll-08", "B2", "s08",
                   "Asosiy tashvish va ehtiyotkor pozitsiyani farqlash.",
                   "Bahsda 'too expensive' va 'test it' iboralarining vazifasini aniqlang.",
                   ["ex-b2-opinions-u2-l2-1", "ex-b2-opinions-u2-l2-2"]),
    _listening_lab("ll-09", "C1", "s09",
                   "Shartli takliflar va kelishuv shartlari.",
                   "'If', 'provided that' va 'Agreed' so'zlarini eshitib, Taklif va shartni ajrating.",
                   ["ex-c1-professional-u1-l1-1", "ex-c1-professional-u1-l1-2"]),
    _listening_lab("ll-10", "C1", "s10",
                   "Taqdimot tuzilishini tanib olish.",
                   "'First', 'Second', 'Third' va 'Let us begin' signallarini kuzating.",
                   ["ex-c1-professional-u2-l2-2"]),
    _listening_lab("ll-11", "A2", "s04",
                   "Xushmuomala so'rov va javob iboralari.",
                   "'Could I...' va 'Of course' kabi iboralarning ohangiga e'tibor bering.",
                   ["ex-a2-travel-u2-l2-2"]),
    _listening_lab("ll-12", "C1", "s09",
                   "Muzokara natijasini xulosa qilish.",
                   "Yakuniy xulosadagi aniq atamalarni transkript bilan taqqoslang.",
                   ["ex-c1-professional-u1-l1-2"]),
])


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def _check_audio_note(note, label, required=True):
    if not required and (note is None or note == ""):
        return
    _require(isinstance(note, str) and bool(note.strip()),
             "%s needs a synthesized-audio note" % label)
    lowered = note.lower()
    for token in ("brauzer", "sintez", "transkript"):
        _require(token in lowered,
                 "%s audio note must mention %s" % (label, token))
    for claim in _FORBIDDEN_AUDIO_CLAIMS:
        _require(claim not in lowered,
                 "%s must not claim real audio: %s" % (label, claim))


def _validate_objective_exercise(exercise, label):
    _require(isinstance(exercise, dict), "%s must be a dict" % label)
    _require(exercise.get("type") in _OBJECTIVE_TYPES,
             "%s has an invalid objective type" % label)
    _require(exercise.get("lesson_id") in content._LESSON_BY_ID,
             "%s references unknown lesson %s" % (label, exercise.get("lesson_id")))
    _require(bool(exercise.get("prompt")) and bool(exercise.get("prompt_uz")),
             "%s needs prompts" % label)
    _require(isinstance(exercise.get("points"), int) and exercise["points"] > 0,
             "%s needs positive points" % label)
    _require(bool(exercise.get("feedback_correct")) and
             bool(exercise.get("feedback_incorrect")),
             "%s needs feedback strings" % label)
    _require(bool(exercise.get("explanation_uz")),
             "%s needs explanation_uz" % label)

    kind = exercise["type"]
    if kind in ("multiple_choice", "vocabulary_test", "reading_comprehension"):
        options = exercise.get("options") or []
        values = [option.get("value") for option in options]
        _require(bool(values) and exercise.get("answer") in values,
                 "%s has a bad answer" % label)
    elif kind == "fill_blanks":
        _require(bool(exercise.get("answer")), "%s has an empty answer" % label)
        _require(isinstance(exercise.get("acceptable", []), list),
                 "%s needs an acceptable list" % label)
    elif kind == "true_false":
        _require(isinstance(exercise.get("answer"), bool),
                 "%s needs a boolean answer" % label)
    elif kind == "matching":
        pairs = exercise.get("pairs") or []
        _require(bool(pairs) and exercise.get("answer") ==
                 {pair["left"]: pair["right"] for pair in pairs},
                 "%s has bad matching pairs" % label)
    elif kind == "sentence_ordering":
        tokens = exercise.get("tokens") or []
        _require(bool(tokens) and sorted(exercise.get("answer", [])) ==
                 sorted(token["value"] for token in tokens),
                 "%s has bad ordering tokens" % label)
    elif kind in ("translation", "grammar_correction"):
        _require(isinstance(exercise.get("answer"), str) and
                 bool(exercise["answer"]),
                 "%s needs a string answer" % label)
        _require(isinstance(exercise.get("acceptable", []), list),
                 "%s needs an acceptable list" % label)

    if "passage_id" in exercise:
        _require(exercise["passage_id"] in content._PASSAGE_BY_ID,
                 "%s references unknown passage %s" % (label, exercise["passage_id"]))
    if "script_id" in exercise:
        _require(exercise["script_id"] in content._SCRIPT_BY_ID,
                 "%s references unknown script %s" % (label, exercise["script_id"]))


def _validate_exam_rubric(rubric, label):
    expected = {"criterion", "criterion_uz", "band_6", "band_7", "band_8"}
    _require(isinstance(rubric, list) and len(rubric) >= 3,
             "%s needs at least three rubric rows" % label)
    for row in rubric:
        _require(isinstance(row, dict) and set(row) == expected,
                 "%s has an invalid rubric shape" % label)
        _require(all(isinstance(row[key], str) and row[key].strip()
                     for key in expected),
                 "%s has an empty rubric descriptor" % label)


def _validate_lab_rubric(rubric, label, minimum=4):
    expected = {"criterion", "criterion_uz", "weak", "good", "strong"}
    _require(isinstance(rubric, list) and len(rubric) >= minimum,
             "%s needs at least %d rubric rows" % (label, minimum))
    for row in rubric:
        _require(isinstance(row, dict) and set(row) == expected,
                 "%s has an invalid rubric shape" % label)
        _require(all(isinstance(row[key], str) and row[key].strip()
                     for key in expected),
                 "%s has an empty rubric descriptor" % label)


# ---------------------------------------------------------------------------
# Module validation (runs at import)
# ---------------------------------------------------------------------------

def validate_exam_library():
    """Raise ValueError if the exam content is inconsistent or unsafe."""
    collections = (
        ("PLACEMENT_QUESTIONS", PLACEMENT_QUESTIONS),
        ("IELTS_TASKS", IELTS_TASKS),
        ("CEFR_TASKS", CEFR_TASKS),
        ("WRITING_LAB", WRITING_LAB),
        ("SPEAKING_LAB", SPEAKING_LAB),
        ("LISTENING_LAB", LISTENING_LAB),
    )
    for name, collection in collections:
        _check_unique(collection, name)
    every_id = []
    for _name, collection in collections:
        every_id.extend(item["id"] for item in collection)
    _require(len(every_id) == len(set(every_id)),
             "Duplicate id across exam library collections")

    for name, collection, minimum in (
        ("PLACEMENT_QUESTIONS", PLACEMENT_QUESTIONS, 30),
        ("IELTS_TASKS", IELTS_TASKS, 14),
        ("CEFR_TASKS", CEFR_TASKS, 12),
        ("WRITING_LAB", WRITING_LAB, 12),
        ("SPEAKING_LAB", SPEAKING_LAB, 12),
        ("LISTENING_LAB", LISTENING_LAB, 10),
    ):
        _require(len(collection) >= minimum,
                 "%s must contain at least %d items" % (name, minimum))

    placement_exercise_ids = set()
    placement_skills = set()
    placement_levels = set()
    placement_keys = {"id", "skill", "difficulty", "level_hint", "exercise",
                      "explanation_uz"}
    for question in PLACEMENT_QUESTIONS:
        label = "Placement question %s" % question["id"]
        _require(set(question) == placement_keys, "%s has invalid keys" % label)
        _require(question["skill"] in _PLACEMENT_SKILLS,
                 "%s has an invalid skill" % label)
        _require(isinstance(question["difficulty"], int) and
                 1 <= question["difficulty"] <= 5,
                 "%s has an invalid difficulty" % label)
        _require(question["level_hint"] in _LEVEL_CODES,
                 "%s has an invalid level_hint" % label)
        _require(isinstance(question["explanation_uz"], str) and
                 bool(question["explanation_uz"].strip()),
                 "%s needs explanation_uz" % label)
        exercise = question["exercise"]
        _require(isinstance(exercise, dict) and
                 exercise.get("id", "").startswith("plc-"),
                 "%s needs an exercise id prefixed plc-" % label)
        _require(exercise["id"] not in placement_exercise_ids,
                 "Duplicate placement exercise id %s" % exercise["id"])
        placement_exercise_ids.add(exercise["id"])
        _validate_objective_exercise(exercise, label)
        _require(exercise["skill"] == question["skill"],
                 "%s exercise skill does not match the question" % label)
        if question["skill"] == "listening":
            _require("script_id" in exercise,
                     "%s must reference an existing script" % label)
            _require(bool(exercise.get("audio_label_uz")),
                     "%s needs a UI playback label" % label)
            _check_audio_note(exercise.get("audio_note_uz"), label)
            _require(exercise["audio_label_uz"] == AUDIO_LABEL_UZ,
                     "%s playback label must identify synthesized speech" % label)
        else:
            _require("script_id" not in exercise,
                     "%s is not a listening item" % label)
        placement_skills.add(question["skill"])
        placement_levels.add(question["level_hint"])
    _require(set(_PLACEMENT_SKILLS) <= placement_skills,
             "Placement bank must cover grammar, vocabulary, reading and listening")
    _require(set(_LEVEL_CODES) <= placement_levels,
             "Placement bank must cover A1 to C1")

    config_keys = {"levels", "thresholds", "skills", "limitations_uz",
                   "adaptive_rules"}
    _require(set(PLACEMENT_CONFIG) == config_keys,
             "PLACEMENT_CONFIG has invalid keys")
    _require(PLACEMENT_CONFIG["levels"] == list(_LEVEL_CODES),
             "PLACEMENT_CONFIG levels must be A1 to C1")
    thresholds = PLACEMENT_CONFIG["thresholds"]
    _require(len(thresholds) == len(_LEVEL_CODES),
             "PLACEMENT_CONFIG needs one threshold per level")
    previous_score = -1
    for index, threshold in enumerate(thresholds):
        _require(set(threshold) == {"max_score", "level", "label_uz"},
                 "Placement threshold %d has invalid keys" % index)
        _require(isinstance(threshold["max_score"], int) and
                 threshold["max_score"] > previous_score,
                 "Placement thresholds must increase")
        _require(threshold["level"] == _LEVEL_CODES[index],
                 "Placement thresholds must follow A1 to C1")
        _require(bool(threshold["label_uz"]),
                 "Placement threshold %d needs label_uz" % index)
        previous_score = threshold["max_score"]
    skills_config = PLACEMENT_CONFIG["skills"]
    _require(set(skills_config) == set(_PLACEMENT_SKILLS),
             "PLACEMENT_CONFIG must describe all four skills")
    for skill, meta in skills_config.items():
        _require(isinstance(meta, dict) and bool(meta.get("label_uz")) and
                 isinstance(meta.get("weight"), (int, float)) and
                 meta["weight"] > 0,
                 "Placement skill config %s is incomplete" % skill)
    limitations = PLACEMENT_CONFIG["limitations_uz"]
    _require(isinstance(limitations, list) and 3 <= len(limitations) <= 5,
             "PLACEMENT_CONFIG needs 3-5 limitations")
    _require(all(isinstance(item, str) and item.strip() for item in limitations),
             "Placement limitations must be non-empty strings")
    _require(any("rasmiy CEFR sertifikati emas" in item
                 for item in limitations),
             "Placement limitations must state this is not an official CEFR certificate")
    adaptive = PLACEMENT_CONFIG["adaptive_rules"]
    _require(isinstance(adaptive, dict) and
             {"min_difficulty", "max_difficulty", "correct", "incorrect",
              "streak", "skill_rotation_uz"} <= set(adaptive),
             "PLACEMENT_CONFIG adaptive_rules is incomplete")
    for key in ("correct", "incorrect"):
        _require(isinstance(adaptive[key], dict) and
                 {"delta", "rule_uz"} <= set(adaptive[key]) and
                 isinstance(adaptive[key]["delta"], int) and
                 bool(adaptive[key]["rule_uz"]),
                 "Adaptive rule %s is incomplete" % key)
    _require(adaptive["min_difficulty"] == 1 and adaptive["max_difficulty"] == 5,
             "Adaptive rules must use the 1-5 difficulty scale")

    ielts_keys = {
        "id", "section", "title", "title_uz", "duration_seconds",
        "instructions_uz", "exercise_ids", "prompt", "prompt_uz",
        "model_answer", "checklist", "rubric", "answer_explanations",
        "audio_note_uz",
    }
    cefr_keys = {
        "id", "skill", "level", "title", "title_uz", "duration_seconds",
        "prompt", "prompt_uz", "exercise_ids", "model_answer", "checklist",
        "rubric", "answer_explanations", "audio_note_uz",
    }
    ielts_sections = set()
    for task in IELTS_TASKS:
        label = "IELTS task %s" % task["id"]
        _require(set(task) == ielts_keys, "%s has invalid keys" % label)
        _require(task["id"].startswith("ielts-lib-"),
                 "%s has an invalid id prefix" % label)
        _require(task["section"] in _IELTS_SECTION_TITLES,
                 "%s has an invalid section" % label)
        ielts_sections.add(task["section"])
        for field in ("title", "title_uz", "instructions_uz", "prompt",
                      "prompt_uz", "model_answer"):
            _require(isinstance(task[field], str) and bool(task[field].strip()),
                     "%s needs %s" % (label, field))
        _require(isinstance(task["duration_seconds"], int) and
                 task["duration_seconds"] > 0,
                 "%s needs a positive duration" % label)
        _require(isinstance(task["checklist"], list) and
                 3 <= len(task["checklist"]) <= 5,
                 "%s needs a 3-5 item checklist" % label)
        _validate_exam_rubric(task["rubric"], label)
        _validate_task_references(task, label)
        _check_audio_note(task["audio_note_uz"], label,
                          required=task["section"] == "Listening")
    _require(ielts_sections == set(_IELTS_SECTION_TITLES),
             "IELTS tasks must cover all seven sections")

    cefr_skills = set()
    cefr_levels = set()
    for task in CEFR_TASKS:
        label = "CEFR task %s" % task["id"]
        _require(set(task) == cefr_keys, "%s has invalid keys" % label)
        _require(task["id"].startswith("cefr-lib-"),
                 "%s has an invalid id prefix" % label)
        _require(task["skill"] in ("reading", "listening", "writing", "speaking"),
                 "%s has an invalid skill" % label)
        _require(task["level"] in _LEVEL_CODES,
                 "%s has an invalid level" % label)
        cefr_skills.add(task["skill"])
        cefr_levels.add(task["level"])
        for field in ("title", "title_uz", "prompt", "prompt_uz", "model_answer"):
            _require(isinstance(task[field], str) and bool(task[field].strip()),
                     "%s needs %s" % (label, field))
        _require(isinstance(task["duration_seconds"], int) and
                 task["duration_seconds"] > 0,
                 "%s needs a positive duration" % label)
        _require(isinstance(task["checklist"], list) and
                 3 <= len(task["checklist"]) <= 5,
                 "%s needs a 3-5 item checklist" % label)
        _validate_exam_rubric(task["rubric"], label)
        _validate_task_references(task, label)
        _check_audio_note(task["audio_note_uz"], label,
                          required=task["skill"] == "listening")
    _require(cefr_skills == {"reading", "listening", "writing", "speaking"},
             "CEFR tasks must cover all four skills")
    _require(cefr_levels == set(_LEVEL_CODES),
             "CEFR tasks must cover A1 to C1")

    writing_keys = {
        "id", "level", "type", "prompt", "prompt_uz", "topic_vocabulary",
        "paragraph_plan", "model_answer", "rubric", "grammar_checks",
        "band_descriptor_uz",
    }
    writing_types = {"essay", "paragraph", "task1", "task2", "email", "report"}
    for item in WRITING_LAB:
        label = "Writing lab %s" % item["id"]
        _require(set(item) == writing_keys, "%s has invalid keys" % label)
        _require(item["id"].startswith("wl-"), "%s has an invalid id" % label)
        _require(item["level"] in _LEVEL_CODES, "%s has an invalid level" % label)
        _require(item["type"] in writing_types, "%s has an invalid type" % label)
        for field in ("prompt", "prompt_uz", "model_answer", "band_descriptor_uz"):
            _require(isinstance(item[field], str) and bool(item[field].strip()),
                     "%s needs %s" % (label, field))
        _require(isinstance(item["topic_vocabulary"], list) and
                 len(item["topic_vocabulary"]) >= 5,
                 "%s needs at least five vocabulary items" % label)
        for word in item["topic_vocabulary"]:
            _require(set(word) == {"word", "translation", "example"} and
                     all(isinstance(word[key], str) and word[key].strip()
                         for key in word),
                     "%s has a bad vocabulary entry" % label)
        _require(isinstance(item["paragraph_plan"], list) and
                 len(item["paragraph_plan"]) >= 3,
                 "%s needs at least three plan stages" % label)
        for stage in item["paragraph_plan"]:
            _require(set(stage) == {"stage", "stage_uz", "guidance_uz"} and
                     all(isinstance(stage[key], str) and stage[key].strip()
                         for key in stage),
                     "%s has a bad plan stage" % label)
        _validate_lab_rubric(item["rubric"], label)
        _require(isinstance(item["grammar_checks"], list) and
                 len(item["grammar_checks"]) >= 3,
                 "%s needs at least three grammar checks" % label)
        for check in item["grammar_checks"]:
            _require(set(check) == {"prompt", "prompt_uz", "answer",
                                    "explanation_uz"} and
                     all(isinstance(check[key], str) and check[key].strip()
                         for key in check),
                     "%s has a bad grammar check" % label)

    speaking_keys = {
        "id", "level", "part", "prompt", "prompt_uz", "model_response",
        "pronunciation_guidance_uz", "follow_up_questions", "self_check",
    }
    for item in SPEAKING_LAB:
        label = "Speaking lab %s" % item["id"]
        _require(set(item) == speaking_keys, "%s has invalid keys" % label)
        _require(item["id"].startswith("sl-"), "%s has an invalid id" % label)
        _require(item["level"] in _LEVEL_CODES, "%s has an invalid level" % label)
        _require(item["part"] in ("Part 1", "Part 2", "Part 3", "General"),
                 "%s has an invalid part" % label)
        for field in ("prompt", "prompt_uz", "model_response",
                      "pronunciation_guidance_uz"):
            _require(isinstance(item[field], str) and bool(item[field].strip()),
                     "%s needs %s" % (label, field))
        for field in ("follow_up_questions", "self_check"):
            _require(isinstance(item[field], list) and len(item[field]) >= 2 and
                     all(isinstance(value, str) and value.strip()
                         for value in item[field]),
                     "%s needs a non-empty %s list" % (label, field))

    listening_keys = {"id", "level", "script_id", "focus_uz", "strategy_uz",
                      "questions", "transcript_note_uz"}
    for item in LISTENING_LAB:
        label = "Listening lab %s" % item["id"]
        _require(set(item) == listening_keys, "%s has invalid keys" % label)
        _require(item["id"].startswith("ll-"), "%s has an invalid id" % label)
        _require(item["level"] in _LEVEL_CODES, "%s has an invalid level" % label)
        _require(item["script_id"] in content._SCRIPT_BY_ID,
                 "%s references unknown script %s" % (label, item["script_id"]))
        for field in ("focus_uz", "strategy_uz"):
            _require(isinstance(item[field], str) and bool(item[field].strip()),
                     "%s needs %s" % (label, field))
        _require(isinstance(item["questions"], list) and bool(item["questions"]),
                 "%s needs at least one question" % label)
        for ex_id in item["questions"]:
            _require(ex_id in content._EXERCISE_BY_ID,
                     "%s references unknown exercise %s" % (label, ex_id))
            referenced = content._EXERCISE_BY_ID[ex_id]
            _require(referenced["type"] in _OBJECTIVE_TYPES,
                     "%s must reference objective exercises only" % label)
            _require(referenced.get("script_id") == item["script_id"],
                     "%s question %s does not use script %s" %
                     (label, ex_id, item["script_id"]))
        _check_audio_note(item["transcript_note_uz"], label)


def _validate_task_references(task, label):
    exercise_ids = task["exercise_ids"]
    explanations = task["answer_explanations"]
    _require(isinstance(exercise_ids, list), "%s needs exercise_ids list" % label)
    _require(isinstance(explanations, dict), "%s needs answer_explanations" % label)
    _require(set(explanations) == set(exercise_ids),
             "%s answer_explanations must match exercise_ids" % label)
    for ex_id in exercise_ids:
        _require(ex_id in content._EXERCISE_BY_ID,
                 "%s references unknown exercise %s" % (label, ex_id))
        referenced = content._EXERCISE_BY_ID[ex_id]
        _require(referenced["type"] in _OBJECTIVE_TYPES,
                 "%s must reference objective exercises only" % label)
        _require(bool(explanations[ex_id]),
                 "%s has an empty explanation for %s" % (label, ex_id))
        if task.get("section") == "Listening" or task.get("skill") == "listening":
            _require(referenced.get("script_id") in content._SCRIPT_BY_ID or
                     referenced["skill"] == "listening",
                     "%s listening exercise %s has no transcript source" %
                     (label, ex_id))


validate_exam_library()


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def get_placement_questions(skill=None, max_difficulty=None):
    """Return placement questions filtered by skill and/or maximum difficulty."""
    questions = list(PLACEMENT_QUESTIONS)
    if skill is not None:
        questions = [question for question in questions
                     if question["skill"] == skill]
    if max_difficulty is not None:
        questions = [question for question in questions
                     if question["difficulty"] <= max_difficulty]
    return questions


def get_task(task_id):
    """Find an IELTS or CEFR task by id; return None when not found."""
    for task in IELTS_TASKS + CEFR_TASKS:
        if task["id"] == task_id:
            return task
    return None
