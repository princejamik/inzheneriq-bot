#!/usr/bin/env python3
import asyncio, random, sqlite3, time
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.storage.memory import MemoryStorage

BOT_TOKEN = "8684176318:AAHG7LR0GsmAFyWRXsKHHTr7eUcuaRKcUp8"
QUESTION_TIME = 25
POINTS_BASE = 100
POINTS_SPEED_BONUS = 50

QUESTIONS = [
    {"id":1,"category":"Строительство","question":"Какой документ регламентирует строительные нормы в России?","options":["ГОСТ","СНиП","ФЗ","СанПиН"],"answer":"СНиП","explanation":"СНиП — Строительные Нормы и Правила."},
    {"id":2,"category":"Строительство","question":"Фундамент для слабых грунтов?","options":["Ленточный","Столбчатый","Свайный","Монолитная плита"],"answer":"Свайный","explanation":"Свайный фундамент передаёт нагрузку на глубокие плотные слои."},
    {"id":3,"category":"Строительство","question":"Что такое осадка фундамента?","options":["Трещина","Вертикальное перемещение вниз","Горизонтальный сдвиг","Разрушение бетона"],"answer":"Вертикальное перемещение вниз","explanation":"Осадка — вертикальное перемещение под нагрузкой."},
    {"id":4,"category":"Строительство","question":"Марка бетона для несущих конструкций?","options":["М100","М200","М300","М500"],"answer":"М300","explanation":"М300 — оптимальная марка для несущих конструкций."},
    {"id":5,"category":"Строительство","question":"Класс арматуры А500?","options":["Диаметр 500 мм","Предел текучести 500 МПа","Длина 500 см","Вес 500 кг/м"],"answer":"Предел текучести 500 МПа","explanation":"Цифра — нормативное сопротивление в МПа."},
    {"id":6,"category":"Строительство","question":"Что такое нулевой цикл?","options":["Проектирование","Работы ниже отметки земли","Чистовая отделка","Монтаж кровли"],"answer":"Работы ниже отметки земли","explanation":"Нулевой цикл: котлован, фундамент, подвал."},
    {"id":7,"category":"Строительство","question":"Из чего газобетонные блоки?","options":["Глина+газ","Цемент+известь+песок+алюминий","Гипс+вода","Шлак+цемент"],"answer":"Цемент+известь+песок+алюминий","explanation":"Алюминий создаёт пористую структуру."},
    {"id":8,"category":"Строительство","question":"Что такое красная линия?","options":["Пожарная линия","Граница публичных и частных территорий","Линия ЛЭП","Высотная отметка"],"answer":"Граница публичных и частных территорий","explanation":"Красная линия отделяет улицы от частных участков."},
    {"id":9,"category":"Строительство","question":"Несущая стена — это?","options":["Тяжёлая стена","Стена принимающая нагрузку от перекрытий","Внешняя стена","Кирпичная стена"],"answer":"Стена принимающая нагрузку от перекрытий","explanation":"Несущие стены нельзя сносить без расчёта."},
    {"id":10,"category":"Строительство","question":"Монолитное перекрытие — это?","options":["Деревянные балки","ЖБ плита отлитая на месте","Сборные плиты ПК","Металлический настил"],"answer":"ЖБ плита отлитая на месте","explanation":"Монолит заливается в опалубку прямо на объекте."},
    {"id":11,"category":"Энергетика","question":"КПД электрогенератора?","options":["Мощность в ваттах","Отношение выходной к входной мощности","Напряжение","Частота"],"answer":"Отношение выходной к входной мощности","explanation":"КПД = P_вых / P_вх × 100%."},
    {"id":12,"category":"Энергетика","question":"Частота тока в России?","options":["50 Гц","60 Гц","100 Гц","25 Гц"],"answer":"50 Гц","explanation":"В России — 50 Гц."},
    {"id":13,"category":"Энергетика","question":"Напряжение бытовой сети России?","options":["110 В","127 В","220 В","380 В"],"answer":"220 В","explanation":"Стандарт бытовой сети — 220–230 В."},
    {"id":14,"category":"Энергетика","question":"Что измеряет счётчик электроэнергии?","options":["Мощность Вт","Напряжение В","Активную энергию кВт-ч","Силу тока А"],"answer":"Активную энергию кВт-ч","explanation":"Счётчик учитывает потреблённую активную энергию."},
    {"id":15,"category":"Энергетика","question":"Ток солнечной панели?","options":["Переменный AC","Постоянный DC","Тепловая энергия","Импульсный"],"answer":"Постоянный DC","explanation":"Фотоэлементы вырабатывают постоянный ток."},
    {"id":16,"category":"Энергетика","question":"IP67 означает?","options":["67% КПД","Пылезащита и погружение 1 м","67 вольт","67 Вт"],"answer":"Пылезащита и погружение 1 м","explanation":"6 — пылезащита, 7 — погружение до 1 м."},
    {"id":17,"category":"Энергетика","question":"ВИЭ — это?","options":["Высоковольтная установка","Возобновляемые источники энергии","Внешние элементы","Высокоинтенсивная установка"],"answer":"Возобновляемые источники энергии","explanation":"ВИЭ: солнце, ветер, вода, геотермия, биомасса."},
    {"id":18,"category":"Энергетика","question":"Мощность промышленного ветрогенератора?","options":["10-50 кВт","100-500 кВт","2-5 МВт","50-100 МВт"],"answer":"2-5 МВт","explanation":"Промышленные ветрогенераторы — 2–5 МВт."},
    {"id":19,"category":"Энергетика","question":"Что такое короткое замыкание?","options":["Перегрузка","Аварийное соединение с малым сопротивлением","Отключение питания","Утечка тока"],"answer":"Аварийное соединение с малым сопротивлением","explanation":"КЗ вызывает резкий рост тока и может привести к пожару."},
    {"id":20,"category":"Энергетика","question":"Подстанция — это?","options":["Здание персонала","Установка для преобразования параметров электроэнергии","Резервуар топлива","ЛЭП"],"answer":"Установка для преобразования параметров электроэнергии","explanation":"Подстанция трансформирует напряжение для передачи и распределения."},
    {"id":21,"category":"Инженерия","question":"Что изучает сопромат?","options":["Химсостав металлов","Деформации и напряжения в конструкциях","Теплопроводность","Электросопротивление"],"answer":"Деформации и напряжения в конструкциях","explanation":"Сопромат: деформации, напряжения, прочность конструкций."},
    {"id":22,"category":"Инженерия","question":"Запас прочности конструкции?","options":["Запас материала","Отношение разрушающей к рабочей нагрузке","Срок службы","Масса"],"answer":"Отношение разрушающей к рабочей нагрузке","explanation":"n = P_разр / P_раб. Для строительства n >= 1.5-2.5."},
    {"id":23,"category":"Инженерия","question":"Гидравлический удар — это?","options":["Удар по трубе","Скачок давления при закрытии клапана","Утечка воды","Давление насоса"],"answer":"Скачок давления при закрытии клапана","explanation":"Гидроудар может разрушить трубопровод."},
    {"id":24,"category":"Инженерия","question":"ПДК означает?","options":["Произв документация","Предельно допустимая концентрация","Проект контроля","Программа контроля"],"answer":"Предельно допустимая концентрация","explanation":"ПДК — максимальная безвредная концентрация вещества."},
    {"id":25,"category":"Инженерия","question":"BIM в строительстве — это?","options":["Брит институт материалов","Информационное моделирование зданий","Базовый метод","Бюро материалов"],"answer":"Информационное моделирование зданий","explanation":"BIM — цифровая 3D-модель здания."},
    {"id":26,"category":"Инженерия","question":"Лучший проводник электричества?","options":["Золото","Медь","Серебро","Алюминий"],"answer":"Серебро","explanation":"Серебро — лучший проводник, медь дешевле."},
    {"id":27,"category":"Инженерия","question":"Вентиляция с рекуперацией — это?","options":["С фильтрами","Возврат тепла вытяжного воздуха приточному","Принудительная вытяжка","С увлажнением"],"answer":"Возврат тепла вытяжного воздуха приточному","explanation":"Рекуператор передаёт до 90% тепла."},
    {"id":28,"category":"Инженерия","question":"ТЭО — это?","options":["Техн оборудование","Технико-экономическое обоснование","Тепловая энергия","Техника безопасности"],"answer":"Технико-экономическое обоснование","explanation":"ТЭО подтверждает целесообразность проекта."},
    {"id":29,"category":"Инженерия","question":"ППР — это?","options":["Пожарная проверка","Проект производства работ","Предварительный план","Плановые расходы"],"answer":"Проект производства работ","explanation":"ППР определяет методы и безопасность стройработ."},
    {"id":30,"category":"Инженерия","question":"Допуск СРО — это?","options":["Разрешение от администрации","Допуск саморегулируемой организации","Техпаспорт объекта","Разрешение на эксплуатацию"],"answer":"Допуск саморегулируемой организации","explanation":"СРО-допуск обязателен для строительных компаний РФ."},
    {"id":31,"category":"Эко и Инновации","question":"Сертификат LEED — это?","options":["Лицензия на электромонтаж","Система оценки экологичности зданий","Строительный допуск","Пожарная проверка"],"answer":"Система оценки экологичности зданий","explanation":"LEED — система сертификации зелёных зданий."},
    {"id":32,"category":"Эко и Инновации","question":"Тепловой насос — это?","options":["Насос горячей воды","Перенос тепла из среды в здание","Котёл","Вентилятор"],"answer":"Перенос тепла из среды в здание","explanation":"КПД теплового насоса 300–500%."},
    {"id":33,"category":"Эко и Инновации","question":"Пассивный дом — это?","options":["Нежилое здание","Здание с минимальным потреблением энергии","Дом без электричества","Арендованная недвижимость"],"answer":"Здание с минимальным потреблением энергии","explanation":"Пассивный дом — на 90% меньше энергии на отопление."},
    {"id":34,"category":"Эко и Инновации","question":"Карбоновый след здания — это?","options":["Следы угля","Суммарный выброс CO2 за жизненный цикл","Тип фундамента","Черновая отделка"],"answer":"Суммарный выброс CO2 за жизненный цикл","explanation":"Карбоновый след: производство, стройка, эксплуатация, снос."},
    {"id":35,"category":"Эко и Инновации","question":"Энергоаудит — это?","options":["Проверка счётчиков","Анализ потребления для выявления потерь","Установка счётчиков","Замена оборудования"],"answer":"Анализ потребления для выявления потерь","explanation":"Энергоаудит предлагает меры по энергоэффективности."},
]

RANKS = [(0,"Стажёр"),(200,"Рабочий"),(500,"Техник"),(1000,"Инженер"),(2000,"Прораб"),(3500,"Архитектор"),(5000,"Главный инженер")]

def get_rank(score):
    rank = RANKS[0][1]
    for min_score, title in RANKS:
        if score >= min_score:
            rank = title
    return rank

def init_db():
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS players (user_id INTEGER PRIMARY KEY, username TEXT, full_name TEXT, score INTEGER DEFAULT 0, correct INTEGER DEFAULT 0, total INTEGER DEFAULT 0, last_played TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS sessions (session_id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, question_id INTEGER, correct_answer TEXT, started_at REAL, ended INTEGER DEFAULT 0)')
    c.execute('CREATE TABLE IF NOT EXISTS answers (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER, user_id INTEGER, answer TEXT, is_correct INTEGER, answered_at REAL)')
    conn.commit(); conn.close()

def upsert_player(user_id, username, full_name):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('INSERT OR IGNORE INTO players (user_id, username, full_name) VALUES (?,?,?)', (user_id, username, full_name))
    c.execute('UPDATE players SET username=?, full_name=? WHERE user_id=?', (username, full_name, user_id))
    conn.commit(); conn.close()

def get_player(user_id):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('SELECT * FROM players WHERE user_id=?', (user_id,))
    row = c.fetchone(); conn.close(); return row

def add_score(user_id, points, is_correct):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    if is_correct:
        c.execute('UPDATE players SET score=score+?, correct=correct+1, total=total+1, last_played=? WHERE user_id=?', (points, datetime.now().isoformat(), user_id))
    else:
        c.execute('UPDATE players SET total=total+1 WHERE user_id=?', (user_id,))
    conn.commit(); conn.close()

def get_top(limit=10):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('SELECT full_name, username, score, correct, total FROM players ORDER BY score DESC LIMIT ?', (limit,))
    rows = c.fetchall(); conn.close(); return rows

def create_session(chat_id, question_id, correct_answer):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('INSERT INTO sessions (chat_id, question_id, correct_answer, started_at) VALUES (?,?,?,?)', (chat_id, question_id, correct_answer, time.time()))
    sid = c.lastrowid; conn.commit(); conn.close(); return sid

def get_active_session(chat_id):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('SELECT * FROM sessions WHERE chat_id=? AND ended=0 ORDER BY session_id DESC LIMIT 1', (chat_id,))
    row = c.fetchone(); conn.close(); return row

def end_session(session_id):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('UPDATE sessions SET ended=1 WHERE session_id=?', (session_id,))
    conn.commit(); conn.close()

def has_answered(session_id, user_id):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('SELECT id FROM answers WHERE session_id=? AND user_id=?', (session_id, user_id))
    row = c.fetchone(); conn.close(); return row is not None

def record_answer(session_id, user_id, answer, is_correct):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('INSERT INTO answers (session_id, user_id, answer, is_correct, answered_at) VALUES (?,?,?,?,?)', (session_id, user_id, answer, int(is_correct), time.time()))
    conn.commit(); conn.close()

def get_session_stats(session_id):
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*), SUM(is_correct) FROM answers WHERE session_id=?', (session_id,))
    total, correct = c.fetchone(); conn.close()
    return total or 0, correct or 0

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
active_timers = {}

def make_keyboard(options, session_id):
    builder = InlineKeyboardBuilder()
    for opt in options:
        builder.button(text=opt, callback_data=f"ans:{session_id}:{opt[:50]}")
    builder.adjust(2)
    return builder.as_markup()

@dp.message(Command("start"))
async def cmd_start(msg: types.Message):
    await msg.answer("Добро пожаловать в ИнженерIQ!\n\n/quiz — вопрос\n/top — лидеры\n/mystats — моя статистика\n/help — правила")

@dp.message(Command("help"))
async def cmd_help(msg: types.Message):
    await msg.answer("Правила:\n1. /quiz запускает вопрос\n2. Нажмите кнопку с ответом\n3. Правильно = +100 очков\n4. Быстрее 10 сек = +50 бонус\n\nЗвания: 0-Стажёр, 200-Рабочий, 500-Техник, 1000-Инженер, 2000-Прораб, 3500-Архитектор, 5000-Главный инженер")

@dp.message(Command("quiz"))
async def cmd_quiz(msg: types.Message):
    chat_id = msg.chat.id
    if get_active_session(chat_id):
        await msg.answer("Вопрос уже активен!"); return
    q = random.choice(QUESTIONS)
    options = q["options"].copy()
    random.shuffle(options)
    session_id = create_session(chat_id, q["id"], q["answer"])
    await msg.answer(f"{q['category']}\n\n{q['question']}\n\nВремени: {QUESTION_TIME} сек!", reply_markup=make_keyboard(options, session_id))
    async def close_q():
        await asyncio.sleep(QUESTION_TIME)
        s = get_active_session(chat_id)
        if s and s[0] == session_id:
            end_session(session_id)
            total, correct = get_session_stats(session_id)
            await bot.send_message(chat_id, f"Время вышло!\nПравильный ответ: {q['answer']}\n{q['explanation']}\nОтветили: {total} | Правильно: {correct}")
    asyncio.create_task(close_q())

@dp.callback_query(F.data.startswith("ans:"))
async def handle_answer(cb: types.CallbackQuery):
    parts = cb.data.split(":", 2)
    session_id, chosen = int(parts[1]), parts[2]
    user_id = cb.from_user.id
    upsert_player(user_id, cb.from_user.username or "", cb.from_user.full_name or "Аноним")
    conn = sqlite3.connect('quiz.db')
    c = conn.cursor()
    c.execute('SELECT * FROM sessions WHERE session_id=?', (session_id,))
    session = c.fetchone(); conn.close()
    if not session or session[5] == 1:
        await cb.answer("Вопрос уже завершён!", show_alert=True); return
    if has_answered(session_id, user_id):
        await cb.answer("Вы уже ответили!", show_alert=True); return
    correct_answer = session[3]
    is_correct = chosen == correct_answer
    elapsed = time.time() - session[4]
    points = (POINTS_BASE + (POINTS_SPEED_BONUS if elapsed < 10 else 0)) if is_correct else 0
    record_answer(session_id, user_id, chosen, is_correct)
    add_score(user_id, points, is_correct)
    if is_correct:
        await cb.answer(f"Правильно! +{points} очков!" + (" Бонус за скорость!" if elapsed < 10 else ""), show_alert=True)
    else:
        await cb.answer(f"Неверно! Правильный ответ: {correct_answer}", show_alert=True)

@dp.message(Command("top"))
async def cmd_top(msg: types.Message):
    top = get_top(10)
    if not top:
        await msg.answer("Пока никто не играл. /quiz"); return
    medals = ["1","2","3"]
    text = "Таблица лидеров ИнженерIQ\n\n"
    for i, (name, uname, score, correct, total) in enumerate(top):
        acc = f"{int(correct/total*100)}%" if total > 0 else "0%"
        text += f"{i+1}. {name} | {get_rank(score)} | {score} очков | {acc}\n"
    await msg.answer(text)

@dp.message(Command("mystats"))
async def cmd_mystats(msg: types.Message):
    user_id = msg.from_user.id
    upsert_player(user_id, msg.from_user.username or "", msg.from_user.full_name or "Аноним")
    p = get_player(user_id)
    if not p:
        await msg.answer("Вы не играли. /quiz"); return
    _, uname, name, score, correct, total, last = p
    acc = f"{int(correct/total*100)}%" if total > 0 else "0%"
    await msg.answer(f"Статистика {name}\nЗвание: {get_rank(score)}\nОчки: {score}\nПравильных: {correct}/{total} ({acc})")

async def main():
    init_db()
    print("ИнженерIQ запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
