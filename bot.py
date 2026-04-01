import sqlite3
import random
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

API_TOKEN = "8742777473:AAEp3Ja_yjfL0SitOgI4-RpUPf2eDZO65Bo"

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# База данных: wallet (текущий баланс), spent (всего потрачено), income (всего заработано)
conn = sqlite3.connect("money_final.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    goal TEXT,
    wallet INTEGER DEFAULT 0,
    total_spent INTEGER DEFAULT 0,
    total_income INTEGER DEFAULT 0
)
""")
conn.commit()

def get_keyboard():
    buttons = [
        [KeyboardButton(text="💰 Мой кошелек"), KeyboardButton(text="📊 Детальная стата")],
        [KeyboardButton(text="🎯 Изменить цель"), KeyboardButton(text="❓ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

# --- ВЕСЬ ТВОЙ АРСЕНАЛ ФРАЗ ---
def get_ai_comment(amount, goal, is_income):
    if is_income:
        return random.choice([
            "Опа, ақша келді! 💸 Красавчик, осылай жалғастыр.",
            "Байдың баласы! Басқалар жұмсаса, сен тауып жатырсың 🔥",
            "Дұрыс, капитал жинау керек. Мынау уже мақсатқа жақын!",
            f"Емма, красавчик сен реально! <b>{goal}</b> уже жақын!"
        ])

    # ТВОИ HARD ФРАЗЫ
    hard = [
        f"Сен тағы ақша шаштың 😐 <b>{goal}</b> тағы алыстады",
        f"<b>{goal}</b> емес, тағы шығын… ойланып көр 😭",
        f"Осылай жүрсең, <b>{goal}</b> тек арманда қалады",
        f"Бұл сатып алу қажет болды ма, мал? 🤨",
        f"<b>{goal}</b> күтіп тұр, ал сен ақша шашып жүрсің",
        f"Контроль жоқ, ишяяк 😐",
        f"Сен бүгін өзіңе қарсы жұмыс істедің",
        f"<b>{goal}</b> → кейін. Шығын → қазір. Қате приоритет",
        f"Тағы да импульсивті шешім бе?",
        f"Бұл ақша бекер кетті",
        f"Родной, родной, тынышталыңыз. Не істеп жатырсың???",
        f"Ей, мынауың нағыз масылдың тірлігі ғой. <b>{goal}</b> қайда, сен қайда?",
        f"Түріңе қарасам — миллионер, қалтаңа қарасам — дым жоқ. <b>{goal}</b> күтіп шаршады.",
        f"Ақшаны оңды-солды шашқанша, миыңды іске қоссаңшы. Тағы минус",
        f"Өзіңе обал жоқ. Осылай кете берсең, <b>{goal}</b>-ге тек сырттан тамсанып қарайсың",
        f"Қуасың ба, родной? Мынау чисто бос шығын ғой.",
        f"Брат, сенікі не хайп? Қалта тесік, бірақ запрос мощный. <b>{goal}</b> жайына қалды ма?",
        f"Ертең тағы 'ақша жоқ' деп жылама. Бүгін өз қолыңмен құрттың.",
        f"Осы ма «финансовая грамотность» дегенің? Масқара ғой мынау.",
        f"Құттықтаймын! Сен <b>{goal}</b>-ден тағы 100 қадам артқа шегіндің. Гений!",
        f"Байдың баласы сияқты шашылып жатырсың ғой, ал шын мәнінде...",
        f"Тормоз басшы, бауырым. Әйтпесе <b>{goal}</b> сені күтпей, басқа біреуге кетеді.",
        f"Сендегі контроль — чисто ноль. Тағы да импульс па?"
    ]

    # ТВОИ MEDIUM ФРАЗЫ
    medium = [
        "Норм, бірақ үнемдеуге болады 👍",
        "Жаман емес, бірақ мұқият бол",
        "Бұдан да аз жұмсауға болатын еді",
        "Контроль бар, бірақ әлсіз 😅",
        "Окей, бірақ тренд қауіпті",
        "Кішкене ұстамдылық керек",
        "Сен баланс ұстап тұрсың, бірақ абай бол",
        "Қазір норм, бірақ асып кетпе",
        "Жақсы, бірақ идеал емес",
        "Жақсы, бірақ жақсартуға болады",
        f"Норм, бірақ ертең нан мен су ішіп отырмасаң болды...",
        f"Орташа, бауырым. Понт пен экономның арасында тұрсың.",
        f"Жаман емес, бірақ сенің <b>{goal}</b>-ің 'тәйт' деп тұр.",
        f"Шығын бар, бірақ трагедия емес. Бірақ көзді ашып жұмғанша ақша бітеді, байқа.",
        f"Сен қазір 'тихо едем — дальше будем' режиміндесің бе, әлде жай ғана жалқаусың ба?",
        f"Осы темппен жүрсең, жинауың 'сағыз' боп созылып кетеді.",
        f"Аздап ұстамдылық танытсаң, абыройың асқақтай түсер еді.",
        f"Контроль бар сияқты, бірақ ол 'китайский' сияқты — сенімсіз 😅"
    ]

    # ТВОИ GOOD ФРАЗЫ
    good = [
        "Красавчик 🔥 бүгін үнемдедің",
        "Міне, дұрыс бағыт 👍",
        "Осындай темппен тез жинайсың",
        "Сен контрольдесің 💪",
        "Керемет, жалғастыр",
        "Өте жақсы 👏",
        "Дисциплина бар, чо за тигрр 🔥",
        "Бұл дұрыс шешім болды",
        "Сен прогресстесің",
        "Міне, осылай керек",
        "Еммааа красавчик сен реально",
        f"Емма, нағыз тигр! Қалтаны теспей, үнемдеп тастадың ба?",
        f"Міне, осылай 'миллионер' болады. Уважуха, баурым!",
        f"Дисциплина деңгейі — 'Халық Қаһарманы'! Тек алға.",
        f"Сен бүгін өзіңе үлкен рахмет айт. <b>{goal}</b> жақындап қалды!",
        f"Чо за красавчик?! Экономиканы көтеріп тастадың ғой бір өзің 🔥",
        f"Осындай темппен жүрсең, жақын арада кештердің төрінде отырасың 😎",
        f"Базар жоқ, нағыз ердің ісін істедің. Ақша орнында, көңіл тыныш.",
        f"Тәртіп бар жерде — береке бар. <b>{goal}</b> уже қалтаңда деп есептей бер."
    ]

    # ТВОИ REALITY CHECK
    reality = [
        f"Бұл ақшаға бензин құюға болар еді",
        f"Бұл ақша 2–3 күнге жетер еді",
        f"<b>{goal}</b> үшін әр теңге маңызды",
        f"Осындай шығындар жинаққа кедергі",
        f"Кішкентай шығындар үлкен проблемаға айналады",
        f"Бұл ақшаға 3-4 донер алып, 'от души' тоюға болар еді. Ойлан...",
        f"Осы сомаға бір айлық интернет тарифіңді төлеп тастайтын едің.",
        f"Есептеп көрші: осылай жалғаса берсе, <b>{goal}</b> тек 2050 жылы орындалады.",
        f"Мына ақшаны Kaspi Deposit-ке салғанда, тиын-тебен болса да өсетін еді 📈",
        f"Сен қазір біреудің бизнесін байыттың, ал өзіңнің <b>{goal}</b>-іңе 'отказ' бердің.",
        f"Бұл ақшаға ата-анаңа бір сыйлық жасасаң, батасын алар едің...",
        f"Осы шығынның орнына 10 литр макси чай алуға болады екен. Миыңды қосшы.",
        f"Мына кеткен ақша — сенің болашағыңнан ұрланған уақыт."
    ]

    # Логика выбора категории траты
    if amount > 7000:
        text = random.choice(hard)
    elif amount > 3000:
        text = random.choice(medium)
    else:
        text = random.choice(good)

    # Добавляем реальность в 50% случаев
    if random.random() > 0.5:
        text += f"\n\n<i>{random.choice(reality)}</i>"
    
    return text

# --- ОБРАБОТЧИКИ ---

@dp.message(Command("start"))
async def start(msg: Message):
    await msg.answer(
        "<b>Сәлем!</b> 💸\nПросто пиши сумму, чтобы записать операцию.\n\n"
        "➕ <b>Доход:</b> <code>+10000</code>\n"
        "➖ <b>Расход:</b> <code>5000</code> или <code>-5000</code>",
        reply_markup=get_keyboard(),
        parse_mode="HTML"
    )

@dp.message(Command("goal"))
async def set_goal(msg: Message):
    goal_text = msg.text.replace("/goal", "").strip()
    if not goal_text:
        await msg.answer("❌ Мақсатты жаз! Мысалы: /goal Көлік")
        return
    cursor.execute("INSERT OR REPLACE INTO users (user_id, goal, wallet, total_spent, total_income) "
                   "VALUES (?, ?, "
                   "COALESCE((SELECT wallet FROM users WHERE user_id = ?), 0), "
                   "COALESCE((SELECT total_spent FROM users WHERE user_id = ?), 0), "
                   "COALESCE((SELECT total_income FROM users WHERE user_id = ?), 0))",
                   (msg.from_user.id, goal_text, msg.from_user.id, msg.from_user.id, msg.from_user.id))
    conn.commit()
    await msg.answer(f"🎯 Мақсат: <b>{goal_text}</b>", parse_mode="HTML")

@dp.message(F.text.regexp(r'^[+-]?\d+$'))
async def handle_money(msg: Message):
    is_income = msg.text.startswith('+')
    amount = abs(int(msg.text))
    
    cursor.execute("SELECT goal, wallet, total_spent, total_income FROM users WHERE user_id = ?", (msg.from_user.id,))
    data = cursor.fetchone()
    
    if not data:
        await msg.answer("Алдымен мақсат қой: /goal iPhone")
        return

    goal, wallet, spent, income = data

    if is_income:
        new_wallet = wallet + amount
        new_income = income + amount
        cursor.execute("UPDATE users SET wallet = ?, total_income = ? WHERE user_id = ?", (new_wallet, new_income, msg.from_user.id))
        res_label = f"✅ <b>Табыс: +{amount} тг</b>"
    else:
        new_wallet = wallet - amount
        new_spent = spent + amount
        cursor.execute("UPDATE users SET wallet = ?, total_spent = ? WHERE user_id = ?", (new_wallet, new_spent, msg.from_user.id))
        res_label = f"❌ <b>Шығын: -{amount} тг</b>"

    conn.commit()
    comment = get_ai_comment(amount, goal, is_income)
    
    await msg.answer(
        f"{comment}\n\n{res_label}\n"
        f"💰 <b>Кошелек:</b> <code>{new_wallet} тг</code>",
        reply_markup=get_keyboard(),
        parse_mode="HTML"
    )

@dp.message(F.text == "💰 Мой кошелек")
async def show_wallet(msg: Message):
    cursor.execute("SELECT wallet FROM users WHERE user_id = ?", (msg.from_user.id,))
    data = cursor.fetchone()
    val = data[0] if data else 0
    await msg.answer(f"💰 Сенің қалтаңда: <b>{val} тг</b>", parse_mode="HTML")

@dp.message(F.text == "📊 Детальная стата")
async def stats(msg: Message):
    cursor.execute("SELECT wallet, total_spent, total_income, goal FROM users WHERE user_id = ?", (msg.from_user.id,))
    data = cursor.fetchone()
    if data:
        wallet, spent, income, goal = data
        await msg.answer(
            f"📊 <b>Қаржылық есеп:</b>\n\n"
            f"➕ Барлық табыс: <code>{income} тг</code>\n"
            f"➖ Барлық шығын: <code>{spent} тг</code>\n"
            f"-------------------\n"
            f"💰 Қалған ақша: <b>{wallet} тг</b>\n"
            f"🎯 Мақсат: <b>{goal}</b>",
            parse_mode="HTML"
        )

@dp.message(F.text == "❓ Помощь")
async def help_msg(msg: Message):
    await msg.answer("Просто пиши число (например <code>2000</code>), чтобы записать расход.\nПиши <code>+5000</code>, чтобы записать доход.\n/goal — сменить цель.", parse_mode="HTML")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
