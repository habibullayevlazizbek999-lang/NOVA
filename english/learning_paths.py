"""Step-by-step CEFR learning paths for the NOVA English Academy.

Pure data and helpers: no Django imports and no database access.  Each level
moves from basic form control to independent production.  Lesson ids are taken
only from the academy's existing legacy set and the upgraded lesson set.
"""

from __future__ import annotations


NEW_LESSON_IDS = (
    "tense-present-simple",
    "tense-present-continuous",
    "tense-present-perfect",
    "tense-present-perfect-continuous",
    "tense-past-simple",
    "tense-past-continuous",
    "tense-past-perfect",
    "tense-past-perfect-continuous",
    "tense-future-simple",
    "tense-future-continuous",
    "tense-future-perfect",
    "tense-future-perfect-continuous",
    "topic-word-formation",
    "topic-subject-verb-agreement",
    "topic-pronouns",
    "topic-collocations",
    "fix-used-to-would",
    "fix-conditionals",
    "fix-question-tags",
    "fix-wishes-if-only",
    "fix-phrasal-verbs",
    "fix-linkers-concession",
    "fix-causatives",
    "fix-advanced-noun-phrases",
)

LEGACY_LESSON_IDS = (
    "a1-foundations-u1-l1",
    "a1-foundations-u1-l2",
    "a1-foundations-u2-l1",
    "a1-foundations-u2-l2",
    "a1-daily-life-u1-l1",
    "a1-daily-life-u1-l2",
    "a1-daily-life-u2-l1",
    "a1-daily-life-u2-l2",
    "a1-basic-grammar-u1-l1",
    "a1-basic-grammar-u1-l2",
    "a1-basic-grammar-u2-l1",
    "a1-basic-grammar-u2-l2",
    "a2-travel-u1-l1",
    "a2-travel-u1-l2",
    "a2-travel-u2-l1",
    "a2-travel-u2-l2",
    "a2-food-u1-l1",
    "a2-food-u1-l2",
    "a2-food-u2-l1",
    "a2-food-u2-l2",
    "a2-past-u1-l1",
    "a2-past-u1-l2",
    "a2-past-u2-l1",
    "a2-past-u2-l2",
    "b1-experience-u1-l1",
    "b1-experience-u1-l2",
    "b1-experience-u2-l1",
    "b1-experience-u2-l2",
    "b1-work-u1-l1",
    "b1-work-u1-l2",
    "b1-work-u2-l1",
    "b1-work-u2-l2",
    "b1-future-u1-l1",
    "b1-future-u1-l2",
    "b1-future-u2-l1",
    "b1-future-u2-l2",
    "b2-opinions-u1-l1",
    "b2-opinions-u1-l2",
    "b2-opinions-u2-l1",
    "b2-opinions-u2-l2",
    "b2-culture-u1-l1",
    "b2-culture-u1-l2",
    "b2-culture-u2-l1",
    "b2-culture-u2-l2",
    "b2-advanced-grammar-u1-l1",
    "b2-advanced-grammar-u1-l2",
    "b2-advanced-grammar-u2-l1",
    "b2-advanced-grammar-u2-l2",
    "c1-fluency-u1-l1",
    "c1-fluency-u1-l2",
    "c1-fluency-u2-l1",
    "c1-fluency-u2-l2",
    "c1-professional-u1-l1",
    "c1-professional-u1-l2",
    "c1-professional-u2-l1",
    "c1-professional-u2-l2",
    "c1-mastery-u1-l1",
    "c1-mastery-u1-l2",
    "c1-mastery-u2-l1",
    "c1-mastery-u2-l2",
)

# Reference list of permitted grammar topic ids (validation only checks lesson
# ids, as specified, but every topic id used below is drawn from this list).
ALLOWED_TOPIC_IDS = (
    "present-simple",
    "present-continuous",
    "present-perfect",
    "present-perfect-continuous",
    "past-simple",
    "past-continuous",
    "past-perfect",
    "past-perfect-continuous",
    "future-simple",
    "future-continuous",
    "future-perfect",
    "future-perfect-continuous",
    "word-formation",
    "subject-verb-agreement",
    "pronouns",
    "collocations",
    "conditionals",
    "used-to-would",
    "question-tags",
    "wishes-if-only",
    "phrasal-verbs",
    "linkers-concession",
    "causatives",
    "advanced-noun-phrases",
    "modals",
    "passive-voice",
    "reported-speech",
    "articles",
    "prepositions",
    "gerunds-infinitives",
    "relative-clauses",
    "comparatives",
    "determiners-quantifiers",
    "question-forms",
    "word-order",
    "complex-sentences",
    "emphasis",
)


PATHS = {
    "A1": [
        {
            "order": 1,
            "title": "People, Pronouns and the Verb be",
            "title_uz": "Odamlar, olmoshlar va bo'lish fe'li",
            "title_ru": "Люди, местоимения и глагол «be»",
            "focus": "personal pronouns and the verb be",
            "lesson_ids": ["a1-foundations-u1-l1", "topic-pronouns"],
            "topic_ids": ["pronouns"],
            "outcome_uz": "Men o'zimni tanishtira olaman va shaxs olmoshlarini to'g'ri tanlay olaman.",
            "outcome_ru": "Я могу представиться и правильно выбрать личное местоимение.",
        },
        {
            "order": 2,
            "title": "Present Simple for Daily Routines",
            "title_uz": "Kundalik odatlar uchun hozirgi oddiy zamon",
            "title_ru": "«Present Simple» для повседневных привычек",
            "focus": "routines, facts and third-person -s",
            "lesson_ids": ["tense-present-simple", "a1-basic-grammar-u1-l1"],
            "topic_ids": ["present-simple"],
            "outcome_uz": "Men kundalik odatlarimni hozirgi oddiy zamonda ayta olaman.",
            "outcome_ru": "Я могу рассказать о своих привычках в настоящем простом времени.",
        },
        {
            "order": 3,
            "title": "Present Continuous for Actions Now",
            "title_uz": "Hozir sodir bo'layotgan harakatlar",
            "title_ru": "«Present Continuous» для действий в момент речи",
            "focus": "am/is/are + verb-ing",
            "lesson_ids": ["tense-present-continuous", "a1-basic-grammar-u1-l2"],
            "topic_ids": ["present-continuous"],
            "outcome_uz": "Men hozir nima qilayotganimni to'g'ri ifodalay olaman.",
            "outcome_ru": "Я могу правильно сказать, что делаю прямо сейчас.",
        },
        {
            "order": 4,
            "title": "Questions and a Short Self-Introduction",
            "title_uz": "Savollar va qisqa o'zini tanishtirish",
            "title_ru": "Вопросы и короткое самопредставление",
            "focus": "yes/no and wh- questions in production",
            "lesson_ids": ["a1-basic-grammar-u2-l1", "a1-basic-grammar-u2-l2"],
            "topic_ids": ["question-forms"],
            "outcome_uz": "Men oddiy savollar bera olaman va o'zim haqimda qisqa gapira olaman.",
            "outcome_ru": "Я могу задать простой вопрос и коротко рассказать о себе.",
        },
    ],
    "A2": [
        {
            "order": 1,
            "title": "Articles and Prepositions in Daily Contexts",
            "title_uz": "Kundalik vaziyatlarda artikl va predloglar",
            "title_ru": "Артикли и предлоги в повседневных ситуациях",
            "focus": "a/an, the and time/place prepositions",
            "lesson_ids": ["a1-foundations-u1-l2", "a1-foundations-u2-l2", "a2-travel-u1-l1"],
            "topic_ids": ["articles", "prepositions"],
            "outcome_uz": "Men artikllarni va vaqt hamda joy predloglarini oddiy gaplarda to'g'ri ishlata olaman.",
            "outcome_ru": "Я могу правильно употреблять артикли и предлоги времени и места в простых предложениях.",
        },
        {
            "order": 2,
            "title": "Past Simple for Finished Events",
            "title_uz": "Tugagan harakatlar uchun o'tgan oddiy zamon",
            "title_ru": "«Past Simple» для завершённых событий",
            "focus": "regular -ed and irregular past forms",
            "lesson_ids": ["tense-past-simple", "a2-past-u1-l1"],
            "topic_ids": ["past-simple"],
            "outcome_uz": "Men o'tganda sodir bo'lgan voqealarni aniq vaqt bilan ayta olaman.",
            "outcome_ru": "Я могу рассказать о событиях в прошлом с указанием точного времени.",
        },
        {
            "order": 3,
            "title": "Past Continuous and Interrupted Actions",
            "title_uz": "O'tgan davomli zamon va uzilgan harakatlar",
            "title_ru": "«Past Continuous» и прерванные действия",
            "focus": "was/were + -ing with a short past action",
            "lesson_ids": ["tense-past-continuous", "a2-past-u1-l2"],
            "topic_ids": ["past-continuous"],
            "outcome_uz": "Men fon harakatini va uni uzgan qisqa harakatni ajrata olaman.",
            "outcome_ru": "Я могу различить фоновое действие и короткое действие, которое его прервало.",
        },
        {
            "order": 4,
            "title": "Past Habits and a Travel Story",
            "title_uz": "O'tmish odatlari va sayohat hikoyasi",
            "title_ru": "Привычки в прошлом и рассказ о путешествии",
            "focus": "used to / would and connected past narration",
            "lesson_ids": ["fix-used-to-would", "a2-past-u2-l2", "a2-travel-u2-l2"],
            "topic_ids": ["used-to-would", "past-simple", "prepositions"],
            "outcome_uz": "Men o'tmishdagi odatlarimni eslab, sayohatim haqida bog'liq hikoya tuzaman.",
            "outcome_ru": "Я могу вспомнить свои прошлые привычки и рассказать связную историю о поездке.",
        },
    ],
    "B1": [
        {
            "order": 1,
            "title": "Agreement and Useful Collocations",
            "title_uz": "Moslik va foydali so'z birikmalari",
            "title_ru": "Согласование и полезные словосочетания",
            "focus": "subject-verb agreement and word partnerships",
            "lesson_ids": ["topic-subject-verb-agreement", "topic-collocations", "b1-experience-u1-l1"],
            "topic_ids": ["subject-verb-agreement", "collocations"],
            "outcome_uz": "Men ega va fe'lni to'g'ri moslashtirib, tabiiy so'z birikmalaridan foydalanaman.",
            "outcome_ru": "Я могу правильно согласовывать подлежащее со сказуемым и использовать естественные словосочетания.",
        },
        {
            "order": 2,
            "title": "Present Perfect for Life Experience",
            "title_uz": "Hayotiy tajriba uchun hozirgi tugallangan zamon",
            "title_ru": "«Present Perfect» для жизненного опыта",
            "focus": "have/has + past participle with ever and never",
            "lesson_ids": ["tense-present-perfect", "b1-experience-u1-l2"],
            "topic_ids": ["present-perfect"],
            "outcome_uz": "Men boshdan kechirgan tajribalarimni hozirgi tugallangan zamonda bayon etaman.",
            "outcome_ru": "Я могу рассказать о своём опыте в настоящем завершённом времени.",
        },
        {
            "order": 3,
            "title": "Present Perfect Continuous for Ongoing Effort",
            "title_uz": "Davom etayotgan harakat uchun hozirgi tugallangan-davomli zamon",
            "title_ru": "«Present Perfect Continuous» для продолжающегося действия",
            "focus": "have/has been + -ing with for and since",
            "lesson_ids": ["tense-present-perfect-continuous", "b1-experience-u2-l2"],
            "topic_ids": ["present-perfect-continuous"],
            "outcome_uz": "Men qancha vaqtdan beri bir ish qilayotganimni aniq ifodalay olaman.",
            "outcome_ru": "Я могу точно сказать, как долго я занимаюсь делом.",
        },
        {
            "order": 4,
            "title": "Future Simple and Future Continuous",
            "title_uz": "Kelasi oddiy va kelasi davomli zamonlar",
            "title_ru": "«Future Simple» и «Future Continuous»",
            "focus": "will, be going to and will be doing",
            "lesson_ids": ["tense-future-simple", "tense-future-continuous", "b1-future-u1-l1", "b1-future-u1-l2"],
            "topic_ids": ["future-simple", "future-continuous"],
            "outcome_uz": "Men rejalarimni va kelajakda davom etadigan harakatlarni farqlay olaman.",
            "outcome_ru": "Я могу различать свои планы и действия, которые будут продолжаться в будущем.",
        },
        {
            "order": 5,
            "title": "Zero and First Conditionals at Work",
            "title_uz": "Ish hayotida nol va birinchi tur shart gaplar",
            "title_ru": "Условные предложения нулевого и первого типа на работе",
            "focus": "if + present for facts and real results",
            "lesson_ids": ["fix-conditionals", "b1-future-u2-l1", "b1-work-u2-l2"],
            "topic_ids": ["conditionals", "collocations"],
            "outcome_uz": "Men shart gaplar bilan oddiy qoidalarni va real rejalarni tushuntira olaman.",
            "outcome_ru": "Я могу объяснить простые правила и реальные планы с помощью условных предложений.",
        },
    ],
    "B2": [
        {
            "order": 1,
            "title": "Word Formation and Precise Vocabulary",
            "title_uz": "So'z yasalishi va aniq lug'at",
            "title_ru": "Словообразование и точная лексика",
            "focus": "prefixes, suffixes and word families",
            "lesson_ids": ["topic-word-formation", "b2-advanced-grammar-u1-l1"],
            "topic_ids": ["word-formation"],
            "outcome_uz": "Men so'z yasalishi qoidalari bilan yangi so'zlarning ma'nosini aniqlay olaman.",
            "outcome_ru": "Я могу определять значение новых слов по правилам словообразования.",
        },
        {
            "order": 2,
            "title": "Past Perfect and Past Perfect Continuous",
            "title_uz": "O'tgan tugallangan va o'tgan tugallangan-davomli zamonlar",
            "title_ru": "«Past Perfect» и «Past Perfect Continuous»",
            "focus": "earlier past and duration before a past point",
            "lesson_ids": ["tense-past-perfect", "tense-past-perfect-continuous", "b2-advanced-grammar-u1-l2"],
            "topic_ids": ["past-perfect", "past-perfect-continuous"],
            "outcome_uz": "Men o'tgan voqealarning ketma-ketligini va davomiyligini aniq ko'rsata olaman.",
            "outcome_ru": "Я могу точно показать последовательность и длительность событий в прошлом.",
        },
        {
            "order": 3,
            "title": "Future Perfect and Future Perfect Continuous",
            "title_uz": "Kelasi tugallangan va kelasi tugallangan-davomli zamonlar",
            "title_ru": "«Future Perfect» и «Future Perfect Continuous»",
            "focus": "completion and duration before a future deadline",
            "lesson_ids": ["tense-future-perfect", "tense-future-perfect-continuous", "b2-advanced-grammar-u2-l1"],
            "topic_ids": ["future-perfect", "future-perfect-continuous"],
            "outcome_uz": "Men kelajakdagi bir paytgacha tugaydigan ishlar va ularning davomiyligini ifodalay olaman.",
            "outcome_ru": "Я могу выразить, какие дела будут завершены к определённому моменту в будущем и как долго они длились.",
        },
        {
            "order": 4,
            "title": "Conditionals, Wishes and Question Tags",
            "title_uz": "Shart gaplar, tilaklar va savol qo'shimchalari",
            "title_ru": "Условные предложения, желания и вопросы-хвостики",
            "focus": "second, third and mixed conditionals with wishes",
            "lesson_ids": ["fix-conditionals", "fix-wishes-if-only", "fix-question-tags", "b2-culture-u1-l1"],
            "topic_ids": ["conditionals", "wishes-if-only", "question-tags"],
            "outcome_uz": "Men faraziy vaziyatlar, tilaklar va tasdiq so'rovlarini turli shakllarda ifodalay olaman.",
            "outcome_ru": "Я могу выражать гипотетические ситуации, желания и подтверждающие вопросы в разных формах.",
        },
        {
            "order": 5,
            "title": "Reported Speech and Phrasal Verbs in Opinion Writing",
            "title_uz": "Nutqni yetkazish va fe'l birikmalari fikr yozuvida",
            "title_ru": "Косвенная речь и фразовые глаголы в письменном мнении",
            "focus": "backshift, reporting verbs and phrasal verbs",
            "lesson_ids": ["fix-phrasal-verbs", "b2-opinions-u2-l1", "b2-culture-u2-l2"],
            "topic_ids": ["reported-speech", "phrasal-verbs"],
            "outcome_uz": "Men boshqalarning fikrini yetkazib, o'z fikrimni fe'l birikmalari bilan asoslay olaman.",
            "outcome_ru": "Я могу передать чужое мнение и обосновать своё с помощью фразовых глаголов.",
        },
    ],
    "C1": [
        {
            "order": 1,
            "title": "Concession and Contrast Linkers",
            "title_uz": "Bog'lovchilar: bo'ysunish va qarama-qarshilik",
            "title_ru": "Соединительные слова уступки и противопоставления",
            "focus": "although, despite and while for concession",
            "lesson_ids": ["fix-linkers-concession", "c1-fluency-u1-l1"],
            "topic_ids": ["linkers-concession"],
            "outcome_uz": "Men qarama-qarshi fikrlarni bog'lab, murakkab fikrni ravon ifodalay olaman.",
            "outcome_ru": "Я могу связывать противоречащие идеи и плавно выражать сложную мысль.",
        },
        {
            "order": 2,
            "title": "Causatives and Indirect Agency",
            "title_uz": "Kausedativlar va bilvosita harakat",
            "title_ru": "Каузативные конструкции и косвенное действие",
            "focus": "have/get something done and make/let",
            "lesson_ids": ["fix-causatives", "c1-fluency-u2-l1"],
            "topic_ids": ["causatives"],
            "outcome_uz": "Men kimdir tomonidan qilingan ishni va unga sabab bo'lgan kishini aniq ayta olaman.",
            "outcome_ru": "Я могу точно сказать, что сделано кем-то другим и кто выступил инициатором.",
        },
        {
            "order": 3,
            "title": "Advanced Noun Phrases",
            "title_uz": "Murakkab ot birikmalari",
            "title_ru": "Сложные именные группы",
            "focus": "postmodifiers, stacked nouns and precision",
            "lesson_ids": ["fix-advanced-noun-phrases", "c1-professional-u1-l1"],
            "topic_ids": ["advanced-noun-phrases"],
            "outcome_uz": "Men qisqa, ammo ma'no jihatidan boy ot birikmalari tuzaman.",
            "outcome_ru": "Я могу строить краткие, но смыслонасыщенные именные группы.",
        },
        {
            "order": 4,
            "title": "Complex Sentences and Layered Meaning",
            "title_uz": "Murakkab gaplar va qatlamli ma'no",
            "title_ru": "Сложные предложения и многослойный смысл",
            "focus": "nested clauses and information structure",
            "lesson_ids": ["c1-professional-u2-l2", "c1-mastery-u1-l2"],
            "topic_ids": ["complex-sentences"],
            "outcome_uz": "Men bir necha qo'shimcha gaplarni tartib bilan birlashtirib, aniq ma'no yarataman.",
            "outcome_ru": "Я могу упорядочить несколько придаточных предложений и создать точный смысл.",
        },
        {
            "order": 5,
            "title": "Precision, Style and Professional Production",
            "title_uz": "Aniqlik, uslub va kasbiy nutq",
            "title_ru": "Точность, стиль и профессиональная речь",
            "focus": "register, emphasis and fine-grained word choice",
            "lesson_ids": ["c1-mastery-u2-l1", "c1-mastery-u2-l2"],
            "topic_ids": ["emphasis", "collocations", "advanced-noun-phrases"],
            "outcome_uz": "Men kasbiy mavzuda uslub va aniqlikni saqlab, to'liq matn yozaman.",
            "outcome_ru": "Я могу написать законченный текст на профессиональную тему, сохраняя стиль и точность.",
        },
    ],
}


def path_for(level):
    return list(PATHS.get(level.upper(), []))


def next_step(level, completed_lesson_ids):
    completed = set(completed_lesson_ids or ())
    for step in path_for(level):
        if not set(step["lesson_ids"]).issubset(completed):
            return step
    return None


def all_lesson_ids():
    return sorted({
        lesson_id
        for steps in PATHS.values()
        for step in steps
        for lesson_id in step["lesson_ids"]
    })


def validate_paths():
    levels = {"A1", "A2", "B1", "B2", "C1"}
    step_keys = {
        "order", "title", "title_uz", "title_ru", "focus",
        "lesson_ids", "topic_ids", "outcome_uz", "outcome_ru",
    }
    allowed_lesson_ids = set(NEW_LESSON_IDS) | set(LEGACY_LESSON_IDS)

    if not isinstance(PATHS, dict) or set(PATHS) != levels:
        raise ValueError("PATHS must contain exactly the A1, A2, B1, B2 and C1 levels")

    for level, steps in PATHS.items():
        if not isinstance(steps, list) or not steps:
            raise ValueError("Level %s must contain a non-empty list of steps" % level)

        orders = []
        for step in steps:
            if not isinstance(step, dict) or set(step) != step_keys:
                raise ValueError("Level %s has a step with wrong keys" % level)

            order = step["order"]
            if not isinstance(order, int) or isinstance(order, bool):
                raise ValueError("Level %s has a non-integer order" % level)
            orders.append(order)

            for key in ("lesson_ids", "topic_ids"):
                value = step[key]
                if not isinstance(value, list) or not value:
                    raise ValueError("Level %s step %s has an empty %s" % (level, order, key))

            for lesson_id in step["lesson_ids"]:
                if not isinstance(lesson_id, str) or lesson_id not in allowed_lesson_ids:
                    raise ValueError(
                        "Level %s step %s uses unknown lesson id %r" % (level, order, lesson_id)
                    )

        if len(set(orders)) != len(orders) or orders != list(range(1, len(steps) + 1)):
            raise ValueError("Level %s has duplicate or non-sequential orders" % level)

    return True


validate_paths()
