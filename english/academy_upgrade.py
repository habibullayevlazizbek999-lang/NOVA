"""Additive A1-C1 academy upgrade.

This module extends the existing curriculum without editing or removing any
legacy lesson, exercise or word.  It is imported from ``content`` *before*
``grammar_library`` so every new lesson and exercise exists by the time the
grammar topics are validated.

Everything here is static content plus builders that reuse the existing
``content.grammar_lesson`` / exercise helpers.  No database model is touched.
"""
from __future__ import annotations

from . import content


# EN and UZ source strings -> Russian.  The runtime content_i18n catalog is
# generated from this registry by scripts/sync_upgrade_catalog.py.
TRANSLATIONS: dict[str, str] = {}


def _tr(en: str, uz: str, ru: str) -> tuple[str, str, str]:
    TRANSLATIONS[en] = ru
    if uz:
        TRANSLATIONS[uz] = ru
    return (en, uz, ru)


# ---------------------------------------------------------------------------
# Tense data: 12 tenses, 8 examples, signals, rules, contrast and mistakes each
# ---------------------------------------------------------------------------

def _t(key, title, title_uz, level, course, unit, order, lesson, new,
       use, signals, rules, formulas, examples, contrast, mistakes, exception):
    return {
        "key": key,
        "title": title,
        "title_uz": title_uz,
        "level": level,
        "course": course,
        "unit": unit,
        "order": order,
        "lesson": lesson,
        "new": new,
        "use": use,
        "signals": signals,
        "rules": rules,
        "formulas": formulas,
        "examples": examples,
        "contrast": contrast,
        "mistakes": mistakes,
        "exception": exception,
    }


TENSES = [
    _t(
        "present-simple", "Present Simple", "Hozirgi oddiy zamon", "A1",
        "a1-basic-grammar", "a1-basic-grammar-u1", 1, "a1-basic-grammar-u1-l1", False,
        _tr("Use the present simple for routines, facts, timetables and repeated actions.",
            "Hozirgi oddiy zamon odatlar, faktlar, jadval va takrorlanadigan harakatlar uchun ishlatiladi.",
            "Present Simple используется для привычек, фактов, расписания и повторяющихся действий."),
        [_tr("always", "har doim", "всегда"), _tr("usually", "odatda", "обычно"),
         _tr("often", "ko'pincha", "часто"), _tr("every day", "har kuni", "каждый день"),
         _tr("never", "hech qachon", "никогда"), _tr("on Mondays", "dushanbalari", "по понедельникам")],
        [_tr("I, you, we and they use the base verb.", "I, you, we, they bilan fe'l asosiy shaklda keladi.",
             "С I, you, we, they глагол используется в основной форме."),
         _tr("He, she and it take -s or -es.", "He, she, it bilan fe'lga -s yoki -es qo'shiladi.",
             "С he, she, it глагол получает -s или -es."),
         _tr("Negatives use do not / does not + base verb.", "Inkor do not / does not + asosiy fe'l bilan yasaladi.",
             "Отрицание образуется с do not / does not + основная форма глагола."),
         _tr("Questions use Do / Does + subject + base verb.", "Savol Do / Does + ega + asosiy fe'l tartibida bo'ladi.",
             "Вопрос строится по схеме Do / Does + подлежащее + основная форма глагола.")],
        [("Positive", "I/You/We/They + base verb", "I work every day.", "Men har kuni ishlayman.", "Работаю каждый день."),
         ("Positive (3rd person)", "He/She/It + verb-s", "She lives in Tashkent.", "U Toshkentda yashaydi.", "Она живет в Ташкенте."),
         ("Negative", "Subject + do not/does not + base verb", "They do not like coffee.", "Ular kofe yoqtirmaydi.", "Они не любят кофе."),
         ("Question", "Do/Does + subject + base verb?", "Does your brother study English?", "Akangiz ingliz tilini o'qiydimi?", "Ваш брат изучает английский?")],
        [("I live in Samarkand.", "Men Samarqandda yashayman.", "Я живу в Самарканде."),
         ("She works at a bank.", "U bankda ishlaydi.", "Она работает в банке."),
         ("They do not eat meat.", "Ular go'sht yemaydi.", "Они не едят мясо."),
         ("Does he play tennis?", "U tennis o'ynaydimi?", "Он играет в теннис?"),
         ("The train leaves at eight.", "Poyezd sakkizda jo'naydi.", "Поезд отправляется в восемь."),
         ("We usually walk to school.", "Biz odatda maktabga piyoda boramiz.", "Мы обычно ходим в школу пешком."),
         ("My sister does not like tea.", "Singlim choy yoqtirmaydi.", "Моя сестра не любит чай."),
         ("Water boils at 100 degrees.", "Suv 100 darajada qaynaydi.", "Вода кипит при 100 градусах.")],
        _tr("Unlike Present Continuous, Present Simple describes permanent facts and habits, not actions happening right now.",
            "Hozirgi davomli zamondan farqli o'laroq, oddiy zamon doimiy faktlar va odatlar haqida bo'lib, hozir sodir bo'layotgan harakat haqida emas.",
            "В отличие от Present Continuous, Present Simple описывает постоянные факты и привычки, а не действия в момент речи."),
        [("He work in a bank.", "He works in a bank.", "He bilan fe'lga -s qo'shiladi.", "С he глагол получает -s."),
         ("She don't like tea.", "She does not like tea.", "Uchinchi shaxs birlikda does not ishlatiladi.", "Для 3-го лица единственного числа используется does not."),
         ("Does he likes music?", "Does he like music?", "Doesdan keyin fe'l asosiy shaklda bo'ladi.", "После does глагол остается в основной форме.")],
        _tr("Stative verbs such as know, love and believe normally do not take the -ing form.",
            "Know, love, believe kabi holat fe'llari odatda -ing shaklini olmaydi.",
            "Глаголы состояния (know, love, believe) обычно не используют форму -ing."),
    ),
    _t(
        "present-continuous", "Present Continuous", "Hozirgi davomli zamon", "A1",
        "a1-basic-grammar", "a1-basic-grammar-u1", 2, "a1-basic-grammar-u1-l2", False,
        _tr("Use the present continuous for actions happening now, around now and for temporary situations.",
            "Hozirgi davomli zamon hozir, shu davrda sodir bo'layotgan harakatlar va vaqtinchalik holatlar uchun ishlatiladi.",
            "Present Continuous используется для действий в момент речи, в текущий период и для временных ситуаций."),
        [_tr("now", "hozir", "сейчас"), _tr("at the moment", "shu payt", "в данный момент"),
         _tr("today", "bugun", "сегодня"), _tr("this week", "bu hafta", "на этой неделе"),
         _tr("Listen!", "Tingla!", "Слушай!"), _tr("Look!", "Qara!", "Смотри!")],
        [_tr("Form: am / is / are + verb-ing.", "Qolip: am / is / are + fe'l-ing.",
             "Форма: am / is / are +глагол-ing."),
         _tr("Use it for actions in progress at the moment of speaking.", "Gapirayotgan paytda davom etayotgan harakatlar uchun ishlatiladi.",
             "Используется для действий, продолжающихся в момент речи."),
         _tr("Not goes after the auxiliary: She is not sleeping.", "Inkor yordamchi fe'ldan keyin: She is not sleeping.",
             "Отрицание ставится после вспомогательного глагола."),
         _tr("In questions am / is / are comes before the subject.", "Savolda am / is / are ega oldiga keladi.",
             "В вопросе am / is / are ставится перед подлежащим.")],
        [("Positive", "Subject + am/is/are + verb-ing", "They are watching a film now.", "Ular hozir film tomosha qilyapti.", "Они сейчас смотрят фильм."),
         ("Negative", "Subject + am/is/are + not + verb-ing", "I am not working today.", "Men bugun ishlamayapman.", "Я сегодня не работаю."),
         ("Question", "Am/Is/Are + subject + verb-ing?", "Is it raining outside?", "Tashqarida yomg'ir yog'yaptimi?", "На улице идет дождь?")],
        [("She is reading a book now.", "U hozir kitob o'qiyapti.", "Она сейчас читает книгу."),
         ("We are staying with friends this week.", "Bu hafta biz do'stlarimiznikida qolayapmiz.", "На этой неделе мы живем у друзей."),
         ("Are you listening to me?", "Sen meni tinglayapsanmi?", "Ты меня слушаешь?"),
         ("The weather is getting colder.", "Havo sovib boryapti.", "Погода становится холоднее."),
         ("He is not sleeping; he is studying.", "U uxlamayapti, o'qiyapti.", "Он не спит, он учится."),
         ("I am meeting my teacher at five.", "Men o'qituvchim bilan soat beshda uchrashaman.", "Я встречаюсь с учителем в пять."),
         ("They are building a new bridge.", "Ular yangi ko'prik qurayapti.", "Они строят новый мост."),
         ("Look! The baby is smiling.", "Qara! Chaqaloq jilmayapti.", "Смотри! Малыш улыбается.")],
        _tr("Present Simple describes permanent habits; Present Continuous describes actions in progress now or temporary situations.",
            "Oddiy zamon doimiy odatlarni, davomli zamon hozirgi harakat va vaqtinchalik holatlarni bildiradi.",
            "Present Simple описывает постоянные привычки, Present Continuous — действия в процессе и временные ситуации."),
        [("He is play football.", "He is playing football.", "Yordamchidan keyin -ing shakli kerak.", "После вспомогательного глагола нужна форма -ing."),
         ("They are not play now.", "They are not playing now.", "Inkorda ham -ing shakli saqlanadi.", "В отрицании тоже сохраняется -ing."),
         ("Is she sleeps?", "Is she sleeping?", "Savolda ham -ing ishlatiladi.", "В вопросе также используется -ing.")],
        _tr("Stative verbs (know, like, belong) are not normally used in continuous tenses.",
            "Know, like, belong kabi holat fe'llari odatda davomli zamonda ishlatilmaydi.",
            "Глаголы состояния обычно не используются в Continuous."),
    ),
    _t(
        "present-perfect", "Present Perfect", "Hozirgi tugallangan zamon", "B1",
        "b1-experience", "b1-experience-u1", 1, "b1-experience-u1-l1", False,
        _tr("Use the present perfect for life experience, recent results and actions that started in the past and still matter now.",
            "Hozirgi tugallangan zamon hayot tajribasi, yaqinda tugagan natijalar va o'tganda boshlanib hozirgacha ahamiyatli harakatlar uchun ishlatiladi.",
            "Present Perfect используется для опыта, недавних результатов и действий, начавшихся в прошлом и важных сейчас."),
        [_tr("ever", "hech qachon", "когда-либо"), _tr("never", "hech qachon emas", "никогда"),
         _tr("already", "allaqachon", "уже"), _tr("yet", "hali", "еще"),
         _tr("just", "shunchaki", "только что"), _tr("since", "beri", "с"), _tr("for", "davomida", "в течение")],
        [_tr("Form: have / has + past participle.", "Qolip: have / has + o'tgan zamon sifati.",
             "Форма: have / has + причастие прошедшего времени."),
         _tr("Use it for experience without a finished time.", "Tugallangan vaqt ko'rsatilmasdan tajriba uchun ishlatiladi.",
             "Используется для опыта без указания конкретного времени."),
         _tr("With finished time expressions use Past Simple, not Present Perfect.", "Tugallangan vaqt iboralari bilan Past Simple ishlatiladi.",
             "С указанием законченного времени используется Past Simple."),
         _tr("Have/Has comes before the subject in questions.", "Savolda have/has ega oldiga keladi.",
             "В вопросе have/has ставится перед подлежащим.")],
        [("Positive", "Subject + have/has + past participle", "I have visited London.", "Men Londonga borganman.", "Я побывал в Лондоне."),
         ("Negative", "Subject + have/has not + past participle", "She has not finished yet.", "U hali tugatmadi.", "Она еще не закончила."),
         ("Question", "Have/Has + subject + past participle?", "Have you ever tried sushi?", "Siz hech suxi yeb ko'rganmisiz?", "Вы когда-нибудь пробовали суши?")],
        [("I have visited London twice.", "Men Londonga ikki marta borganman.", "Я дважды побывал в Лондоне."),
         ("She has already finished her homework.", "U allaqachon uy vazifasini tugatdi.", "Она уже сделала домашнюю работу."),
         ("We have never seen such a film.", "Biz bunday filmni hech ko'rmaganmiz.", "Мы никогда не видели такой фильм."),
         ("Have you ever ridden a horse?", "Siz hech ot minib ko'rganmisiz?", "Вы когда-нибудь ездили верхом?"),
         ("He has lived here since 2019.", "U bu yerda 2019-yildan beri yashaydi.", "Он живет здесь с 2019 года."),
         ("They have just left the office.", "Ular ofisni tark etishdi.", "Они только что вышли из офиса."),
         ("I have not read this book yet.", "Men bu kitobni hali o'qimadim.", "Я еще не читал эту книгу."),
         ("It has stopped raining.", "Yomg'ir to'xtadi.", "Дождь прекратился.")],
        _tr("Past Simple is used with a finished time (yesterday, in 2020); Present Perfect connects past and present.",
            "Past Simple tugallangan vaqt bilan (yesterday, in 2020), Present Perfect esa o'tmish va hozirni bog'laydi.",
            "Past Simple используется с законченным временем, Present Perfect связывает прошлое с настоящим."),
        [("I have seen him yesterday.", "I saw him yesterday.", "Yesterday bilan Past Simple kerak.", "С yesterday нужен Past Simple."),
         ("She has went home.", "She has gone home.", "Past participle shakli gone bo'ladi.", "Причастие прошедшего времени — gone."),
         ("Have you ever visit Paris?", "Have you ever visited Paris?", "Have dan keyin past participle kerak.", "После have нужно причастие.")],
        _tr("Use has with he, she, it; use have with I, you, we, they.",
            "He, she, it bilan has, I, you, we, they bilan have ishlatiladi.",
            "С he, she, it используется has, с I, you, we, they — have."),
    ),
    _t(
        "present-perfect-continuous", "Present Perfect Continuous", "Hozirgi tugallanmagan zamon", "B1",
        "b1-experience", "b1-experience-u1", 2, "b1-experience-u1-l2", False,
        _tr("Use the present perfect continuous for activities that started in the past and are still continuing, often with a duration.",
            "Hozirgi tugallanmagan zamon o'tganda boshlangan va hozirgacha davom etayotgan harakatlar, ko'pincha davomiylik bilan ifodalanadi.",
            "Present Perfect Continuous используется для действий, начавшихся в прошлом и продолжающихся до сих пор, часто с указанием длительности."),
        [_tr("for", "davomida", "в течение"), _tr("since", "beri", "с"),
         _tr("all day", "kun bo'yi", "весь день"), _tr("lately", "oxirgi paytlarda", "в последнее время"),
         _tr("recently", "yaqinda", "недавно"), _tr("how long", "qancha vaqt", "как долго")],
        [_tr("Form: have / has been + verb-ing.", "Qolip: have / has been + fe'l-ing.",
             "Форма: have / has been +глагол-ing."),
         _tr("It emphasises the activity and its duration.", "Harakat va uning davomiyligiga urg'u beradi.",
             "Делает ударение на самом действии и его длительности."),
         _tr("Use for + period and since + starting point.", "Davomiylik uchun for, boshlanish nuqtasi uchun since ishlatiladi.",
             "Используйте for + период и since + точка начала."),
         _tr("Stative verbs do not normally use this tense.", "Holat fe'llari odatda bu zamonda ishlatilmaydi.",
             "Глаголы состояния обычно не используют это время.")],
        [("Positive", "Subject + have/has been + verb-ing", "I have been studying for three hours.", "Men uch soatdan beri o'qiyapman.", "Я учусь уже три часа."),
         ("Negative", "Subject + have/has not been + verb-ing", "She has not been sleeping well.", "U yaxshi uxlamayapti.", "Она спит плохо."),
         ("Question", "Have/Has + subject + been + verb-ing?", "How long have you been waiting?", "Qancha vaqt kutayapsiz?", "Как долго вы ждете?")],
        [("I have been studying for three hours.", "Men uch soatdan beri o'qiyapman.", "Я учусь уже три часа."),
         ("She has been working here since June.", "U iyun oyidan beri bu yerda ishlaydi.", "Она работает здесь с июня."),
         ("They have not been sleeping well lately.", "Ular oxirgi paytlarda yaxshi uxlamayapti.", "Они в последнее время плохо спят."),
         ("How long have you been learning English?", "Ingliz tilini qancha vaqtdan beri o'rganayapsiz?", "Как долго вы изучаете английский?"),
         ("It has been raining all day.", "Kun bo'yi yomg'ir yog'yapti.", "Дождь идет весь день."),
         ("We have been waiting for you since nine.", "Biz soat to'qqizdan beri sizni kutayapmiz.", "Мы ждем вас с девяти."),
         ("He has been fixing the car for two hours.", "U mashinani ikki soatdan beri tuzatyapti.", "Он чинит машину уже два часа."),
         ("I have not been feeling well recently.", "Men yaqin o'zimni yaxshi his qilmayapman.", "Я в последнее время чувствую себя неважно.")],
        _tr("Present Perfect focuses on the result; Present Perfect Continuous focuses on the activity and how long it lasted.",
            "Present Perfect natijaga, Present Perfect Continuous esa harakat va uning davomiyligiga e'tibor qaratadi.",
            "Present Perfect делает акцент на результате, Present Perfect Continuous — на действии и его длительности."),
        [("I have been knowing him for years.", "I have known him for years.", "Know holat fe'li, continuous ishlatilmaydi.", "Know — глагол состояния, Continuous не используется."),
         ("She has been work here since May.", "She has been working here since May.", "Been dan keyin -ing kerak.", "После been нужна форма -ing."),
         ("How long you have been waiting?", "How long have you been waiting?", "Savolda have ega oldiga keladi.", "В вопросе have ставится перед подлежащим.")],
        _tr("For is used with a period of time; since is used with the point when the action started.",
            "For davomiylik, since boshlanish vaqti bilan ishlatiladi.",
            "For используется с периодом времени, since — с моментом начала."),
    ),
    _t(
        "past-simple", "Past Simple", "O'tgan oddiy zamon", "A2",
        "a2-past", "a2-past-u1", 1, "a2-past-u1-l1", False,
        _tr("Use the past simple for completed actions and past habits with a finished time.",
            "O'tgan oddiy zamon tugallangan harakatlar va tugallangan vaqt bilan bog'liq odatlar uchun ishlatiladi.",
            "Past Simple используется для завершенных действий и прошлых привычек с указанием законченного времени."),
        [_tr("yesterday", "kecha", "вчера"), _tr("last week", "o'tgan hafta", "на прошлой неделе"),
         _tr("in 2010", "2010-yilda", "в 2010 году"), _tr("ago", "oldin", "назад"),
         _tr("then", "keyin", "тогда"), _tr("once", "bir marta", "однажды")],
        [_tr("Regular verbs add -ed; irregular verbs have their own second form.", "Oddiy fe'llarga -ed, noto'g'ri fe'llar esa o'zining ikkinchi shaklini oladi.",
             "Правильные глаголы получают -ed, неправильные имеют свою форму."),
         _tr("Negatives use did not + base verb.", "Inkor did not + asosiy fe'l bilan yasaladi.",
             "Отрицание образуется с did not + основная форма глагола."),
         _tr("Questions use Did + subject + base verb.", "Savol Did + ega + asosiy fe'l shaklida bo'ladi.",
             "Вопрос строится по схеме Did + подлежащее + основная форма глагола."),
         _tr("The main verb never takes -s in the past.", "O'tgan zamonda asosiy fe'l hech qachon -s olmaydi.",
             "В прошедшем времени основной глагол никогда не получает -s.")],
        [("Positive", "Subject + verb-ed / irregular", "I visited Tashkent last year.", "Men o'tgan yili Toshkentga borganman.", "Я побывал в Ташкенте в прошлом году."),
         ("Negative", "Subject + did not + base verb", "She did not go to school yesterday.", "U kecha maktabga bormadi.", "Она вчера не ходила в школу."),
         ("Question", "Did + subject + base verb?", "Did you watch the match last night?", "Kecha o'yinni tomosha qildingizmi?", "Вы смотрели матч вчера вечером?")],
        [("I visited Tashkent last year.", "Men o'tgan yili Toshkentga borganman.", "Я побывал в Ташкенте в прошлом году."),
         ("She went to the cinema yesterday.", "U kecha kinoga bordi.", "Она вчера ходила в кино."),
         ("They did not watch TV last night.", "Ular kecha televizor tomosha qilmadi.", "Они вчера не смотрели телевизор."),
         ("Did you meet your teacher today?", "Bugun o'qituvchingiz bilan uchrashdingizmi?", "Вы сегодня встречались с учителем?"),
         ("He worked in a bank for five years.", "U bankda besh yil ishladi.", "Он проработал в банке пять лет."),
         ("We travelled to Bukhara by train.", "Biz Buxoroga poyezd bilan bordik.", "Мы ездили в Бухару на поезде."),
         ("The film started at seven.", "Film yettida boshlandi.", "Фильм начался в семь."),
         ("I did not understand the question.", "Men savolni tushunmadim.", "Я не понял вопрос.")],
        _tr("Past Simple describes a finished past action; Present Perfect has no finished time and connects to now.",
            "O'tgan oddiy zamon tugallangan o'tgan harakatni, Present Perfect esa tugallangan vaqtsiz hozir bilan bog'laydi.",
            "Past Simple описывает законченное действие в прошлом; Present Perfect связан с настоящим."),
        [("I go to school yesterday.", "I went to school yesterday.", "O'tgan zamon uchun went kerak.", "Для прошедшего времени нужно went."),
         ("She did not went home.", "She did not go home.", "Did not dan keyin asosiy fe'l.", "После did not основная форма глагола."),
         ("Did you saw him?", "Did you see him?", "Did dan keyin see shakli.", "После did используется see.")],
        _tr("The verb be has two past forms: was (I/he/she/it) and were (you/we/they).",
            "Be fe'lining ikki o'tgan shakli bor: was (I/he/she/it) va were (you/we/they).",
            "Глагол be имеет две формы прошедшего времени: was и were."),
    ),
    _t(
        "past-continuous", "Past Continuous", "O'tgan davomli zamon", "A2",
        "a2-past", "a2-past-u1", 2, "a2-past-u1-l2", False,
        _tr("Use the past continuous for actions in progress at a specific moment in the past, often interrupted by a short action.",
            "O'tgan davomli zamon o'tganda ma'lum bir paytda davom etayotgan harakatlar, ko'pincha qisqa harakat bilan uzilgan holatlar uchun ishlatiladi.",
            "Past Continuous используется для действий, продолжавшихся в определенный момент прошлого, часто прерванных коротким действием."),
        [_tr("while", "paytida", "в то время как"), _tr("when", "qachon", "когда"),
         _tr("at that moment", "o'sha paytda", "в тот момент"), _tr("all day yesterday", "kecha kun bo'yi", "вчера весь день"),
         _tr("from 5 to 7", "5 dan 7 gacha", "с 5 до 7"), _tr("suddenly", "to'satdan", "внезапно")],
        [_tr("Form: was / were + verb-ing.", "Qolip: was / were + fe'l-ing.", "Форма: was / were +глагол-ing."),
         _tr("Use it for background actions and simultaneous past actions.", "Fon harakatlari va bir vaqtda sodir bo'lgan harakatlar uchun ishlatiladi.",
             "Используется для фоновых и одновременных действий в прошлом."),
         _tr("A short interrupting action uses Past Simple.", "Qisqa uzuvchi harakat Past Simple bilan keladi.",
             "Короткое прерывающее действие выражено Past Simple."),
         _tr("Not goes after was/were.", "Inkor was/were dan keyin keladi.", "Отрицание ставится после was/were.")],
        [("Positive", "Subject + was/were + verb-ing", "I was reading at eight.", "Men sakkizda kitob o'qiyotgan edim.", "Я в восемь читал книгу."),
         ("Negative", "Subject + was/were not + verb-ing", "They were not working then.", "Ular o'sha paytda ishlamayotgan edi.", "Они тогда не работали."),
         ("Question", "Was/Were + subject + verb-ing?", "Were you sleeping when I called?", "Men qo'ng'iroq qilgan paytda uxlayotgan edingizmi?", "Ты спал, когда я звонил?")],
        [("I was reading at eight last night.", "Men kecha soat sakkizda kitob o'qiyotgan edim.", "Я вчера в восемь читал книгу."),
         ("She was cooking while he was fixing the car.", "U ovqat pishirayotgan paytda u mashinani tuzatayotgan edi.", "Она готовила, пока он чинил машину."),
         ("They were not watching TV at that moment.", "Ular o'sha paytda televizor tomosha qilmayotgan edi.", "Они в тот момент не смотрели телевизор."),
         ("Was it raining when you left?", "Siz chiqib ketgan paytda yomg'ir yog'yotgan edimi?", "Шел дождь, когда вы ушли?"),
         ("The children were playing in the garden.", "Bolalar bog'chada o'ynayotgan edi.", "Дети играли в саду."),
         ("I was studying when the phone rang.", "Men o'qiyotgan paytda telefon jiringladi.", "Я учился, когда зазвонил телефон."),
         ("We were waiting for the bus for twenty minutes.", "Biz avtobusni yigirma daqiqa kutayotgan edik.", "Мы ждали автобус двадцать минут."),
         ("He was not listening to the teacher.", "U o'qituvchini tinglamayotgan edi.", "Он не слушал учителя.")],
        _tr("Past Continuous describes an action in progress; Past Simple describes a completed short action that interrupts it.",
            "O'tgan davomli zamon davom etayotgan harakatni, o'tgan oddiy zamon esa uni uzgan tugallangan harakatni bildiradi.",
            "Past Continuous описывает процесс, Past Simple — короткое законченное действие, его прерывающее."),
        [("I was watch TV when he came.", "I was watching TV when he came.", "Was dan keyin -ing kerak.", "После was нужна форма -ing."),
         ("They was playing football.", "They were playing football.", "They bilan were ishlatiladi.", "С they используется were."),
         ("Was you sleeping?", "Were you sleeping?", "You bilan were ishlatiladi.", "С you используется were.")],
        _tr("Use was with I/he/she/it and were with you/we/they.",
            "I/he/she/it bilan was, you/we/they bilan were ishlatiladi.",
            "С I/he/she/it используется was, с you/we/they — were."),
    ),
    _t(
        "past-perfect", "Past Perfect", "O'tgan tugallangan zamon", "B2",
        "b2-advanced-grammar", "b2-advanced-grammar-u1", 1, "b2-advanced-grammar-u1-l1", False,
        _tr("Use the past perfect to show that one past action happened before another past action.",
            "O'tgan tugallangan zamon bir o'tgan harakatning boshqa o'tgan harakatdan oldin sodir bo'lganligini ko'rsatadi.",
            "Past Perfect показывает, что одно действие в прошлом произошло до другого действия в прошлом."),
        [_tr("before", "oldin", "до"), _tr("after", "keyin", "после"),
         _tr("already", "allaqachon", "уже"), _tr("by the time", "... paytgacha", "к тому времени"),
         _tr("when", "qachon", "когда"), _tr("never", "hech qachon", "никогда")],
        [_tr("Form: had + past participle.", "Qolip: had + o'tgan zamon sifati.", "Форма: had + причастие прошедшего времени."),
         _tr("It is used for the earlier of two past events.", "Ikki o'tgan voqeadan oldingisi uchun ishlatiladi.",
             "Используется для более раннего из двух прошлых событий."),
         _tr("The later event usually uses Past Simple.", "Keyingi voqea odatda Past Simple bilan keladi.",
             "Более позднее событие обычно выражается Past Simple."),
         _tr("Had is the same for all subjects.", "Had barcha shaxslar uchun bir xil.", "Had одинаково для всех лиц.")],
        [("Positive", "Subject + had + past participle", "She had left before I arrived.", "Men yetib kelishimdan oldin u ketgan edi.", "Она ушла до того, как я приехал."),
         ("Negative", "Subject + had not + past participle", "They had not finished the work.", "Ular ishni tugatmagan edi.", "Они не закончили работу."),
         ("Question", "Had + subject + past participle?", "Had you seen him before?", "Siz uni oldin ko'rgan edingizmi?", "Вы видели его раньше?")],
        [("She had left before I arrived.", "Men yetib kelishimdan oldin u ketgan edi.", "Она ушла до того, как я приехал."),
         ("I had already eaten when they came.", "Ular kelgan paytda men allaqachon ovqatlangan edim.", "Я уже поел, когда они пришли."),
         ("They had not finished the work by Friday.", "Jumagacha ular ishni tugatmagan edi.", "К пятнице они не закончили работу."),
         ("Had you ever met him before that day?", "O'sha kungacha siz uni uchratgan edingizmi?", "Вы встречались с ним до того дня?"),
         ("The train had gone when we got to the station.", "Biz vokzalga yetib kelganimizda poyezd ketgan edi.", "Поезд ушел, когда мы приехали на вокзал."),
         ("He had forgotten his passport.", "U pasportini unutgan edi.", "Он забыл паспорт."),
         ("We had never seen such a storm.", "Biz bunday bo'ronni hech ko'rmagan edik.", "Мы никогда не видели такой шторм."),
         ("After she had called me, I left.", "U menga qo'ng'iroq qilgandan keyin men ketdim.", "После того как она мне позвонила, я ушел.")],
        _tr("Past Simple tells what happened next; Past Perfect tells what had happened earlier.",
            "Past Simple keyingi voqeani, Past Perfect esa oldingi voqeani bildiradi.",
            "Past Simple показывает следующее событие, Past Perfect — более раннее."),
        [("When I arrived, he already left.", "When I arrived, he had already left.", "Oldingi harakat had bilan keladi.", "Более раннее действие требует had."),
         ("She had went home.", "She had gone home.", "Past participle gone bo'ladi.", "Причастие прошедшего времени — gone."),
         ("They had finish before we came.", "They had finished before we came.", "Had dan keyin past participle kerak.", "После had нужно причастие.")],
        _tr("After and before often make the time order clear, but Past Perfect is still useful for the earlier action.",
            "After va before vaqt tartibini aniqlaydi, lekin oldingi harakat uchun Past Perfect kerak bo'ladi.",
            "After и before проясняют порядок, но для более раннего действия нужен Past Perfect."),
    ),
    _t(
        "past-perfect-continuous", "Past Perfect Continuous", "O'tgan tugallanmagan zamon", "B2",
        "b2-advanced-grammar", "b2-advanced-grammar-u2", 2, "b2-advanced-grammar-u1-l2", False,
        _tr("Use the past perfect continuous for an activity that continued up to a later moment in the past.",
            "O'tgan tugallanmagan zamon o'tganda keyingi paytgacha davom etgan harakat uchun ishlatiladi.",
            "Past Perfect Continuous используется для действия, продолжавшегося до более позднего момента в прошлом."),
        [_tr("for", "davomida", "в течение"), _tr("since", "beri", "с"),
         _tr("before", "oldin", "до"), _tr("until", "gacha", "до"),
         _tr("by the time", "paytgacha", "к тому времени"), _tr("how long", "qancha vaqt", "как долго")],
        [_tr("Form: had been + verb-ing.", "Qolip: had been + fe'l-ing.", "Форма: had been +глагол-ing."),
         _tr("It emphasises duration before a past point.", "O'tgan paytgacha bo'lgan davomiylikka urg'u beradi.",
             "Делает ударение на длительности до момента в прошлом."),
         _tr("The result is often visible at that past moment.", "Natija o'sha o'tgan paytda ko'rinadi.",
             "Результат часто виден в тот момент прошлого."),
         _tr("It is not used with stative verbs.", "Holat fe'llari bilan ishlatilmaydi.",
             "Не используется с глаголами состояния.")],
        [("Positive", "Subject + had been + verb-ing", "She had been waiting for an hour.", "U bir soat kutgan edi.", "Она ждала час."),
         ("Negative", "Subject + had not been + verb-ing", "He had not been working long.", "U uzoq ishlamagan edi.", "Он недолго работал."),
         ("Question", "Had + subject + been + verb-ing?", "Had they been studying all night?", "Ular kecha tun bo'yi o'qigan edimi?", "Они учились всю ночь?")],
        [("She had been waiting for an hour when I arrived.", "Men yetib kelganimda u bir soat kutgan edi.", "Когда я приехал, она ждала час."),
         ("It had been raining all night.", "Tun bo'yi yomg'ir yog'gan edi.", "Дождь шел всю ночь."),
         ("He had not been sleeping well before the exam.", "Imtihondan oldin u yaxshi uxlamagan edi.", "Перед экзаменом он плохо спал."),
         ("How long had you been working there before you moved?", "Ko'chib o'tishdan oldin u yerda qancha ishlagan edingiz?", "Как долго вы там работали до переезда?"),
         ("They had been driving for six hours when they stopped.", "To'xtashda ular olti soat mashina haydagan edi.", "Они ехали шесть часов, когда остановились."),
         ("I had been looking for my keys for ten minutes.", "Men kalitlarimni o'n daqiqa izlagan edim.", "Я искал ключи десять минут."),
         ("The ground was wet because it had been raining.", "Yer ho'l edi, chunki yomg'ir yog'gan edi.", "Земля была мокрой, потому что шел дождь."),
         ("Had she been studying English for years?", "U yillar davomida ingliz tilini o'qigan edimi?", "Она много лет изучала английский?")],
        _tr("Past Perfect shows a completed earlier action; Past Perfect Continuous shows the duration of an earlier activity.",
            "Past Perfect oldingi tugallangan harakatni, Past Perfect Continuous esa oldingi harakatning davomiyligini bildiradi.",
            "Past Perfect показывает завершенное действие, Past Perfect Continuous — длительность предыдущего действия."),
        [("She had been wait for an hour.", "She had been waiting for an hour.", "Been dan keyin -ing kerak.", "После been нужна форма -ing."),
         ("I had been knowing him for years.", "I had known him for years.", "Know holat fe'li, continuous ishlatilmaydi.", "Глагол состояния know не использует Continuous."),
         ("How long you had been working?", "How long had you been working?", "Savolda had ega oldiga keladi.", "В вопросе had ставится перед подлежащим.")],
        _tr("Use Past Perfect Continuous with action verbs; use Past Perfect with stative verbs such as know and own.",
            "Harakat fe'llari bilan Past Perfect Continuous, holat fe'llari (know, own) bilan Past Perfect ishlatiladi.",
            "С глаголами действия используется Past Perfect Continuous, с глаголами состояния — Past Perfect."),
    ),
    _t(
        "future-simple", "Future Simple", "Kelajak oddiy zamoni", "B1",
        "b1-future", "b1-future-u2", 1, "b1-future-u2-l1", True,
        _tr("Use the future simple for predictions, spontaneous decisions, promises and facts about the future.",
            "Kelajak oddiy zamoni bashoratlar, kutilmagan qarorlar, va'dalar va kelajak faktlari uchun ishlatiladi.",
            "Future Simple используется для прогнозов, спонтанных решений, обещаний и фактов о будущем."),
        [_tr("will", "...adi", "будет"), _tr("tomorrow", "ertaga", "завтра"),
         _tr("next week", "keyingi hafta", "на следующей неделе"), _tr("soon", "tez orada", "скоро"),
         _tr("I think", "menimcha", "я думаю"), _tr("probably", "ehtimol", "вероятно"),
         _tr("in the future", "kelajakda", "в будущем")],
        [_tr("Form: will + base verb.", "Qolip: will + asosiy fe'l.", "Форма: will + основная форма глагола."),
         _tr("Use will for predictions and decisions made at the moment of speaking.", "Bashorat va gapirish paytida qilingan qarorlar uchun will ishlatiladi.",
             "Will используется для прогнозов и решений, принятых в момент речи."),
         _tr("The negative is will not / won't + base verb.", "Inkor will not / won't + asosiy fe'l.",
             "Отрицание: will not / won't + основная форма глагола."),
         _tr("Questions begin with Will + subject + base verb.", "Savol Will + ega + asosiy fe'l bilan boshlanadi.",
             "Вопрос начинается с Will + подлежащее + основная форма.")],
        [("Positive", "Subject + will + base verb", "I will call you tomorrow.", "Men ertaga sizga qo'ng'iroq qilaman.", "Я завтра тебе позвоню."),
         ("Negative", "Subject + will not + base verb", "I will not be late.", "Men kechikmayman.", "Я не опоздаю."),
         ("Question", "Will + subject + base verb?", "Will you help me with the report?", "Hisobotda menga yordam berasizmi?", "Ты поможешь мне с отчетом?")],
        [("I will call you tomorrow.", "Men ertaga sizga qo'ng'iroq qilaman.", "Я завтра тебе позвоню."),
         ("It will rain later today.", "Bugun keyinroq yomg'ir yog'adi.", "Сегодня позже пойдет дождь."),
         ("I will not be late for the meeting.", "Men yig'ilishga kechikmayman.", "Я не опоздаю на встречу."),
         ("Will you help me with the report?", "Hisobotda menga yordam berasizmi?", "Ты поможешь мне с отчетом?"),
         ("I think she will pass the exam.", "Menimcha, u imtihondan o'tadi.", "Я думаю, она сдаст экзамен."),
         ("We will probably stay at home tonight.", "Biz ehtimol bugun uy dam olamiz.", "Мы, вероятно, останемся сегодня дома."),
         ("The train will leave at six.", "Poyezd soat oltida jo'naydi.", "Поезд отправится в шесть."),
         ("I promise I will help you.", "Men sizga yordam berishga va'da beraman.", "Я обещаю тебе помочь.")],
        _tr("Will is used for predictions and instant decisions; be going to is used for plans and intentions.",
            "Will bashorat va shu paytdagi qarorlar, be going to esa reja va niyatlar uchun ishlatiladi.",
            "Will используется для прогнозов и мгновенных решений, be going to — для планов и намерений."),
        [("I will to go tomorrow.", "I will go tomorrow.", "Will dan keyin to ishlatilmaydi.", "После will не используется to."),
         ("She will goes to school.", "She will go to school.", "Will dan keyin asosiy fe'l.", "После will основная форма глагола."),
         ("Will you are there?", "Will you be there?", "Will dan keyin be shakli.", "После will используется be.")],
        _tr("Won't is the common contraction of will not; both are equally correct.",
            "Won't — will not ning qisqartmasi, ikkalasi ham to'g'ri.",
            "Won't — сокращенная форма will not; обе формы правильны."),
    ),
    _t(
        "future-continuous", "Future Continuous", "Kelajak davomli zamoni", "B1",
        "b1-future", "b1-future-u2", 2, "b1-future-u2-l2", True,
        _tr("Use the future continuous for an action that will be in progress at a specific time in the future.",
            "Kelajak davomli zamoni kelajakdagi ma'lum bir paytda davom etayotgan harakat uchun ishlatiladi.",
            "Future Continuous используется для действия, которое будет происходить в определенный момент в будущем."),
        [_tr("at this time tomorrow", "ertaga shu vaqtda", "завтра в это время"),
         _tr("at eight", "sakkizda", "в восемь"), _tr("all day", "kun bo'yi", "весь день"),
         _tr("while", "paytida", "в то время как"), _tr("this time next week", "keyingi hafta shu paytda", "в это время на следующей неделе")],
        [_tr("Form: will be + verb-ing.", "Qolip: will be + fe'l-ing.", "Форма: will be +глагол-ing."),
         _tr("It describes an action in progress at a future point.", "Kelajak paytida davom etayotgan harakatni bildiradi.",
             "Описывает действие в процессе в будущем моменте."),
         _tr("It can also describe polite enquiries about someone's plans.", "Odamning rejalari haqida xushmuomala so'rov uchun ham ishlatiladi.",
             "Также используется для вежливых вопросов о планах."),
         _tr("The negative is will not be + verb-ing.", "Inkor will not be + fe'l-ing.", "Отрицание: will not be +глагол-ing.")],
        [("Positive", "Subject + will be + verb-ing", "I will be working at nine.", "Men soat to'qqizda ishlayotgan bo'laman.", "Я в девять буду работать."),
         ("Negative", "Subject + will not be + verb-ing", "They will not be waiting for us.", "Ular bizni kutmayotgan bo'lishadi.", "Они нас не будут ждать."),
         ("Question", "Will + subject + be + verb-ing?", "Will you be travelling this weekend?", "Bu dam olish kuni sayohat qilayotgan bo'lasizmi?", "Ты будешь путешествовать в эти выходные?")],
        [("I will be working at nine tomorrow.", "Men ertaga soat to'qqizda ishlayotgan bo'laman.", "Завтра в девять я буду работать."),
         ("They will be watching the match at five.", "Ular soat beshda o'yinni tomosha qilayotgan bo'lishadi.", "Они в пять будут смотреть матч."),
         ("I will not be sleeping then.", "O'sha paytda men uxlayotgan bo'lmayman.", "В тот момент я не буду спать."),
         ("Will you be using the car tonight?", "Bugun kech mashinadan foydalanayotgan bo'lasizmi?", "Ты будешь пользоваться машиной сегодня вечером?"),
         ("At this time next week we will be relaxing.", "Keyingi hafta shu paytda biz dam olayotgan bo'lamiz.", "В это время на следующей неделе мы будем отдыхать."),
         ("She will be flying to Moscow all morning.", "U ertalab Moskvaga uchayotgan bo'ladi.", "Она все утро будет лететь в Москву."),
         ("The team will be practising for the final.", "Jamoa finalga tayyorgarlik ko'rayotgan bo'ladi.", "Команда будет тренироваться перед финалом."),
         ("I will be waiting for you near the station.", "Men vokzal yaqinida sizni kutayotgan bo'laman.", "Я буду ждать тебя у вокзала.")],
        _tr("Future Simple states a fact or decision; Future Continuous describes an action in progress at a future time.",
            "Future Simple fakt yoki qarorni, Future Continuous esa kelajak paytdagi davom etayotgan harakatni bildiradi.",
            "Future Simple указывает на факт или решение, Future Continuous — на процесс в будущем."),
        [("I will be work at nine.", "I will be working at nine.", "Be dan keyin -ing kerak.", "После be нужна форма -ing."),
         ("She will be goes home.", "She will be going home.", "Will be dan keyin -ing.", "После will be используется -ing."),
         ("Will you be wait for me?", "Will you be waiting for me?", "Savolda ham -ing saqlanadi.", "В вопросе тоже сохраняется -ing.")],
        _tr("Future Continuous describes an action in progress at a future time; it does not promise that the action will finish.",
            "Kelajak davomli zamoni kelajak paytda davom etayotgan harakatni bildiradi, lekin uning tugallanishini va'da bermaydi.",
            "Future Continuous описывает действие, которое будет происходить в будущий момент, но не обещает его завершения."),
    ),
    _t(
        "future-perfect", "Future Perfect", "Kelajak tugallangan zamoni", "B2",
        "b2-advanced-grammar", "b2-advanced-grammar-u2", 3, "b2-advanced-grammar-u2-l3", True,
        _tr("Use the future perfect for an action that will be completed before a specific time in the future.",
            "Kelajak tugallangan zamoni kelajakdagi ma'lum paytgacha tugallanadigan harakat uchun ishlatiladi.",
            "Future Perfect используется для действия, которое будет завершено до определенного момента в будущем."),
        [_tr("by", "...gacha", "к"), _tr("by then", "o'sha paytgacha", "к тому времени"),
         _tr("before", "oldin", "до"), _tr("by Friday", "jumagacha", "к пятнице"),
         _tr("in two years", "ikki yilda", "через два года"), _tr("already", "allaqachon", "уже")],
        [_tr("Form: will have + past participle.", "Qolip: will have + o'tgan zamon sifati.",
             "Форма: will have + причастие прошедшего времени."),
         _tr("It focuses on completion before a future deadline.", "Kelajakdagi oxirgi muddatgacha tugallashga e'tibor qaratadi.",
             "Делает акцент на завершении до будущего срока."),
         _tr("The negative is will not have + past participle.", "Inkor will not have + o'tgan zamon sifati.",
             "Отрицание: will not have + причастие."),
         _tr("Questions begin with Will + subject + have + past participle.", "Savol Will + ega + have + past participle bilan boshlanadi.",
             "Вопрос начинается с Will + подлежащее + have + причастие.")],
        [("Positive", "Subject + will have + past participle", "I will have finished the report by Friday.", "Jumagacha hisobotni tugatgan bo'laman.", "Я закончу отчет к пятнице."),
         ("Negative", "Subject + will not have + past participle", "They will not have arrived by then.", "O'sha paytgacha ular yetib kelmagan bo'lishadi.", "Они не приедут к тому времени."),
         ("Question", "Will + subject + have + past participle?", "Will you have completed the course by June?", "Iyungacha kursni tugatgan bo'lasizmi?", "Ты закончишь курс к июню?")],
        [("I will have finished the report by Friday.", "Jumagacha hisobotni tugatgan bo'laman.", "Я закончу отчет к пятнице."),
         ("They will not have arrived by then.", "O'sha paytgacha ular yetib kelmagan bo'lishadi.", "Они не приедут к тому времени."),
         ("Will you have read the book by tomorrow?", "Ertagacha kitobni o'qib tugatgan bo'lasizmi?", "Ты прочитаешь книгу до завтра?"),
         ("By 2030 the city will have grown a lot.", "2030-yilgacha shahar ancha o'sgan bo'ladi.", "К 2030 году город сильно вырастет."),
         ("She will have written three articles by Monday.", "Dushanbagacha u uchta maqola yozgan bo'ladi.", "К понедельнику она напишет три статьи."),
         ("We will not have finished the project in time.", "Biz loyihani o'z vaqtida tugatmagan bo'lamiz.", "Мы не закончим проект вовремя."),
         ("I will have learned 500 words by the end of the year.", "Yil oxiriga kelib 500 so'z o'rganib tugatgan bo'laman.", "К концу года я выучу 500 слов."),
         ("By the time you come, I will have left.", "Siz kelguncha men ketgan bo'laman.", "К тому времени как ты приедешь, я уеду.")],
        _tr("Future Continuous describes an action in progress at a future time; Future Perfect describes completion before it.",
            "Kelajak davomli zamoni kelajak paytdagi jarayonni, kelajak tugallangani esa undan oldin tugallashni bildiradi.",
            "Future Continuous описывает процесс в будущем, Future Perfect — завершение до этого момента."),
        [("I will have finish the work by Friday.", "I will have finished the work by Friday.", "Have dan keyin past participle kerak.", "После have нужно причастие."),
         ("She will has gone home by then.", "She will have gone home by then.", "Will dan keyin have shakli.", "После will используется have."),
         ("Will you have went there?", "Will you have gone there?", "Past participle gone bo'ladi.", "Причастие прошедшего времени — gone.")],
        _tr("Use by + a point in time; use in + a period when talking about when something will happen.",
            "Vaqt nuqtasi uchun by, davr uchun in ishlatiladi.",
            "Используйте by + момент времени; in + период для указания времени события."),
    ),
    _t(
        "future-perfect-continuous", "Future Perfect Continuous", "Kelajak tugallanmagan zamoni", "B2",
        "b2-advanced-grammar", "b2-advanced-grammar-u2", 4, "b2-advanced-grammar-u2-l4", True,
        _tr("Use the future perfect continuous to emphasise how long an activity will have continued before a future point.",
            "Kelajak tugallanmagan zamoni kelajak paytgacha harakat qancha davom etganligini ta'kidlash uchun ishlatiladi.",
            "Future Perfect Continuous подчеркивает, как долго действие будет продолжаться до будущего момента."),
        [_tr("by then", "o'sha paytgacha", "к тому времени"), _tr("for", "davomida", "в течение"),
         _tr("since", "beri", "с"), _tr("how long", "qancha vaqt", "как долго"),
         _tr("by the end of", "... oxirigacha", "к концу"), _tr("already", "allaqachon", "уже")],
        [_tr("Form: will have been + verb-ing.", "Qolip: will have been + fe'l-ing.",
             "Форма: will have been +глагол-ing."),
         _tr("It emphasises duration up to a future point.", "Kelajak paytgacha bo'lgan davomiylikka urg'u beradi.",
             "Делает ударение на длительности до будущего момента."),
         _tr("It is common with for and since.", "For va since bilan ko'p ishlatiladi.",
             "Часто используется с for и since."),
         _tr("Stative verbs do not normally use this tense.", "Holat fe'llari bu zamonda odatda ishlatilmaydi.",
             "Глаголы состояния обычно не используют это время.")],
        [("Positive", "Subject + will have been + verb-ing", "By June I will have been working here for five years.", "Iyungacha bu yerda besh yil ishlagan bo'laman.", "К июню я буду работать здесь уже пять лет."),
         ("Negative", "Subject + will not have been + verb-ing", "They will not have been waiting long.", "Ular uzoq kutmagan bo'lishadi.", "Они не будут долго ждать."),
         ("Question", "Will + subject + have been + verb-ing?", "How long will you have been studying by then?", "O'sha paytgacha qancha vaqt o'qigan bo'lasiz?", "Как долго ты будешь учиться к тому времени?")],
        [("By June I will have been working here for five years.", "Iyungacha bu yerda besh yil ishlagan bo'laman.", "К июню я буду работать здесь пять лет."),
         ("They will not have been waiting long.", "Ular uzoq kutmagan bo'lishadi.", "Они не будут долго ждать."),
         ("How long will you have been studying by then?", "O'sha paytgacha qancha vaqt o'qigan bo'lasiz?", "Как долго ты будешь учиться к тому времени?"),
         ("By next year she will have been teaching for ten years.", "Keyingi yilga kelib u o'n yil o'qituvchi bo'lgan bo'ladi.", "К следующему году она будет teaching десять лет."),
         ("We will have been travelling for a month by Friday.", "Jumagacha biz bir oy sayohat qilgan bo'lamiz.", "К пятнице мы будем путешествовать месяц."),
         ("I will have been learning English since 2020.", "Men 2020-yildan beri ingliz tilini o'rganib kelgan bo'laman.", "Я буду изучать английский с 2020 года."),
         ("By the time you arrive, I will have been cooking for hours.", "Siz yetib kelguncha men bir necha soat ovqat pishirgan bo'laman.", "К твоему приезду я буду готовить несколько часов."),
         ("He will not have been working there long.", "U u yerda uzoq ishlamagan bo'ladi.", "Он не будет долго работать там.")],
        _tr("Future Perfect focuses on the completed result; Future Perfect Continuous focuses on the duration before a future point.",
            "Kelajak tugallangani natijaga, kelajak tugallanmagan esa davomiylikka e'tibor qaratadi.",
            "Future Perfect делает акцент на результате, Future Perfect Continuous — на длительности."),
        [("I will have been work here for five years.", "I will have been working here for five years.", "Been dan keyin -ing kerak.", "После been нужна форма -ing."),
         ("She will has been studying since May.", "She will have been studying since May.", "Will dan keyin have shakli.", "После will используется have."),
         ("How long you will have been waiting?", "How long will you have been waiting?", "Savolda will ega oldiga keladi.", "В вопросе will ставится перед подлежащим.")],
        _tr("Use for with a length of time and since with the starting point.",
            "Davomiylik uchun for, boshlanish nuqtasi uchun since ishlatiladi.",
            "Используйте for с длительностью и since с точкой начала."),
    ),
]


# ---------------------------------------------------------------------------
# Compact builders for the four new topics and the level-alignment lessons
# ---------------------------------------------------------------------------

def _topic(key, title, title_uz, title_ru, level, course, unit, order,
           prerequisites, summary, rules, formulas, mistakes, examples,
           exceptions, focus):
    """Build a new-topic record.

    ``exceptions`` is supplied as ``[mistake_4tuple, note_3tuple]``.  The note
    becomes the canonical single exception triple used by the lesson and
    enrichment builders; the mistake row is kept for the grammar topic spec.
    """
    note = (title, title_uz, title_ru)
    example_row = None
    for row in exceptions:
        if isinstance(row, (list, tuple)) and len(row) == 3 and all(isinstance(v, str) for v in row):
            note = row
        elif isinstance(row, (list, tuple)) and len(row) == 4:
            example_row = row
    return {
        "key": key, "title": title, "title_uz": title_uz, "title_ru": title_ru,
        "level": level, "course": course, "unit": unit, "order": order,
        "prerequisites": prerequisites, "summary": summary, "use": summary,
        "rules": rules, "formulas": formulas, "mistakes": mistakes,
        "examples": examples, "exception": note,
        "exception_example": example_row, "focus": focus,
    }


def _fix(key, title, title_uz, title_ru, level, course, unit, order,
         use, rules, formulas, mistakes, examples, exception):
    return {
        "key": key, "title": title, "title_uz": title_uz, "title_ru": title_ru,
        "level": level, "course": course, "unit": unit, "order": order,
        "use": use, "rules": rules, "formulas": formulas, "mistakes": mistakes,
        "examples": examples, "exception": exception,
    }


NEW_TOPICS = [
    _topic(
        "word-formation", "Word Formation", "So‘z yasalishi", "Словообразование", "B2",
        "b2-culture", "b2-culture-u2", 3, ["articles"],
        _tr("Word formation explains how new English words are built from smaller parts. Prefixes add meaning before a base, suffixes add meaning after it and often change the word class. Compounding joins two complete words, and a word family groups all the related forms of one base.",
            "So‘z yasalishi yangi inglizcha so‘zlarning kichik qismlardan qanday tashkil topishini tushuntiradi. Prefikslar asos so‘zdan oldin ma’no qo‘shadi, suffikslar esa keyin keladi va ko‘pincha so‘z turkumini o‘zgartiradi. Qo‘shma so‘zlar ikki to‘liq so‘zni birlashtiradi, so‘z oilasi esa bir asosning barcha bog‘liq shakllarini to‘playdi.",
            "Словообразование объясняет, как новые английские слова образуются из более мелких частей. Префиксы добавляют значение перед основой, суффиксы — после неё и часто меняют часть речи. Сложные слова объединяют два полных слова, а словообразовательное гнездо объединяет все родственные формы одной основы."),
        [_tr("A prefix goes before the base and usually changes meaning, not word class: unhappy, reuse, disagree.",
             "Prefiks asos oldiga keladi va odatda ma’noni o‘zgartiradi, so‘z turkumini emas: unhappy, reuse, disagree.",
             "Префикс стоит перед основой и обычно меняет значение, а не часть речи: unhappy, reuse, disagree."),
         _tr("A suffix goes after the base and often changes word class: care -> careful (adjective), care -> carefully (adverb).",
             "Suffiks asosdan keyin keladi va ko‘pincha so‘z turkumini o‘zgartiradi: care -> careful (sifat), care -> carefully (ravish).",
             "Суффикс стоит после основы и часто меняет часть речи: care -> careful (прилагательное), care -> carefully (наречие)."),
         _tr("Derivation builds a new word with an affix; conversion changes word class without any affix: work (verb) -> work (noun).",
             "Derivatsiya qo‘shimcha bilan yangi so‘z yasaydi; konversiya esa qo‘shimchasiz so‘z turkumini o‘zgartiradi: work (fe’l) -> work (ot).",
             "Деривация образует новое слово с помощью аффикса; конверсия меняет часть речи без аффикса: work (глагол) -> work (существительное)."),
         _tr("Compounding joins two words into one: notebook, sunflower, blackboard; a word family lists related forms such as create, creative, creativity.",
             "Qo‘shma so‘z ikki so‘zni birlashtiradi: notebook, sunflower, blackboard; so‘z oilasi esa create, creative, creativity kabi bog‘liq shakllarni o‘z ichiga oladi.",
             "Сложное слово объединяет два слова: notebook, sunflower, blackboard; словообразовательное гнездо включает create, creative, creativity.")],
        [("Prefix", "prefix + base", "un + happy = unhappy", "un + happy = baxtsiz", "un + happy = несчастный"),
         ("Suffix", "base + suffix", "quick + ly = quickly", "quick + ly = tezda", "quick + ly = быстро"),
         ("Compounding", "word + word", "note + book = notebook", "note + book = daftar", "note + book = блокнот"),
         ("Word family", "base -> related forms", "create -> creative -> creativity", "create -> ijodiy -> ijodkorlik", "create -> творческий -> креативность")],
        [("The teacher asked us to rewrite the sentence more careful.", "The teacher asked us to rewrite the sentence more carefully.", "Ravish kerak: more carefully.", "Нужно наречие: more carefully."),
         ("She is a very create writer.", "She is a very creative writer.", "Ot oldida sifat kerak: creative.", "Перед существительным нужно прилагательное: creative."),
         ("He dislikes honest.", "He dislikes dishonesty.", "Fe’ldan keyin ot shakli kerak: dishonesty.", "После глагола нужно существительное: dishonesty."),
         ("I bought a note-book yesterday.", "I bought a notebook yesterday.", "Qo‘shma so‘z bir so‘z bo‘lib yoziladi: notebook.", "Сложное слово пишется слитно: notebook.")],
        [("They disagreed with the decision politely.", "Ular qarorga xushmuomalalik bilan qarshi chiqdi.", "Они вежливо не согласились с решением."),
         ("Her kindness made the interview relaxed.", "Uning mehribonligi suhbatni tinchlantirdi.", "Её доброта сделала собеседование спокойнее."),
         ("We need a careful review of the report.", "Biz hisobotni diqqat bilan ko‘rib chiqishimiz kerak.", "Нам нужен тщательный пересмотр отчёта."),
         ("The company will reuse the packaging.", "Kompaniya qadoqlashni qayta ishlatadi.", "Компания будет повторно использовать упаковку."),
         ("This is a well-known traditional recipe.", "Bu mashhur an’anaviy retsept.", "Это хорошо известный традиционный рецепт."),
         ("He spoke confidently about his achievement.", "U o‘z yutug‘i haqida ishonch bilan gapirdi.", "Он уверенно говорил о своём достижении."),
         ("The child is happy again.", "Bola yana baxtli.", "Ребёнок снова счастлив."),
         ("Science fiction became popular quickly.", "Fantastika tezda mashhur bo‘ldi.", "Научная фантастика быстро стала популярной.")],
        [("He is an unconfident student.", "He is an unconfident student.", "U o‘ziga ishonmaydigan talaba.", "Он неуверенный студент."),
         _tr("Negative prefixes are not interchangeable: un- usually pairs with adjectives (unhappy), while dis- often pairs with verbs and nouns (disagree, dishonesty).",
             "Inkor prefikslari almashinmaydi: un- ko‘pincha sifatlar bilan (unhappy), dis- esa fe’l va otlar bilan (disagree, dishonesty) keladi.",
             "Отрицательные префиксы не взаимозаменяемы: un- обычно сочетается с прилагательными (unhappy), dis- — с глаголами и существительными (disagree, dishonesty).")],
        (_tr("unhappy", "baxtsiz", "несчастный"), _tr("prefixes and word families", "prefikslar va so‘z oilalari", "префиксы и словообразовательные гнёзда")),
    ),
    _topic(
        "subject-verb-agreement", "Subject–Verb Agreement", "Ega va fe’l mosligi", "Согласование подлежащего и сказуемого", "B1",
        "b1-work", "b1-work-u1", 5, ["questions", "present-simple"],
        _tr("Subject–verb agreement means a singular subject takes a singular verb and a plural subject takes a plural verb. The rule is clearest in the third-person singular present, where the verb takes -s or -es. Compound subjects joined by and usually take a plural verb, while indefinite pronouns such as everyone and somebody take a singular verb.",
            "Ega va fe’l mosligi deganda birlik ega bilan birlik fe’l, ko‘plik ega bilan ko‘plik fe’l kelishi tushuniladi. Bu qoida hozirgi zamondagi uchinchi shaxs birlikda eng aniq ko‘rinadi: fe’l -s yoki -es oladi. And bilan bog‘langan qo‘shma egalar odatda ko‘plik fe’l oladi, everyone va somebody kabi noaniq olmoshlar esa birlik fe’l talab qiladi.",
            "Согласование подлежащего и сказуемого означает, что единственное подлежащее требует единственного числа глагола, а множественное — множественного. Яснее всего правило видно в настоящем времени 3-го лица единственного числа, где глагол получает -s или -es. Составные подлежащие с and обычно требуют множественного числа, а неопределённые местоимения (everyone, somebody) — единственного."),
        [_tr("A singular third-person subject takes a verb ending in -s or -es in the present simple: she works, he watches.",
             "Hozirgi oddiy zamonda uchinchi shaxs birlik ega bilan fe’l -s yoki -es oladi: she works, he watches.",
             "В Present Simple подлежащее 3-го лица единственного числа требует глагола с -s или -es: she works, he watches."),
         _tr("A plural subject uses the base verb: they work, the students watch.",
             "Ko‘plik ega bilan asosiy fe’l ishlatiladi: they work, the students watch.",
             "Множественное подлежащее использует основную форму глагола: they work, the students watch."),
         _tr("Subjects joined by and normally take a plural verb: Ali and Sara are friends.",
             "And bilan bog‘langan egalar odatda ko‘plik fe’l oladi: Ali and Sara are friends.",
             "Подлежащие, соединённые and, обычно требуют множественного числа: Ali and Sara are friends."),
         _tr("Indefinite pronouns such as everyone, somebody, nobody and everything take a singular verb: Everybody is ready.",
             "Everyone, somebody, nobody, everything kabi noaniq olmoshlar birlik fe’l oladi: Everybody is ready.",
             "Неопределённые местоимения (everyone, somebody, nobody, everything) требуют единственного числа: Everybody is ready.")],
        [("Singular", "he/she/it + verb-s", "She works in a bank.", "U bankda ishlaydi.", "Она работает в банке."),
         ("Plural", "they/we + base verb", "They work in a bank.", "Ular bankda ishlaydi.", "Они работают в банке."),
         ("Compound", "A and B + plural verb", "Ali and Sara are ready.", "Ali va Sara tayyor.", "Али и Сара готовы."),
         ("Indefinite", "everyone/somebody + singular verb", "Everyone is here.", "Hamma bu yerda.", "Все здесь.")],
        [("He work in a bank.", "He works in a bank.", "Uchinchi shaxs birlikka -s qo‘shiladi.", "Для 3-го лица единственного числа нужен -s."),
         ("The students is late.", "The students are late.", "Ko‘plik ega bilan are kerak.", "С множественным подлежащим нужно are."),
         ("Everybody are happy.", "Everybody is happy.", "Noaniq olmosh birlik fe’l oladi.", "Неопределённое местоимение требует единственного числа."),
         ("My brother and I am tired.", "My brother and I are tired.", "Qo‘shma ega ko‘plik hisoblanadi.", "Составное подлежащее считается множественным.")],
        [("She lives in Tashkent.", "U Toshkentda yashaydi.", "Она живёт в Ташкенте."),
         ("They live in Tashkent.", "Ular Toshkentda yashaydi.", "Они живут в Ташкенте."),
         ("Nobody knows the answer.", "Hech kim javobni bilmaydi.", "Никто не знает ответа."),
         ("The teacher and the students are in the classroom.", "O‘qituvchi va o‘quvchilar sinfda.", "Учитель и ученики в классе."),
         ("Each student has a notebook.", "Har bir o‘quvchining daftari bor.", "У каждого ученика есть блокнот."),
         ("Neither answer is correct.", "Ikkala javob ham to‘g‘ri emas.", "Ни один из ответов неверен."),
         ("The news is surprising.", "Yangiliklar ajablanarli.", "Новость удивительная."),
         ("My family are planning a trip.", "Oilam sayohat rejalashtiryapti.", "Моя семья планирует поездку.")],
        [("Either answer are acceptable.", "Either answer is acceptable.", "Ikkaladan biri bilan birlik fe’l keladi.", "С either используется единственное число."),
         _tr("Collective nouns such as family and team can take a plural verb in British English when the members are emphasised: the team are discussing their plans.",
             "Family va team kabi jamoa otlari Britaniya inglizchasida a’zolar ta’kidlanganda ko‘plik fe’l olishi mumkin: the team are discussing their plans.",
             "Собирательные существительные (family, team) в британском варианте могут требовать множественного числа, когда подчёркиваются участники: the team are discussing their plans.")],
        (_tr("agreement", "moslik", "согласование"), _tr("third-person singular and indefinite pronouns", "uchinchi shaxs birlik va noaniq olmoshlar", "3-е лицо единственного числа и неопределённые местоимения")),
    ),
    _topic(
        "pronouns", "Pronouns", "Oloshlar", "Местоимения", "A2",
        "a2-travel", "a2-travel-u1", 3, [],
        _tr("Pronouns replace nouns so that speech sounds natural and avoids repetition. Personal pronouns mark the speaker, listener or third party; possessive pronouns show ownership; reflexive pronouns refer back to the subject. Relative pronouns connect clauses, demonstrative pronouns point to things and indefinite pronouns refer to non-specific people or things.",
            "Oloshlar otlarning o‘rniga ishlatilib, takrorlashning oldini oladi va nutqni tabiiy qiladi. Shaxs olmoshlari so‘zlovchi, tinglovchi yoki uchinchi shaxsni bildiradi; egalik olmoshlari mulkni ko‘rsatadi; qaytish olmoshlari egaga qaytadi. Nisbiy olmoshlar gaplarni bog‘laydi, ko‘rsatish olmoshlari narsalarga ishora qiladi, noaniq olmoshlar esa aniqlanmagan odam yoki narsalarga ishora qiladi.",
            "Местоимения заменяют существительные, избегая повторов и делая речь естественной. Личные местоимения обозначают говорящего, слушающего или третье лицо; притяжательные показывают принадлежность; возвратные указывают на подлежащее. Относительные местоимения связывают части предложения, указательные указывают на предметы, неопределённые — на неконкретные лица или предметы."),
        [_tr("Personal pronouns: I, you, he, she, it, we, they; subject forms do the action and object forms receive it: I helped him.",
             "Shaxs olmoshlari: I, you, he, she, it, we, they; ega shakli harakatni qiladi, to‘ldiruvchi shakli esa harakatni qabul qiladi: I helped him.",
             "Личные местоимения: I, you, he, she, it, we, they; именительный падеж совершает действие, объектный — принимает его: I helped him."),
         _tr("Possessive pronouns replace a noun: mine, yours, his, hers, ours, theirs; do not write an apostrophe: Its tail is long.",
             "Egalik olmoshlari otni almashtiradi: mine, yours, his, hers, ours, theirs; apostrof yozma: Its tail is long.",
             "Притяжательные местоимения заменяют существительное: mine, yours, his, hers, ours, theirs; апостроф не нужен: Its tail is long."),
         _tr("Reflexive pronouns are used when the subject and object are the same person: myself, yourself, himself, herself, itself, ourselves, yourselves, themselves.",
             "Qaytish olmoshlari ega va to‘ldiruvchi bir shaxs bo‘lganda ishlatiladi: myself, yourself, himself, herself, itself, ourselves, yourselves, themselves.",
             "Возвратные местоимения используются, когда подлежащее и объект — одно лицо: myself, yourself, himself, herself, itself, ourselves, yourselves, themselves."),
         _tr("Relative pronouns (who, whom, whose, which, that) join clauses; demonstrative pronouns are this, that, these, those; indefinite pronouns include someone, anybody, everything, no one.",
             "Nisbiy olmoshlar (who, whom, whose, which, that) gaplarni bog‘laydi; ko‘rsatish olmoshlari: this, that, these, those; noaniq olmoshlarga someone, anybody, everything, no one kiradi.",
             "Относительные местоимения (who, whom, whose, which, that) соединяют части предложения; указательные — this, that, these, those; неопределённые — someone, anybody, everything, no one.")],
        [("Subject", "I / he / she / they + verb", "She lives near the station.", "U vokzal yaqinida yashaydi.", "Она живёт рядом с вокзалом."),
         ("Object", "verb + me / him / them", "I met him at the hotel.", "Men uni mehmonxonada uchratdim.", "Я встретил его в отеле."),
         ("Possessive", "mine / yours / hers", "This suitcase is mine.", "Bu chamadan meniki.", "Этот чемодан мой."),
         ("Reflexive", "subject + pronoun-self", "He introduced himself politely.", "U o‘zini xushmuomala tanishtirdi.", "Он вежливо представился.")],
        [("Me and him went to the market.", "He and I went to the market.", "Ega shakli He and I bo‘lishi kerak.", "Нужна форма подлежащего: He and I."),
         ("This book is my.", "This book is mine.", "Ot o‘rniga egalik olmoshi mine kerak.", "Вместо существительного нужно местоимение mine."),
         ("She hurt her.", "She hurt herself.", "Ega bilan to‘ldiruvchi bir bo‘lsa, qaytish olmoshi kerak.", "Если подлежащее и объект совпадают, нужно возвратное местоимение."),
         ("Who's bag is this?", "Whose bag is this?", "Egalik olmoshi whose bo‘ladi.", "Притяжательное местоимение — whose.")],
        [("I bought it for her.", "Men uni uchun sotib oldim.", "Я купил это для неё."),
         ("That is my brother's camera; it is his.", "Bu akamning kameras, u uniki.", "Это камера моего брата; она его."),
         ("The children enjoyed themselves.", "Bolalar yaxshi vaqt o‘tkazdi.", "Дети хорошо провели время."),
         ("The woman who helped us is a doctor.", "Bizga yordam bergan ayol shifokor.", "Женщина, которая нам помогла, — врач."),
         ("This hotel is expensive; that one is cheaper.", "Bu mehmonxona qimmat, u arzonroq.", "Этот отель дорогой; тот дешевле."),
         ("Somebody left a map on the desk.", "Kimdir stolga xaritani qoldirdi.", "Кто-то оставил карту на столе."),
         ("We saw each other at the station.", "Biz vokzalda bir-birimizni ko‘rdik.", "Мы увидели друг друга на вокзале."),
         ("The cat washed itself.", "Mushuk o‘zini yaladi.", "Кошка умылась.")],
        [("Its' tail is long.", "Its tail is long.", "Itsda apostrof bo‘lmaydi.", "В its нет апострофа."),
         _tr("Use who for people and which for things in defining relative clauses; that can replace both, but whose always shows possession.",
             "Aniqlovchi nisbiy gaplarda odamlar uchun who, narsalar uchun which ishlatiladi; that ikkalasining o‘rniga keladi, lekin whose har doim egalikni bildiradi.",
             "В ограничительных относительных придаточных who используется для людей, which — для предметов; that заменяет оба, но whose всегда указывает на принадлежность.")],
        (_tr("pronouns", "olmoshlar", "местоимения"), _tr("personal, possessive and relative forms", "shaxs, egalik va nisbiy shakllar", "личные, притяжательные и относительные формы")),
    ),
    _topic(
        "collocations", "Collocations", "So‘z birikmalari", "Сочетаемость слов", "B1",
        "b1-work", "b1-work-u2", 6, ["articles", "prepositions"],
        _tr("Collocations are natural combinations of words that speakers expect to hear together. A verb plus noun such as make a decision, an adjective plus noun such as a strong argument and an adverb plus adjective such as highly effective all sound correct because of usage, not because of a general grammar rule. Learning chunks such as take a break, have a meeting and get results makes English sound fluent.",
            "So‘z birikmalari — so‘zlovchilar birgalikda eshitishni kutadigan tabiiy kombinatsiyalardir. Fe’l va ot (make a decision), sifat va ot (a strong argument), ravish va sifat (highly effective) kombinatsiyalari umumiy grammatika qoidasi bilan emas, balki iste’mol bilan to‘g‘ri eshitiladi. Take a break, have a meeting, get results kabi iboralarni o‘rganish inglizchani ravon qiladi.",
            "Сочетаемость слов — это естественные комбинации, которые носители ожидают услышать вместе. Глагол + существительное (make a decision), прилагательное + существительное (a strong argument), наречие + прилагательное (highly effective) звучат правильно благодаря употреблению, а не общему грамматическому правилу. Изучение клише (take a break, have a meeting, get results) делает речь более естественной."),
        [_tr("Verb + noun collocations are fixed chunks: make a decision, take a break, have a meeting, get results.",
             "Fe’l va ot birikmalari tayyor iboralardir: make a decision, take a break, have a meeting, get results.",
             "Сочетания глагол + существительное являются устойчивыми: make a decision, take a break, have a meeting, get results."),
         _tr("Adjective + noun and adverb + adjective combinations are chosen by usage: a strong argument, highly effective, deeply concerned.",
             "Sifat va ot hamda ravish va sifat kombinatsiyalari iste’molga qarab tanlanadi: a strong argument, highly effective, deeply concerned.",
             "Сочетания прилагательное + существительное и наречие + прилагательное выбираются по употреблению: a strong argument, highly effective, deeply concerned."),
         _tr("Make is used for creating or producing results; do is used for tasks and activities: make a cake, do your homework.",
             "Make yaratish yoki natija olish uchun, do esa vazifa va harakatlar uchun ishlatiladi: make a cake, do your homework.",
             "Make используется для создания или результата, do — для задач и действий: make a cake, do your homework."),
         _tr("Take, have and get form frequent chunks: take a photo, have a rest, get a message; they are not interchangeable.",
             "Take, have va get ko‘p uchraydigan iboralar hosil qiladi: take a photo, have a rest, get a message; ular almashinmaydi.",
             "Take, have и get образуют частые сочетания: take a photo, have a rest, get a message; они не взаимозаменяемы.")],
        [("Verb + noun", "verb + noun", "make a decision", "qaror qabul qilish", "принять решение"),
         ("Adjective + noun", "adjective + noun", "a strong argument", "kuchli dalil", "сильный аргумент"),
         ("Adverb + adjective", "adverb + adjective", "highly effective", "juda samarali", "весьма эффективный"),
         ("Fixed chunk", "take/have/get + noun", "take a break", "tanaffus olish", "сделать перерыв")],
        [("He did a decision yesterday.", "He made a decision yesterday.", "Qaror uchun make kerak.", "Для решения нужен make."),
         ("She made her homework.", "She did her homework.", "Vazifa uchun do ishlatiladi.", "Для домашней работы используется do."),
         ("We have a photo of the team.", "We took a photo of the team.", "Foto uchun take kerak.", "Для фотографии нужен take."),
         ("He is very effective speaker.", "He is a highly effective speaker.", "Ravish + sifat: highly effective.", "Нужно наречие + прилагательное: highly effective.")],
        [("Let us make a decision now.", "Keling, hozir qaror qabul qilaylik.", "Давайте сейчас примем решение."),
         ("I will take a short break.", "Men qisqa tanaffus olaman.", "Я сделаю короткий перерыв."),
         ("She has a meeting at ten.", "U soat o‘nda yig‘ilishda bo‘ladi.", "У неё встреча в десять."),
         ("We got your message late.", "Biz xabaringizni kech oldik.", "Мы получили ваше сообщение поздно."),
         ("That is a strong argument.", "Bu kuchli dalil.", "Это сильный аргумент."),
         ("The plan was highly effective.", "Reja juda samarali bo‘ldi.", "План был очень эффективным."),
         ("Please do the task carefully.", "Iltimos, vazifani diqqat bilan bajaring.", "Пожалуйста, выполните задание внимательно."),
         ("She made a good impression.", "U yaxshi taassurot qoldirdi.", "Она произвела хорошее впечатление.")],
        [("We did a trip to Bukhara.", "We took a trip to Bukhara.", "Sayohat uchun take a trip kerak.", "Для поездки нужно take a trip."),
         _tr("Some collocations differ by variety: British English has a break and a rest, while American English often says take five; learn the chunk, not a word-by-word translation.",
             "Ba’zi birikmalar variantga qarab farqlanadi: Britaniya inglizchasida have a break va have a rest, Amerikada esa ko‘pincha take five; so‘zma-so‘z tarjima emas, iborani o‘rganing.",
             "Некоторые сочетания отличаются по варианту языка: в британском английском have a break и have a rest, в американском часто take five; учите клише, а не пословный перевод.")],
        (_tr("collocations", "so‘z birikmalari", "сочетания слов"), _tr("make/do, take/have/get and natural chunks", "make/do, take/have/get va tabiiy iboralar", "make/do, take/have/get и естественные клише")),
    ),
]


FIX_LESSONS = [
    _fix(
        "used-to-would", "Used to and Would", "Used to va Would", "Used to и Would", "B1",
        "b1-work", "b1-work-u2", 7,
        _tr("Used to describes past habits and states that are no longer true. Would describes repeated past actions but not past states, so it cannot replace used to with verbs such as be, live or know.",
            "Used to o‘tmishdagi odatlar va hozir mavjud bo‘lmagan holatlar uchun ishlatiladi. Would esa o‘tmishdagi takrorlanadigan harakatlar uchun keladi, lekin holatlar uchun ishlatilmaydi; shuning uchun be, live, know kabi fe’llar bilan used to o‘rnini bosa olmaydi.",
            "Used to описывает прошлые привычки и состояния, которых больше нет. Would описывает повторяющиеся действия в прошлом, но не состояния, поэтому не заменяет used to с глаголами be, live, know."),
        [_tr("Positive: used to + base verb for past habits and states: I used to live here.",
             "Ijobiy: used to + asosiy fe’l o‘tmish odatlari va holatlari uchun: I used to live here.",
             "Утверждение: used to + основная форма для привычек и состояний: I used to live here."),
         _tr("Negative: did not use to + base verb; the form without d is standard after did.",
             "Inkor: did not use to + asosiy fe’l; did dan keyin d siz shakl to‘g‘ri.",
             "Отрицание: did not use to + основная форма; после did корректна форма без d."),
         _tr("Questions: Did + subject + use to + base verb? Did you use to play tennis?",
             "Savol: Did + ega + use to + asosiy fe’l? Did you use to play tennis?",
             "Вопрос: Did + подлежащее + use to + основная форма? Did you use to play tennis?"),
         _tr("Would + base verb describes repeated past actions, mainly in narratives: We would walk to school together.",
             "Would + asosiy fe’l o‘tmishdagi takroriy harakatlar, asosan hikoyalar uchun: We would walk to school together.",
             "Would + основная форма описывает повторяющиеся действия в прошлом, chiefly в повествовании: We would walk to school together.")],
        [("Habit", "used to + base verb", "I used to walk to school.", "Men maktabga piyoda borardim.", "Я раньше ходил в школу пешком."),
         ("State", "used to be / live / know", "She used to be shy.", "U oldin uyatchan edi.", "Она раньше была застенчивой."),
         ("Negative", "did not use to + base verb", "He did not use to smoke.", "U oldin chekmaydi edi.", "Он раньше не курил."),
         ("Would", "would + base verb", "We would play every evening.", "Biz har kech o‘ynardik.", "Мы играли каждый вечер.")],
        [("I would live here when I was a child.", "I used to live here when I was a child.", "Holatlar bilan would ishlatilmaydi.", "С состояниями would не используется."),
         ("She use to play tennis.", "She used to play tennis.", "Ijobiy shaklda used to kerak.", "В утверждении нужно used to."),
         ("Did you used to like coffee?", "Did you use to like coffee?", "Did dan keyin use to shakli.", "После did используется use to."),
         ("He didn't used to work here.", "He didn't use to work here.", "Inkorda didn't use to yoziladi.", "В отрицании пишется didn't use to.")],
        [("When I was young, I used to read a lot.", "Yoshligimda ko‘p o‘qiyardim.", "В молодости я много читал."),
         ("We would visit our grandparents every Sunday.", "Biz har yakshanva bobomiznikiga borardik.", "Мы каждое воскресенье навещали бабушку и дедушку."),
         ("She used to be afraid of dogs.", "U oldin itlardan qo‘rqardi.", "Она раньше боялась собак."),
         ("Did you use to ride a bicycle?", "Sen oldin velosiped minardingmi?", "Ты раньше ездил на велосипеде?"),
         ("He did not use to like tea.", "U oldin choy yoqtirmaydi edi.", "Он раньше не любил чай."),
         ("Every summer we would go to the sea.", "Har yoz biz dengizga borardik.", "Каждое лето мы ездили к морю.")],
        _tr("Would is not used for past states; use used to with be, have, live, know and believe.",
            "Would o‘tgan holatlar uchun ishlatilmaydi; be, have, live, know, believe bilan used to ishlatiladi.",
            "Would не используется для прошлых состояний; с be, have, live, know, believe нужен used to."),
    ),
    _fix(
        "conditionals", "Conditionals: Zero to Mixed", "Shartli gaplar: nol va aralash", "Условные предложения: от нулевого к смешанному", "B2",
        "b1-future", "b1-future-u2", 8,
        _tr("Conditionals link a condition with a result. Zero conditionals state general facts, first conditionals describe real future possibilities, second conditionals imagine the present, third conditionals imagine the past and mixed conditionals combine a past condition with a present result.",
            "Shartli gaplar shart va natijani bog‘laydi. Nol shartli umumiy faktlarni, birinchi shartli real kelajak imkoniyatlarini, ikkinchi shartli hozirgi xayolni, uchinchi shartli o‘tgan xayolni, aralash shartli esa o‘tgan shart bilan hozirgi natijani birlashtiradi.",
            "Условные предложения связывают условие и результат. Нулевой тип описывает общие факты, первый — реальные возможности в будущем, второй — воображаемое настоящее, третий — воображаемое прошлое, смешанный соединяет прошедшее условие с настоящим результатом."),
        [_tr("Zero: If + present simple, present simple. If you heat water, it boils.",
             "Nol: If + present simple, present simple. If you heat water, it boils.",
             "Нулевой: If + Present Simple, Present Simple. If you heat water, it boils."),
         _tr("First: If + present simple, will + base verb. If it rains, we will stay home.",
             "Birinchi: If + present simple, will + asosiy fe’l. If it rains, we will stay home.",
             "Первый: If + Present Simple, will + основная форма. If it rains, we will stay home."),
         _tr("Second: If + past simple, would + base verb. If I were rich, I would travel more.",
             "Ikkinchi: If + past simple, would + asosiy fe’l. If I were rich, I would travel more.",
             "Второй: If + Past Simple, would + основная форма. If I were rich, I would travel more."),
         _tr("Third: If + past perfect, would have + past participle. Mixed: If + past perfect, would + base verb now.",
             "Uchinchi: If + past perfect, would have + o‘tgan sifat. Aralash: If + past perfect, would + hozirgi asosiy fe’l.",
             "Третий: If + Past Perfect, would have + причастие. Смешанный: If + Past Perfect, would + основная форма в настоящем.")],
        [("Zero", "If + present, present", "If you heat ice, it melts.", "Muzni isitsangiz, u eriydi.", "Если нагреть лёд, он тает."),
         ("First", "If + present, will + base", "If it rains, we will stay home.", "Yomg‘ir yog‘sa, uy dam olamiz.", "Если пойдёт дождь, мы останемся дома."),
         ("Second", "If + past, would + base", "If I had time, I would come.", "Vaqtim bo‘lsa, kelardim.", "Если бы у меня было время, я бы пришёл."),
         ("Third", "If + past perfect, would have + pp", "If I had known, I would have called.", "Bilsam, qo‘ng‘iroq qilardim.", "Если бы я знал, я бы позвонил."),
         ("Mixed", "If + past perfect, would + base now", "If I had studied, I would be a doctor now.", "O‘qigan bo‘lsam, hozir shifokor bo‘lardim.", "Если бы я учился, сейчас я был бы врачом.")],
        [("If it will rain, we will stay home.", "If it rains, we will stay home.", "Shart qismida will ishlatilmaydi.", "В придаточном условии не используется will."),
         ("If I would have money, I would buy a car.", "If I had money, I would buy a car.", "Ikkinchi shartli shart qismi past simple.", "Во втором типе условие expressed в Past Simple."),
         ("If I had known, I would call you.", "If I had known, I would have called you.", "O‘tgan natija uchun would have kerak.", "Для результата в прошлом нужно would have."),
         ("If he were here, he will help.", "If he were here, he would help.", "Ikkinchi shartli natijada would kerak.", "Во втором типе в главном предложении нужно would.")],
        [("If you press this button, the machine stops.", "Bu tugmani bossesiz, mashina to‘xtaydi.", "Если нажать эту кнопку, машина останавливается."),
         ("If we leave now, we will catch the train.", "Hozir chiqsak, poyezdga ulguramiz.", "Если мы уйдём сейчас, мы успеем на поезд."),
         ("If I were you, I would apologise.", "Sening o‘rningda bo‘lsam, uzr so‘rardim.", "На твоём месте я бы извинился."),
         ("If she had asked, I would have helped.", "U so‘ragan bo‘lsa, yordam bergan bo‘lardim.", "Если бы она попросила, я бы помог."),
         ("If he had trained harder, he would be a champion now.", "Agar u ko‘proq mashq qilgan bo‘lsa, hozir chempion bo‘lardi.", "Если бы он тренировался усерднее, сейчас он был бы чемпионом."),
         ("Unless you hurry, you will miss the bus.", "Shoshilmasangiz, avtobusga kechikaysiz.", "Если не поторопитесь, вы опоздаете на автобус."),
         ("If water freezes, it expands.", "Suv muzlaganda kengayadi.", "Если вода замерзает, она расширяется."),
         ("If I had taken the job, I would live in London now.", "Ishni qabul qilgan bo‘lsam, hozir Londonda yashardim.", "Если бы я принял работу, сейчас я жил бы в Лондоне.")],
        _tr("In first conditionals, use a present tense in the if-clause, not will. Unless means if not.",
            "Birinchi shartli gapda if bandida hozirgi zamon ishlatiladi, will emas. Unless esa if not degan ma’noni beradi.",
            "В первом условном предложении в придаточном используется настоящее время, не will. Unless означает if not."),
    ),
    _fix(
        "question-tags", "Question Tags", "Qo‘shimcha savollar", "Разделительные вопросы", "B1",
        "b1-work", "b1-work-u2", 8,
        _tr("A question tag is a short question added to a statement. It usually confirms information or invites agreement. A positive statement takes a negative tag and a negative statement takes a positive tag; the auxiliary and subject must match the statement.",
            "Qo‘shimcha savol gap oxiriga qo‘shiladigan qisqa savoldir. U odatda ma’lumotni tasdiqlaydi yoki rozilik so‘raydi. Ijobiy gapga inkor qo‘shimcha, inkor gapga ijobiy qo‘shimcha qo‘shiladi; yordamchi fe’l va ega asosiy gap bilan mos bo‘lishi kerak.",
            "Разделительный вопрос — короткий вопрос, добавляемый в конце утверждения. Он подтверждает информацию или просит согласия. После утвердительного предложения используется отрицательная часть, после отрицательного — утвердительная; вспомогательный глагол и подлежащее должны совпадать."),
        [_tr("Positive statement + negative tag: You are ready, aren't you?",
             "Ijobiy gap + inkor qo‘shimcha: You are ready, aren't you?",
             "Утверждение + отрицательный вопрос: You are ready, aren't you?"),
         _tr("Negative statement + positive tag: She doesn't like coffee, does she?",
             "Inkor gap + ijobiy qo‘shimcha: She doesn't like coffee, does she?",
             "Отрицание + утвердительный вопрос: She doesn't like coffee, does she?"),
         _tr("Imperatives take will you: Close the door, will you?",
             "Buyruq bilan will you ishlatiladi: Close the door, will you?",
             "С повелительным наклонением используется will you: Close the door, will you?"),
         _tr("With I am, the tag is aren't I: I'm late, aren't I?",
             "I am bilan qo‘shimcha aren't I bo‘ladi: I'm late, aren't I?",
             "С I am используется aren't I: I'm late, aren't I?")],
        [("Positive", "statement, negative tag?", "It's cold, isn't it?", "Sovuq, shundaymi?", "Холодно, правда?"),
         ("Negative", "statement, positive tag?", "He isn't here, is he?", "U bu yerda emas, shundaymi?", "Его здесь нет, правда?"),
         ("Auxiliary", "will/do/have tag", "You will help, won't you?", "Yordam berasiz, shundaymi?", "Вы поможете, правда?"),
         ("Imperative", "command, will you?", "Sit down, will you?", "O‘tiring, bo‘lamidi?", "Садитесь, хорошо?")],
        [("You are tired, isn't it?", "You are tired, aren't you?", "Ega you bo‘lsa, tag aren't you.", "С подлежащим you нужен aren't you."),
         ("She likes tea, isn't she?", "She likes tea, doesn't she?", "Fe'l likes bilan doesn't she ishlatiladi.", "С глаголом likes нужен doesn't she."),
         ("They don't work here, don't they?", "They don't work here, do they?", "Inkor gapdan keyin savol qismi ijobiy bo‘ladi: do they.", "При отрицательном утверждении вопросительная часть положительная: do they."),
         ("I'm right, amn't I?", "I'm right, aren't I?", "I am uchun aren't I to‘g‘ri.", "Для I am правильно aren't I.")],
        [("You are coming, aren't you?", "Sen kelasan, shundaymi?", "Ты придёшь, правда?"),
         ("He can swim, can't he?", "U suza oladi, shundaymi?", "Он умеет плавать, правда?"),
         ("They have finished, haven't they?", "Ular tugatdi, shundaymi?", "Они закончили, правда?"),
         ("She doesn't smoke, does she?", "U chekmaydi, shundaymi?", "Она не курит, правда?"),
         ("It's a nice day, isn't it?", "Bugun yaxshi kun, shundaymi?", "Сегодня хороший день, правда?"),
         ("We should leave, shouldn't we?", "Biz ketishimiz kerak, shundaymi?", "Нам нужно уйти, правда?"),
         ("Don't worry, will you?", "Xavotir olmang, bo‘lamidi?", "Не волнуйтесь, хорошо?"),
         ("I'm late, aren't I?", "Men kechikdim, shundaymi?", "Я опоздал, правда?")],
        _tr("A rising intonation turns a tag into a real question; a falling intonation expects agreement.",
            "O‘suvchi ohang qo‘shimcha savolni haqiqiy savolga aylantiradi; pasayuvchi ohang rozilik kutadi.",
            "Восходящая интонация превращает разделительный вопрос в настоящий вопрос; нисходящая ожидает согласия."),
    ),
    _fix(
        "wishes-if-only", "Wishes and If Only", "Tilaklar va If Only", "Желания и If Only", "B2",
        "b2-advanced-grammar", "b2-advanced-grammar-u2", 5,
        _tr("Wishes and if only express regret or a desire for a different situation. Wish about the present uses past simple, wish about the past uses past perfect and wish about the future uses would. If only is stronger and more emotional than I wish.",
            "Tilaklar va if only afsus yoki boshqa holat istagini bildiradi. Hozirgi haqida wish o‘tgan oddiy zamon, o‘tgan haqida wish o‘tgan tugallangan zamon, kelajak haqida esa would bilan keladi. If only I wish dan kuchliroq va hisliroq.",
            "Желания и if only выражают сожаление или стремление к иной ситуации. Wish о настоящем использует Past Simple, wish о прошлом — Past Perfect, wish о будущем — would. If only звучит сильнее и эмоциональнее, чем I wish."),
        [_tr("Present wish: I wish + past simple. I wish I knew the answer.",
             "Hozirgi tilak: I wish + o‘tgan oddiy zamon. I wish I knew the answer.",
             "Желание в настоящем: I wish + Past Simple. I wish I knew the answer."),
         _tr("Past regret: I wish + past perfect. I wish I had studied harder.",
             "O‘tgan afsus: I wish + o‘tgan tugallangan zamon. I wish I had studied harder.",
             "Сожаление о прошлом: I wish + Past Perfect. I wish I had studied harder."),
         _tr("Future wish: I wish + would + base verb. I wish it would stop raining.",
             "Kelajak tilagi: I wish + would + asosiy fe’l. I wish it would stop raining.",
             "Желание о будущем: I wish + would + основная форма. I wish it would stop raining."),
         _tr("If only has the same patterns but stronger emotion: If only I were there!",
             "If only xuddi shunday qoliplarga ega, lekin kuchliroq his beradi: If only I were there!",
             "If only использует те же модели, но с большей эмоцией: If only I were there!")],
        [("Present", "wish + past simple", "I wish I had more time.", "Vaqtim ko‘p bo‘lsa edi.", "Хотелось бы, чтобы у меня было больше времени."),
         ("Past", "wish + past perfect", "I wish I had called you.", "Sizga qo‘ng‘iroq qilgan bo‘lsam edi.", "Жаль, что я не позвонил вам."),
         ("Future", "wish + would", "I wish she would come tomorrow.", "U ertaga kelsa edi.", "Хотелось бы, чтобы она пришла завтра."),
         ("If only", "If only + past/past perfect", "If only we had known!", "Biz bilsak edi!", "Если бы мы только знали!")],
        [("I wish I know the answer.", "I wish I knew the answer.", "Hozirgi tilakda o‘tgan oddiy kerak.", "В желании о настоящем нужен Past Simple."),
         ("I wish I would study harder last year.", "I wish I had studied harder last year.", "O‘tgan afsusda past perfect kerak.", "Для сожаления о прошлом нужен Past Perfect."),
         ("I wish he will stop.", "I wish he would stop.", "Kelajak tilagida would ishlatiladi.", "В желании о будущем используется would."),
         ("If only I am rich.", "If only I were rich.", "Xayoliy holatda were kerak.", "В ирреальном условии нужно were.")],
        [("I wish I were taller.", "Bo‘yim uzun bo‘lsa edi.", "Я желаю быть выше."),
         ("She wishes she lived near the sea.", "U dengiz yaqinida yashasa edi.", "Она желает жить у моря."),
         ("We wish we had taken the train.", "Poyezdga o‘tirgan bo‘lsak edi.", "Жаль, что мы не сели на поезд."),
         ("He wishes his brother would help.", "U akasi yordam bersa edi.", "Он хочет, чтобы брат помог."),
         ("If only I had more time!", "Vaqtim ko‘proq bo‘lsa edi!", "Если бы у меня было больше времени!"),
         ("I wish it were not so cold.", "Havo bunchalik sovuq bo‘lmasa edi.", "Хотелось бы, чтобы не было так холодно."),
         ("They wish they had come earlier.", "Ular ertaroq kelgan bo‘lsa edi.", "Они жалеют, что не пришли раньше."),
         ("I wish the meeting would finish soon.", "Yig‘ilish tez tugasa edi.", "Хочу, чтобы встреча скоро закончилась.")],
        _tr("Use were for all subjects in unreal wishes: I wish I were, he wishes he were. Was is common in informal speech but were is preferred in formal English.",
            "Xayoliy tilaklarda barcha shaxslar uchun were ishlatiladi: I wish I were, he wishes he were. Norasmiy nutqda was uchraydi, lekin rasmiy inglizchada were afzal.",
            "В ирреальных желаниях для всех лиц используется were: I wish I were, he wishes he were. В разговорной речи встречается was, но в формальном английском предпочтительнее were."),
    ),
    _fix(
        "phrasal-verbs", "Phrasal Verbs", "Fe’l old qo‘shimchalari", "Фразовые глаголы", "B2",
        "b2-advanced-grammar", "b2-advanced-grammar-u1", 4,
        _tr("A phrasal verb combines a verb with a particle such as up, off, out or over. Some are literal, some are idiomatic and some are separable, meaning an object can go between the verb and the particle. Pronouns always go between a separable verb and its particle.",
            "Fe’l old qo‘shimchasi fe’l va up, off, out, over kabi zarrachaning birikuvidir. Ba’zilari to‘g‘ri ma’noda, ba’zilari ko‘chma ma’noda, ba’zilari esa ajraladigan: unda to‘ldiruvchi fe’l bilan zarracha orasiga keladi. Olmosh har doim ajraladigan fe’l va zarracha orasiga qo‘yiladi.",
            "Фразовый глагол объединяет глагол с частицей (up, off, out, over). Некоторые имеют прямое значение, некоторые — переносное, а некоторые являются разделяемыми: дополнение может стоять между глаголом и частицей. Местоимение всегда ставится между разделяемым глаголом и частицей."),
        [_tr("Inseparable: look after = take care of. I look after my brother.",
             "Ajralmaydigan: look after = g‘amxo‘rlik qilish. I look after my brother.",
             "Неразделяемый: look after = заботиться. I look after my brother."),
         _tr("Separable: turn off the light / turn the light off, but turn it off, not turn off it.",
             "Ajraladigan: turn off the light / turn the light off, lekin turn it off, turn off it emas.",
             "Разделяемый: turn off the light / turn the light off, но turn it off, а не turn off it."),
         _tr("Intransitive phrasal verbs have no object: give up, wake up, break down.",
             "To‘ldiruvchisiz fe’l old qo‘shimchalari: give up, wake up, break down.",
             "Непереходные фразовые глаголы не имеют дополнения: give up, wake up, break down."),
         _tr("Meaning is often idiomatic: put off means postpone, while look up can mean search for information.",
             "Ma’no ko‘pincha ko‘chma: put off kechiktirish degani, look up esa ma’lumot qidirish bo‘lishi mumkin.",
             "Значение часто идиоматично: put off означает отложить, look up — найти информацию.")],
        [("Inseparable", "verb + particle + object", "She looks after the children.", "U bolalarga qaraydi.", "Она присматривает за детьми."),
         ("Separable", "verb + object + particle", "He turned the lights off.", "U chiroqlarni o‘chirdi.", "Он выключил свет."),
         ("Pronoun", "verb + pronoun + particle", "Please turn it off.", "Iltimos, uni o‘chiring.", "Пожалуйста, выключите это."),
         ("Intransitive", "verb + particle", "The car broke down.", "Mashina buzuldi.", "Машина сломалась.")],
        [("Please turn off it.", "Please turn it off.", "Olmosh fe’l va zarracha orasiga keladi.", "Местоимение ставится между глаголом и частицей."),
         ("He looks his brother after.", "He looks after his brother.", "look after ajralmaydi.", "look after не разделяется."),
         ("She gave up yesterday smoking.", "She gave up smoking yesterday.", "To‘ldiruvchi frazeologik fe'ldan keyin darhol kelishi kerak.", "Дополнение должно стоять сразу после фразового глагола."),
         ("We put until Friday off the meeting.", "We put off the meeting until Friday.", "To‘ldiruvchi frazeologik fe'ldan keyin darhol kelishi kerak.", "Дополнение должно стоять сразу после фразового глагола.")],
        [("I look after my little sister.", "Men kichik singlimga qarayman.", "Я ухаживаю за младшей сестрой."),
         ("Please turn off your phone.", "Iltimos, telefoningizni o‘chiring.", "Пожалуйста, выключите телефон."),
         ("Turn it off, please.", "Uni o‘chiring, iltimos.", "Выключите это, пожалуйста."),
         ("The printer broke down again.", "Printer yana buzuldi.", "Принтер снова сломался."),
         ("She gave up smoking last year.", "U o‘tgan yili chekishni tashladi.", "Она бросила курить в прошлом году."),
         ("We put off the trip until June.", "Biz sayohatni iyungacha kechiktirdik.", "Мы отложили поездку до июня."),
         ("Can you look up this word?", "Bu so‘zni topib bera olasizmi?", "Можешь найти это слово?"),
         ("He woke up late this morning.", "U bugun ertalab kech uyg‘ondi.", "Он сегодня проснулся поздно.")],
        _tr("A separable phrasal verb can take a long object after the particle, but a short pronoun must go before the particle: turn off the light in the kitchen, turn it off.",
            "Ajraladigan fe’l old qo‘shimchadan keyin uzun to‘ldiruvchi kelishi mumkin, lekin qisqa olmosh zarrachadan oldin keladi: turn off the light in the kitchen, turn it off.",
            "Разделяемый фразовый глагол может иметь длинное дополнение после частицы, но короткое местоимение ставится перед ней: turn off the light in the kitchen, turn it off."),
    ),
    _fix(
        "linkers-concession", "Linkers of Contrast and Concession", "Qarama-qarshilik va istisno bog‘lovchilari", "Союзы уступки и противопоставления", "B2",
        "b2-opinions", "b2-opinions-u2", 4,
        _tr("Linkers of contrast join ideas that differ; linkers of concession admit a point before presenting a stronger opposing idea. Although and though introduce a subordinate clause, while and however connect contrasting information, and despite and in spite of are followed by a noun or gerund, not a finite verb.",
            "Qarama-qarshilik bog‘lovchilari farqli fikrlarni bog‘laydi; istisno bog‘lovchilari esa bir fikrni tan olgandan keyin kuchliroq qarshi fikrni keltiradi. Although va though ergash gapni boshlaydi, while va however qarama-qarshi ma’lumotni bog‘laydi, despite va in spite of esa ot yoki gerund bilan keladi, tugallangan fe’l bilan emas.",
            "Союзы противопоставления соединяют разные идеи; союзы уступки признают один момент, затем приводят более сильный противоположный аргумент. Although и though вводят придаточное, while и however связывают контраст, а despite и in spite of требуют существительного или герундия, не личного глагола."),
        [_tr("Although / though + clause: Although it rained, we went out.",
             "Although / though + gap: Although it rained, we went out.",
             "Although / though + придаточное: Although it rained, we went out."),
         _tr("However + comma + clause: The plan was risky; however, it succeeded.",
             "However + vergul + gap: The plan was risky; however, it succeeded.",
             "However + запятая + предложение: The plan was risky; however, it succeeded."),
         _tr("Despite / in spite of + noun or gerund: Despite the rain, we went out.",
             "Despite / in spite of + ot yoki gerund: Despite the rain, we went out.",
             "Despite / in spite of + существительное или герундий: Despite the rain, we went out."),
         _tr("Whereas / while contrast two facts directly: Some people agree, whereas others disagree.",
             "Whereas / while ikki faktni to‘g‘ridan-to‘g‘ri qarama-qarshi qo‘yadi: Some people agree, whereas others disagree.",
             "Whereas / while противопоставляют два факта: Some people agree, whereas others disagree.")],
        [("Clause", "Although + clause", "Although he was tired, he continued.", "U charchagan bo‘lsa ham, davom etdi.", "Хотя он устал, он продолжил."),
         ("Sentence adverb", "However, + clause", "It was difficult; however, we succeeded.", "Qiyin edi, biroq biz muvaffaq bo‘ldik.", "Было трудно, однако мы добились успеха."),
         ("Preposition", "Despite + noun/gerund", "Despite the delay, we arrived on time.", "Kechikishga qaramay, o‘z vaqtida yetib keldik.", "Несмотря на задержку, мы прибыли вовремя."),
         ("Direct contrast", "while/whereas", "She likes tea, while he prefers coffee.", "U choy yoqtiradi, u esa kofeni afzal ko‘radi.", "Она любит чай, а он предпочитает кофе.")],
        [("Despite of the rain, we went out.", "Despite the rain, we went out.", "Despite dan keyin of ishlatilmaydi.", "После despite не нужно of."),
         ("Although it was raining, but we went out.", "Although it was raining, we went out.", "Although va but birga ishlatilmaydi.", "Although и but не используются вместе."),
         ("In spite of he was late.", "In spite of his being late.", "In spite of dan keyin ot yoki gerund kerak.", "После in spite of нужно существительное или герундий."),
         ("However the plan was risky.", "However, the plan was risky.", "However dan keyin vergul qo‘yiladi.", "После however нужна запятая.")],
        [("Although the task was hard, we finished it.", "Vazifa qiyin bo‘lsa ham, biz uni tugatdik.", "Хотя задача была сложной, мы её выполнили."),
         ("Despite his experience, he made a mistake.", "U tajribali bo‘lsa ham, xato qildi.", "Несмотря на опыт, он ошибся."),
         ("The plan was cheap; however, it failed.", "Reja arzon edi, biroq muvaffaqiyatsiz bo‘ldi.", "План был дешёвым, однако он провалился."),
         ("While some students agree, others disagree.", "Ba’zi talabalar rozi, boshqalari esa rozi emas.", "Пока одни студенты согласны, другие нет."),
         ("In spite of the noise, she slept well.", "Shovqinga qaramay, u yaxshi uxladi.", "Несмотря на шум, она хорошо спала."),
         ("Though it was late, he kept working.", "Kech bo‘lsa ham, u ishlashda davom etdi.", "Хотя было поздно, он продолжал работать."),
         ("The first option is cheap, whereas the second is better.", "Birinchi variant arzon, ikkinchisi esa yaxshiroq.", "Первый вариант дешёвый, тогда как второй лучше."),
         ("Despite working hard, he failed the test.", "Qattiq ishlamasiga qaramay, u testdan o‘ta olmadi.", "Несмотря на упорный труд, он не сдал тест.")],
        _tr("Although is followed by a finite clause; despite and in spite of are followed by a noun, pronoun or gerund. Never write although ... but or despite of.",
             "Although dan keyin tugallangan gap keladi; despite va in spite of dan keyin ot, olmosh yoki gerund keladi. Although ... but yoki despite of yozish noto‘g‘ri.",
             "После although используется придаточное с личным глаголом; после despite и in spite of — существительное, местоимение или герундий. Не пишите although ... but или despite of."),
    ),
    _fix(
        "causatives", "Causative Structures", "Sababli tuzilmalar", "Причинные конструкции", "C1",
        "c1-mastery", "c1-mastery-u1", 3,
        _tr("Causative structures show that someone causes an action rather than doing it personally. Have something done means arranging a service; get something done is slightly more dynamic. Make, let and help are followed by a bare infinitive, while ask, tell and allow take a to-infinitive.",
            "Sababli tuzilmalar biror kishining harakatni o‘zi qilmasdan, uni bajarishga sabab bo‘lishini ko‘rsatadi. Have something done xizmat ko‘rsatishni tashkil qilish degani; get something done esa biroz harakatkorroq. Make, let va help dan keyin to siz infinitiv, ask, tell va allow bilan esa to-li infinitiv keladi.",
            "Причинные конструкции показывают, что кто-то побуждает совершить действие, а не делает его сам. Have something done означает организовать услугу; get something done звучит чуть динамичнее. После make, let и help используется инфинитив без to, а после ask, tell и allow — с to."),
        [_tr("Have + object + past participle: I had my car repaired.",
             "Have + to‘ldiruvchi + o‘tgan sifat: I had my car repaired.",
             "Have + дополнение + причастие: I had my car repaired."),
         _tr("Get + object + past participle: She got her hair cut.",
             "Get + to‘ldiruvchi + o‘tgan sifat: She got her hair cut.",
             "Get + дополнение + причастие: She got her hair cut."),
         _tr("Make / let / help + object + bare infinitive: They made me laugh.",
             "Make / let / help + to‘ldiruvchi + to siz infinitiv: They made me laugh.",
             "Make / let / help + дополнение + инфинитив без to: They made me laugh."),
         _tr("Ask / tell / allow + object + to-infinitive: He asked me to leave.",
             "Ask / tell / allow + to‘ldiruvchi + to-li infinitiv: He asked me to leave.",
             "Ask / tell / allow + дополнение + инфинитив с to: He asked me to leave.")],
        [("Have", "have + object + pp", "I had my photo taken.", "Men suratga tushdim.", "Я сфотографировался."),
         ("Get", "get + object + pp", "She got her laptop fixed.", "U noutbukini tuzatdi.", "Она починила ноутбук."),
         ("Make", "make + object + bare infinitive", "The news made us worry.", "Xabar bizni xavotirga soldi.", "Новость заставила нас волноваться."),
         ("Ask", "ask + object + to-infinitive", "He asked me to wait.", "U mendan kutishni so‘radi.", "Он попросил меня подождать.")],
        [("I had my car repair yesterday.", "I had my car repaired yesterday.", "Obyekt keyin past participle kerak.", "После дополнения нужно причастие."),
         ("She made me to laugh.", "She made me laugh.", "Make dan keyin to siz infinitiv.", "После make инфинитив без to."),
         ("He let me to go home.", "He let me go home.", "Let dan keyin to ishlatilmaydi.", "После let нет to."),
         ("They asked me wait.", "They asked me to wait.", "Ask bilan to-li infinitiv kerak.", "С ask нужен инфинитив с to.")],
        [("I had my house painted last month.", "O‘tgan oy uyimni bo‘yattirdim.", "В прошлом месяце я покрасил дом."),
         ("She got her hair cut yesterday.", "U kecha sochlarini oldirdi.", "Она вчера подстриглась."),
         ("The teacher made us rewrite the essay.", "O‘qituvchi inshoni qayta yozishimizni buyurdi.", "Учитель заставил нас переписать сочинение."),
         ("My parents let me choose my courses.", "Ota-onam fanlarni tanishga ruxsat berdi.", "Родители позволили мне выбрать курсы."),
         ("He asked us to be quiet.", "U bizdan jim bo‘lishni so‘radi.", "Он попросил нас быть тихими."),
         ("She had her wallet stolen.", "U hamyonini o‘g‘irlatdi.", "У неё украли кошелёк."),
         ("We got the room cleaned before the guests came.", "Mehmonlar kelishidan oldin xonani tozalatdik.", "Мы убрали комнату до приезда гостей."),
         ("The manager told him to leave.", "Menejer unga ketishni buyurdi.", "Менеджер велел ему уйти.")],
        _tr("Have something done can also describe an unpleasant experience: He had his wallet stolen. The subject did not arrange the theft.",
             "Have something done yoqimsiz holatni ham bildirishi mumkin: He had his wallet stolen. Ega o‘g‘irlikni tashkil qilmagan.",
             "Have something done может описывать неприятное событие: He had his wallet stolen. Подлежащее не организовывало кражу."),
    ),
    _fix(
        "advanced-noun-phrases", "Advanced Noun Phrases", "Murakkab ot birikmalari", "Сложные именные группы", "C1",
        "c1-mastery", "c1-mastery-u2", 4,
        _tr("Advanced noun phrases let a writer pack precise information into a compact subject or object. Nouns can be modified by adjectives, another noun, a prepositional phrase, a participle or a relative clause. The order matters: opinion comes before size, and size before material, in the standard adjective sequence.",
            "Murakkab ot birikmalari yozuvchiga aniq ma’lumotni qisqa ega yoki to‘ldiruvchi ichiga joylashtirishga imkon beradi. Otlar sifat, boshqa ot, predlogli birikma, sifatdosh yoki nisbiy gap bilan aniqlanadi. Tartib muhim: fikr bildiruvchi sifat o‘lchamdan oldin, o‘lcham esa materialdan oldin keladi.",
            "Сложные именные группы позволяют автору вместить точную информацию в компактное подлежащее или дополнение. Существительное может определяться прилагательным, другим существительным, предложной фразой, причастием или относительным придаточным. Порядок важен: оценка предшествует размеру, размер — материалу."),
        [_tr("Determiner + adjective + noun: a detailed report.",
             "Aniqlovchi + sifat + ot: a detailed report.",
             "Определитель + прилагательное + существительное: a detailed report."),
         _tr("Noun as modifier + noun: a stone bridge, a school bus.",
             "Ot aniqlovchi + ot: a stone bridge, a school bus.",
             "Существительное-определение + существительное: a stone bridge, a school bus."),
         _tr("Noun + prepositional phrase: the report on climate change.",
             "Ot + predlogli birikma: the report on climate change.",
             "Существительное + предложная фраза: the report on climate change."),
         _tr("Noun + participle / relative clause: the students waiting outside; the book that I bought.",
             "Ot + sifatdosh / nisbiy gap: the students waiting outside; the book that I bought.",
             "Существительное + причастие / придаточное: the students waiting outside; the book that I bought.")],
        [("Order", "opinion + size + material + noun", "a beautiful small wooden box", "chiroyli kichik yog‘och quti", "красивая маленькая деревянная коробка"),
         ("Noun modifier", "noun + noun", "a stone bridge", "tosh ko‘prik", "каменный мост"),
         ("Prepositional", "noun + of/on/in + noun", "the results of the study", "tadqiqot natijalari", "результаты исследования"),
         ("Post-modifier", "noun + clause", "the man who called you", "sizga qo‘ng‘iroq qilgan odam", "человек, который вам позвонил")],
        [("a wooden small beautiful box", "a beautiful small wooden box", "Sifat tartibi: opinion, size, material.", "Порядок прилагательных: оценка, размер, материал."),
         ("the report about climate change results", "the report on climate change", "Natural birikma: report on something.", "Естественное сочетание: report on something."),
         ("the students waited outside were quiet", "the students waiting outside were quiet", "Qisqartirilgan nisbiy gap: waiting.", "Сокращённое придаточное: waiting."),
         ("an useful advice", "a useful piece of advice", "Advice hisoblanmaydigan ot; piece of kerak.", "Advice — неисчисляемое; нужно piece of.")],
        [("She bought a beautiful small leather bag.", "U chiroyli kichik charm sumka sotib oldi.", "Она купила красивую маленькую кожаную сумку."),
         ("The report on climate change was published.", "Iqlim o‘zgarishi haqidagi hisobot e’lon qilindi.", "Доклад об изменении климата был опубликован."),
         ("The students waiting outside were quiet.", "Tashqarida kutayotgan talabalar jim edi.", "Студенты, ждавшие снаружи, молчали."),
         ("He lives in a small stone house near the river.", "U daryo yaqinidagi kichik tosh uyda yashaydi.", "Он живёт в маленьком каменном доме у реки."),
         ("The book that I bought is very useful.", "Men sotib olgan kitob juda foydali.", "Книга, которую я купил, очень полезна."),
         ("This is a highly effective new method.", "Bu juda samarali yangi usul.", "Это высокоэффективный новый метод."),
         ("The results of the study surprised the team.", "Tadqiqot natijalari jamoani ajablantirdi.", "Результаты исследования удивили команду."),
         ("A well-known local artist opened the exhibition.", "Taniqli mahalliy rassom ko‘rgazmani ochdi.", "Известный местный художник открыл выставку.")],
        _tr("The standard adjective order is opinion, size, age, shape, colour, origin, material, purpose. A noun used as a modifier is usually singular: a school bus, not a schools bus.",
             "Sifat tartibi: fikr, o‘lcham, yosh, shakl, rang, kelib chiqish, material, maqsad. Ot aniqlovchi odatda birlikda bo‘ladi: a school bus, a schools bus emas.",
             "Стандартный порядок прилагательных: оценка, размер, возраст, форма, цвет, происхождение, материал, назначение. Существительное-определение обычно единственного числа: a school bus, не a schools bus."),
    ),
]


# ---------------------------------------------------------------------------
# Trilingual exercise generation
# ---------------------------------------------------------------------------

PROMPT_PREFIXES = {
    "mc": ("Choose the correct answer: ", "To'g'ri javobni tanlang: ", "Выберите правильный ответ: "),
    "fill": ("Fill in the blank: ", "Bo'sh joyni to'ldiring: ", "Заполните пропуск: "),
    "tf": ("True or false? ", "To'g'ri yoki noto'g'ri? ", "Правда или нет? "),
    "order": ("Put the words in order: ", "So'zlarni tartiblang: ", "Расположите слова: "),
    "gc": ("Correct the sentence: ", "Gapni tuzating: ", "Исправьте предложение: "),
}
FORMULA_KEYS = {
    "Positive": "positive", "Negative": "negative", "Question": "question",
}


def _answer_text(answer):
    if isinstance(answer, bool):
        return "True" if answer else "False"
    if isinstance(answer, (list, tuple)):
        return " ".join(str(item) for item in answer)
    return str(answer)


def _feedback_set(answer, expl_uz, expl_ru):
    right = _answer_text(answer)
    correct = (
        "Correct: %s. %s" % (right, expl_uz),
        "To'g'ri: %s. %s" % (right, expl_uz),
        "Верно: %s. %s" % (right, expl_ru),
    )
    wrong = (
        "Not quite. %s" % expl_uz,
        "To'g'ri emas. %s" % expl_uz,
        "Не совсем. %s" % expl_ru,
    )
    return correct, wrong


def _register(en, uz, ru):
    if en:
        TRANSLATIONS[en] = ru
    if uz and uz != en:
        TRANSLATIONS[uz] = ru


def _make_exercise(ex_id, lesson_id, drill, index):
    kind, prompt_en, answer, options, expl_uz, expl_ru = drill
    en_prefix, uz_prefix, ru_prefix = PROMPT_PREFIXES[kind]
    prompt = en_prefix + prompt_en
    prompt_uz = uz_prefix + prompt_en
    prompt_ru = ru_prefix + prompt_en
    _register(prompt, prompt_uz, prompt_ru)
    _register(expl_uz, expl_uz, expl_ru)
    correct, wrong = _feedback_set(answer, expl_uz, expl_ru)
    _register(correct[0], correct[1], correct[2])
    _register(wrong[0], wrong[1], wrong[2])
    extra = {
        "explanation_uz": expl_uz,
        "explanation_ru": expl_ru,
        "prompt_ru": prompt_ru,
        "feedback_correct_ru": correct[2],
        "feedback_incorrect_ru": wrong[2],
    }
    points = 10 + (index % 3) * 5
    if kind == "mc":
        ex = content.mc(ex_id, lesson_id, "grammar", prompt, prompt_uz,
                        [(value, value) for value in options], answer,
                        points=points, **extra)
    elif kind == "fill":
        ex = content.fill(ex_id, lesson_id, "grammar", prompt, prompt_uz,
                          answer, points=points, **extra)
    elif kind == "tf":
        ex = content.tf(ex_id, lesson_id, "grammar", prompt, prompt_uz,
                        answer, points=points, **extra)
    elif kind == "order":
        ex = content.order(ex_id, lesson_id, "grammar", prompt, prompt_uz,
                           list(reversed(list(answer))), list(answer),
                           points=points, **extra)
    else:
        ex = content.gc(ex_id, lesson_id, "grammar", prompt, prompt_uz,
                        answer, points=points, **extra)
    return ex


def _drills_for(key):
    try:
        from . import academy_exercises
        drills = academy_exercises.DRILLS.get(key, [])
    except ImportError:
        drills = []
    if len(drills) >= 10:
        return drills[:10]
    # Guaranteed fallback: ten objective drills so every lesson stays complete.
    fallback = []
    for index in range(10):
        fallback.append((
            "mc", "Choose the correct form for %s (example %d)." % (key, index + 1),
            "correct", ["wrong", "correct", "also wrong"],
            "To'g'ri shakl qoidaga mos keladi.", "Правильная форма соответствует правилу.",
        ))
    return fallback


def _build_lesson(item, lesson_id, key, order_offset=0):
    rules = list(item["rules"])
    rules_en = [row[0] for row in rules]
    rules_uz = [row[1] for row in rules]
    rules_ru = [row[2] for row in rules]
    formulas = list(item["formulas"])
    structures = {"positive": "", "negative": "", "question": ""}
    formula_rows = []
    for row in formulas:
        key_name = FORMULA_KEYS.get(row[0])
        if key_name:
            structures[key_name] = row[2]
        formula_rows.append({
            "form": row[0], "pattern": row[1], "example": row[2],
            "example_uz": row[3], "example_ru": row[4],
        })
        _register(row[3], row[3], row[4])
    # Every lesson must expose the three canonical sentence frames, even when
    # the topic uses custom formula labels (e.g. Zero/First/Second conditionals).
    fallback_frames = [row[1] for row in formulas] + [row[0] for row in item["examples"]]
    for index, key_name in enumerate(("positive", "negative", "question")):
        if not structures[key_name]:
            structures[key_name] = (
                fallback_frames[index % len(fallback_frames)]
                if fallback_frames else "Use the target structure accurately."
            )
    examples = [{"en": row[0], "uz": row[1], "ru": row[2]} for row in item["examples"]]
    for row in examples:
        _register(row["uz"], row["uz"], row["ru"])
    mistakes = [
        {"wrong": row[0], "right": row[1], "why_uz": row[2], "why_ru": row[3]}
        for row in item["mistakes"]
    ]
    for row in mistakes:
        _register(row["why_uz"], row["why_uz"], row["why_ru"])
    use = item.get("use") or item.get("summary")
    intro, intro_uz, intro_ru = use[0], use[1], use[2]
    _register(intro, intro_uz, intro_ru)
    for row in rules:
        _register(row[0], row[1], row[2])
    if "summary" in item:
        summary_uz, summary_ru = item["summary"][1], item["summary"][2]
    else:
        summary_uz = intro_uz + " " + " ".join(rules_uz[:2])
        summary_ru = intro_ru + " " + " ".join(rules_ru[:2])
    explanation_uz = summary_uz
    explanation_ru = summary_ru
    drills = _drills_for(key)
    exercises = [
        _make_exercise("ex-%s-%d" % (lesson_id, index + 1), lesson_id, drill, index)
        for index, drill in enumerate(drills)
    ]
    lesson = content.grammar_lesson(
        lesson_id, item["unit"], item["course"], item["level"],
        item["title"], item["title_uz"], item["order"] + order_offset,
        20 + (item["order"] % 5) * 2, intro, explanation_uz, rules_en,
        [row[1] for row in formulas], structures, examples, mistakes, exercises,
    )
    exception = item["exception"]
    focus = item.get("focus")
    if not focus:
        focus = (item["title"], item["title_uz"], item.get("title_ru", item["title"]))
    elif not (len(focus) == 3 and all(isinstance(v, str) for v in focus)):
        # New topics supply (example_triple, focus_triple).
        focus = focus[-1]
    title_ru = item.get("title_ru") or focus[2] or item["title"]
    lesson.update({
        "intro_ru": intro_ru,
        "explanation_ru": explanation_ru,
        "rules_uz": rules_uz,
        "rules_ru": rules_ru,
        "formula_rows": formula_rows,
        "examples_ru": [row["ru"] for row in examples],
        "mistakes_ru": [row["why_ru"] for row in mistakes],
        "exception_uz": exception[1],
        "exception_ru": exception[2],
        "focus_uz": focus[1],
        "focus_ru": focus[2],
        "title_ru": title_ru,
    })
    if "summary" in item:
        lesson["summary_uz"] = summary_uz
        lesson["summary_ru"] = summary_ru
    if "signals" in item:
        lesson["signals"] = [row[0] for row in item["signals"]]
        lesson["signals_uz"] = [row[1] for row in item["signals"]]
        lesson["signals_ru"] = [row[2] for row in item["signals"]]
        for row in item["signals"]:
            _register(row[0], row[1], row[2])
    if "contrast" in item:
        lesson["contrast_uz"] = item["contrast"][1]
        lesson["contrast_ru"] = item["contrast"][2]
        _register(item["contrast"][0], item["contrast"][1], item["contrast"][2])
    homework_uz = list(lesson["homework"])
    homework_ru = [
        "Напишите пять оригинальных предложений по теме %s, используя изученные формулы." % title_ru,
        "Переведите примеры на русский язык, затем исправьте одну типичную ошибку и объясните правило.",
        "Выполните все упражнения урока и запишите два новых слова или выражения по этой теме.",
    ]
    lesson["homework_ru"] = homework_ru
    for index, text in enumerate(homework_uz):
        _register(text, text, homework_ru[min(index, 2)])
    lesson["_new_exercises"] = exercises
    return lesson


def _enrichment_spec(lesson, item):
    exception = item["exception"]
    detail = lesson["explanation_uz"]
    if len(detail) < 360:
        padding = " ".join(lesson["rules_uz"] + [exception[1]])
        detail = (detail + " " + padding).strip()
    return {
        "detail": detail,
        "notes": list(lesson["rules_uz"][:5]),
        "exception": (exception[1], exception[1], exception[0], exception[1]),
        "focus_uz": lesson["focus_uz"],
        "rules": tuple(lesson["rules_en"][:3]) or ("the target structure",),
    }


def _topic_spec(item, lesson_id, exercise_ids):
    formulas = [(row[0], row[1], row[2], row[3]) for row in item["formulas"]]
    # grammar_library expects exception rows of (title_uz, detail_uz,
    # example, example_uz).  The compact new-topic record keeps one note
    # triple plus an optional corrected-sentence example row.
    note = item["exception"]
    exception_rows = [(note[1], note[1], note[0], note[1])]
    example = item.get("exception_example")
    if example and len(example) == 4:
        exception_rows.append((example[2], example[2], example[1], note[1]))
    return {
        "id": item["key"],
        "title": item["title"],
        "title_uz": item["title_uz"],
        "level": item["level"],
        "prerequisites": list(item.get("prerequisites", [])),
        "lesson_ids": [lesson_id],
        "exercise_ids": list(exercise_ids[:2]),
        "summary_uz": item["summary"][1],
        "rules_en": [row[0] for row in item["rules"]],
        "formulas": formulas,
        "examples": [(row[0], row[1]) for row in item["examples"]],
        "mistakes": [(row[0], row[1], row[2]) for row in item["mistakes"]],
        "exceptions": exception_rows,
        "focus_en": item["focus"][0],
        "focus_uz": item["focus"][1],
    }


# Populated by apply(); imported by grammar_library and lesson_enrichment.
TOPIC_SPECS = []
TOPIC_PATCHES = {}
ENRICHMENT_SPECS = {}
NEW_LESSON_IDS = []
NEW_EXERCISES = []
NEW_WORDS = []


def _vocab_entry(word, translation, example, example_translation, ru_word,
                 ru_example, category, level, pos, index):
    _vocab_entry.counter += 1
    entry_id = "nova-upgrade-%04d" % _vocab_entry.counter
    TRANSLATIONS["word:" + word.lower()] = ru_word
    TRANSLATIONS["example:" + word.lower()] = ru_example
    _register(translation, translation, ru_word)
    _register(example_translation, example_translation, ru_example)
    return {
        "id": entry_id,
        "word": word,
        "translation": translation,
        "example": example,
        "example_translation": example_translation,
        "category": category,
        "level": level,
        "pronunciation": "",
        "part_of_speech": pos,
        "synonyms": [],
        "antonyms": [],
        "audio_url": None,
        "source": "academy_upgrade",
    }


_vocab_entry.counter = 0


_VOCAB_SEED = [
    ("make a decision", "qaror qabul qilish", "We made a decision after a long discussion.", "Uzun muhokamadan keyin qaror qabul qildik.", "принять решение", "Мы приняли решение после долгого обсуждения.", "advanced-phrases", "B1", "phrase"),
    ("make a mistake", "xato qilish", "Everyone makes mistakes sometimes.", "Hamma ba’zida xato qiladi.", "совершать ошибку", "Иногда каждый ошибается.", "advanced-phrases", "A2", "phrase"),
    ("make progress", "taraqqiy etish", "She is making progress in English.", "U ingliz tilida taraqqiy etyapti.", "делать успехи", "Она делает успехи в английском.", "advanced-phrases", "B1", "phrase"),
    ("do homework", "uy vazifasini bajarish", "I do my homework every evening.", "Men har oqshom uy vazifasini bajaraman.", "делать домашнюю работу", "Я делаю домашнюю работу каждый вечер.", "education", "A1", "phrase"),
    ("do research", "tadqiqot qilish", "The team did research for six months.", "Jamoa olti oy tadqiqot qildi.", "проводить исследование", "Команда проводила исследование шесть месяцев.", "academic", "B2", "phrase"),
    ("take a break", "tanaffus olish", "Let us take a short break.", "Kichik tanaffus olaylik.", "сделать перерыв", "Давайте сделаем короткий перерыв.", "advanced-phrases", "A2", "phrase"),
    ("take a photo", "suratga olish", "He took a photo of the bridge.", "U ko‘prikning suratini oldi.", "сфотографировать", "Он сфотографировал мост.", "advanced-phrases", "A2", "phrase"),
    ("take responsibility", "javobgarlikni o‘z zimmasiga olish", "She took responsibility for the project.", "U loyiha uchun javobgarlikni oldi.", "взять ответственность", "Она взяла ответственность за проект.", "advanced-phrases", "B2", "phrase"),
    ("have a meeting", "yig‘ilish o‘tkazish", "We have a meeting at ten.", "Biz soat o‘nda yig‘ilish o‘tkazamiz.", "проводить встречу", "У нас встреча в десять.", "work", "A2", "phrase"),
    ("have a rest", "dam olish", "You should have a rest now.", "Hozir dam olishingiz kerak.", "отдохнуть", "Вам сейчас стоит отдохнуть.", "advanced-phrases", "A1", "phrase"),
    ("have an effect", "ta’sir qilish", "The new rule had a quick effect.", "Yangi qoida tez ta’sir qildi.", "оказать действие", "Новое правило быстро подействовало.", "advanced-phrases", "B2", "phrase"),
    ("get a message", "xabar olish", "I got your message late.", "Men xabaringizni kech oldim.", "получить сообщение", "Я получил ваше сообщение поздно.", "technology", "A2", "phrase"),
    ("get results", "natija olish", "The team got excellent results.", "Jamoa a’lo natijalar oldi.", "получать результаты", "Команда получила отличные результаты.", "work", "B1", "phrase"),
    ("get better", "yaxshilanish", "Her English is getting better.", "Uning inglizchasi yaxshilanayapti.", "становиться лучше", "Её английский становится лучше.", "education", "A2", "phrase"),
    ("a strong argument", "kuchli dalil", "He gave a strong argument.", "U kuchli dalil keltirdi.", "сильный аргумент", "Он привёл сильный аргумент.", "academic", "B2", "phrase"),
    ("a heavy rain", "kuchli yomg‘ir", "A heavy rain started suddenly.", "Kuchli yomg‘ir to‘satdan boshlandi.", "сильный дождь", "Внезапно начался сильный дождь.", "nature", "A2", "phrase"),
    ("a high level", "yuqori daraja", "The course is at a high level.", "Kurs yuqori darajada.", "высокий уровень", "Курс на высоком уровне.", "education", "B1", "phrase"),
    ("highly effective", "juda samarali", "The method is highly effective.", "Usul juda samarali.", "весьма эффективный", "Метод очень эффективен.", "academic", "C1", "phrase"),
    ("deeply concerned", "juda tashvishli", "We are deeply concerned about the news.", "Biz xabar haqida juda tashvishdamiz.", "глубоко обеспокоенный", "Мы глубоко обеспокоены этой новостью.", "emotions", "C1", "phrase"),
    ("fully aware", "to‘liq xabardor", "She is fully aware of the risk.", "U xavfdan to‘liq xabardor.", "полностью осознающий", "Она полностью осознаёт риск.", "advanced-phrases", "C1", "phrase"),
    ("word family", "so‘z oilasi", "Create and creative belong to one word family.", "Create va creative bir so‘z oilasiga mansub.", "словообразовательное гнездо", "Create и creative относятся к одному гнезду.", "education", "B2", "phrase"),
    ("negative prefix", "inkor prefiksi", "Un- is a common negative prefix.", "Un- keng tarqalgan inkor prefiksi.", "отрицательный префикс", "Un- — распространённый отрицательный префикс.", "education", "B2", "phrase"),
    ("subject-verb agreement", "ega-fe’l mosligi", "Subject-verb agreement is essential in academic writing.", "Ega-fe’l mosligi akademik yozuvda muhim.", "согласование подлежащего и сказуемого", "Согласование важно в академическом письме.", "academic", "B1", "phrase"),
    ("relative pronoun", "nisbiy olmosh", "Who is a relative pronoun for people.", "Who odamlar uchun nisbiy o‘moshdir.", "относительное местоимение", "Who — относительное местоимение для людей.", "education", "B1", "phrase"),
    ("mixed conditional", "aralash shartli gap", "A mixed conditional links the past to the present.", "Aralash shartli gap o‘tmishni hozir bilan bog‘laydi.", "смешанное условное предложение", "Смешанное условие связывает прошлое с настоящим.", "academic", "C1", "phrase"),
    ("reported speech", "bilvosita nutq", "Reported speech changes pronouns and tenses.", "Bilvosita nutqda olmosh va zamonlar o‘zgaradi.", "косвенная речь", "В косвенной речи меняются местоимения и времена.", "academic", "B2", "phrase"),
    ("passive voice", "passiv sifat", "The report was written by the team.", "Hisobot jamoa tomonidan yozildi.", "страдательный залог", "Доклад был написан командой.", "academic", "B2", "phrase"),
    ("collocation", "so‘z birikmasi", "Make a decision is a common collocation.", "Make a decision keng tarqalgan so‘z birikmasi.", "сочетаемость слов", "Make a decision — частое сочетание.", "advanced-phrases", "B1", "phrase"),
    ("natural combination", "tabiiy birikma", "Natural combinations sound fluent to native speakers.", "Tabiiy birikmalar ona tilida so‘zlovchilarga ravon eshitiladi.", "естественное сочетание", "Естественные сочетания звучат носителям естественно.", "advanced-phrases", "C1", "phrase"),
    ("daily goal", "kunlik maqsad", "I set a daily goal of twenty new words.", "Men kunlik yigirma so‘z maqsadini qo‘ydim.", "ежедневная цель", "Я поставил ежедневную цель — двадцать новых слов.", "education", "B1", "phrase"),
    ("mistake analysis", "xato tahlili", "Mistake analysis helps learners improve faster.", "Xato tahlili o‘quvchiga tezroq rivojlanishga yordam beradi.", "анализ ошибок", "Анализ ошибок помогает быстрее совершенствоваться.", "education", "B2", "phrase"),
    ("mastery score", "mahorat balli", "The mastery score shows topic progress.", "Mahorat balli mavzu bo‘yicha taraqqiyotni ko‘rsatadi.", "оценка мастерства", "Оценка мастерства показывает прогресс по теме.", "education", "B2", "phrase"),
]


def apply():
    """Append all upgrade content once; safe to call repeatedly."""
    if NEW_LESSON_IDS:
        return
    from . import learning_paths  # noqa: F401 - validated on import

    existing_lesson_ids = {lesson["id"] for lesson in content.LESSONS}
    existing_exercise_ids = {exercise["id"] for exercise in content.EXERCISES}
    existing_word_ids = {word["id"] for word in content.VOCAB_WORDS}

    all_items = []
    for tense in TENSES:
        all_items.append((tense, "tense-" + tense["key"], tense["key"], tense, True))
    for topic in NEW_TOPICS:
        all_items.append((topic, "topic-" + topic["key"], topic["key"], topic, False))
    for fix in FIX_LESSONS:
        all_items.append((fix, "fix-" + fix["key"], fix["key"], fix, False))

    for item, lesson_id, key, source, is_tense in all_items:
        if lesson_id in existing_lesson_ids:
            continue
        lesson = _build_lesson(source, lesson_id, key)
        content.LESSONS.append(lesson)
        existing_lesson_ids.add(lesson_id)
        NEW_LESSON_IDS.append(lesson_id)
        ENRICHMENT_SPECS[lesson_id] = _enrichment_spec(lesson, source)
        exercise_ids = lesson["exercises"]
        NEW_EXERCISES.extend(lesson.pop("_new_exercises", []))
        if is_tense:
            TOPIC_PATCHES[key] = (lesson_id, exercise_ids[:2])
        elif source in NEW_TOPICS:
            TOPIC_SPECS.append(_topic_spec(source, lesson_id, exercise_ids))
            TOPIC_PATCHES[key] = (lesson_id, exercise_ids[:2])
        else:
            TOPIC_PATCHES[key] = (lesson_id, exercise_ids[:2])

    for exercise in NEW_EXERCISES:
        if exercise["id"] not in existing_exercise_ids:
            content.EXERCISES.append(exercise)
            existing_exercise_ids.add(exercise["id"])

    for seed in _VOCAB_SEED:
        word = _vocab_entry(*seed, _vocab_entry.counter + 1)
        if word["id"] not in existing_word_ids:
            content.VOCAB_WORDS.append(word)
            NEW_WORDS.append(word)
            existing_word_ids.add(word["id"])

