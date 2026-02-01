import os
import psycopg2
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import BotCommand
from dotenv import load_dotenv
from aiohttp import web

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")

bot = Bot(token=TOKEN)
dp = Dispatcher()

async def set_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Botni ishga tushirish"),
        BotCommand(command="quiz", description="Testni boshlash"),
        BotCommand(command="score", description="Natijani ko'rish"),
        BotCommand(command="top", description="Reytingni ko'rish"),
        BotCommand(command="help", description="Yordam so'rash")
    ]
    await bot.set_my_commands(commands)

async def handle_ping(request):    
    return web.Response(text="quiz bot ishlayapti")

async def run_health_server():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    
    port = int(os.environ.get("PORT", 10000)) 
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

QUESTIONS = [
    {"q": "O'zbekiston poytaxti qaysi shahar?", "options": ["Samarqand", "Toshkent", "Buxoro", "Xiva"], "correct": 1},
    {"q": "Pythonda ro'yxat qaysi qavs bilan yaratiladi?", "options": ["()", "{}", "[]", "<>"], "correct": 2},
    {"q": "Telegram asoschisi kim?", "options": ["Bill Geyts", "Stiv Jobs", "Pavel Durov", "Mark Sukerberg"], "correct": 2},
    {"q": "Pythonda 'int' nima?", "options": ["Matn", "Butun son", "O'nli son", "Ro'yxat"], "correct": 1},
    {"q": "Telegram qaysi tilda yozilgan(ko'p qismi)?", "options": ["Java", "Python", "C++", "PHP"], "correct": 2},
    {"q": "O'zbekiston mustaqillik kuni?", "options": ["1-iyul", "1-sentabr", "8-dekabr", "14-yanvar"], "correct": 1},
    {"q": "Angliya poytaxti?", "options": ["Manchester", "Birmingham", "London", "Liverpool"], "correct": 2},
    {"q": "O'zbekistonning hozirgi(2026-yildagi) prezidenti?", "options": ["Shavkat Mirziyoyev", "Islom Karimov", "Abdulaziz Kamilov", "Rustam Inoyatov"], "correct": 0},
    {"q": "Eng ko'p so'z bor til?", "options": ["Ingliz tili", "Rus tili", "O'zbek tili", "Fransuz tili"], "correct": 0},
    {"q": "Rus adabiy tili asoschisi?", "options": ["A.S. Pushkin", "Lev Tolstoy", "Anton Chexov", "Fedor Dostoevskiy"], "correct": 0},
    {"q": "Eng uzun daryo?", "options": ["Amazon", "Nil(6650km)", "Yangtze", "Missisipi"], "correct": 1},
    {"q": "Hakuna Matata ma'nosi?", "options": ["Tashvishga o'rin yo'q", "Salom", "Xayr", "Rahmat"], "correct": 0},
    {"q": "Qizil sayyora?", "options": ["Venera", "Yupiter", "Mars", "Saturn"], "correct": 2},
    {"q": "Eng kichik bit(axborot biti)?", "options": ["Bayt", "Kilobayt", "Bit", "Megabayt"], "correct": 2},
    {"q": "Mona Liza muallifi kim?", "options": ["Pikasso", "Leonardo da Vinchi", "Van Gog", "Mikelandjelo"], "correct": 1},
    {"q": "Odam tanasidagi eng kuchli muskul qaysi?", "options": ["Yurak", "Jag'", "Til", "Oyoq"], "correct": 1},
    {"q": "Suyuq metallni tanlang?", "options": ["Oltin", "Kumush", "Simob", "Mis"], "correct": 2},
    {"q": "Eng baland cho'qqi?", "options": ["K2", "Everest", "Kilimanjaro", "Monblan"], "correct": 1},
    {"q": "Internet asoschisi bo'lgan kompania?", "options": ["NASA", "ARPANET", "Google", "Microsoft"], "correct": 1},
    {"q": "Shaxmat taxtasi kataklari nechta?", "options": ["64", "60", "32", "100"], "correct": 0},
    {"q": "Qaysi hayvon tik turib uxlaydi?", "options": ["It", "Ot", "Mushuk", "Ayiq"], "correct": 1},
    {"q": "O'zbekistondagi viloyatlar soni nechta?", "options": ["10", "14", "12", "13"], "correct": 2},
    {"q": "Dunyodagi eng katta okean qaysi?", "options": ["Atlantika", "Hind", "Tinch", "Shimoliy muz"], "correct": 2},
    {"q": "C vitamini ko'p meva?", "options": ["Olma", "Banan", "Limon", "Nok"], "correct": 2},
    {"q": "Dasturlashda 'Loop' tushunchasi nimani bildiradi?", "options": ["Xatolik", "Takrorlanish", "O'zgaruvchi", "Shart"], "correct": 1}
]

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (user_id, full_name, score, current_q) 
        VALUES (%s, %s, 0, 0)
        ON CONFLICT(user_id) DO UPDATE SET full_name = EXCLUDED.full_name, current_q = 0
    """, (message.from_user.id, message.from_user.full_name))
    conn.commit()
    cursor.close()
    conn.close()
    
    await message.answer(
        f"👋 <b>Assalomu alaykum, {message.from_user.first_name}!</b>\n\n"
        "<b>Quiz Botga xush kelibsiz!</b>\n"
        "Bu yerda bilimingizni sinab, top-bilimdonlar qatoriga kirishingiz mumkin.\n\n"
        "🚀 <b>Boshlash uchun:</b> /quiz\n"
        "📊 <b>Natijangiz:</b> /score\n"
        "🏆 <b>Reyting:</b> /top\n\n"
        "Tayyormisiz? Unda boshladik! 🔥",
        parse_mode="HTML"
    )

async def send_next_question(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT current_q FROM users WHERE user_id = %s", (user_id,))
    res = cursor.fetchone()
    current_q = res[0] if res else 0

    if current_q >= len(QUESTIONS):
        await bot.send_message(user_id, "🎊 <b>TABRIKLAYMIZ!</b>\n\nBarcha savollarga javob berdingiz! ✅ Natijangizni ko'rish uchun /score buyrug'ini bosing.", parse_mode="HTML")
        return

    q_data = QUESTIONS[current_q]
    await bot.send_poll(
        chat_id=user_id,
        question=f"💎 Savol №{current_q + 1}:\n{q_data['q']}",
        options=q_data["options"],
        is_anonymous=False, 
        type="quiz",
        correct_option_id=q_data["correct"],
        open_period=30
    )

@dp.message(Command("quiz"))
async def quiz_handler(message: types.Message):
    await message.answer("🎯 <b>Savol tayyorlanmoqda...</b>", parse_mode="HTML")
    await asyncio.sleep(1)
    await send_next_question(message.from_user.id)

@dp.poll_answer()
async def handle_poll_answer(poll_answer: types.PollAnswer):
    user_id = poll_answer.user.id
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT current_q FROM users WHERE user_id = %s", (user_id,))
    res = cursor.fetchone()
    
    if res:
        current_q = res[0]
        if poll_answer.option_ids[0] == QUESTIONS[current_q]["correct"]:
            cursor.execute("UPDATE users SET score = score + 1 WHERE user_id = %s", (user_id,))
        
        cursor.execute("UPDATE users SET current_q = current_q + 1 WHERE user_id = %s", (user_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        await asyncio.sleep(1.5)
        await send_next_question(user_id)

@dp.message(Command("score"))
async def show_score(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT score, current_q FROM users WHERE user_id = %s", (message.from_user.id,))
    res = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if res:
        score, current_q = res
        total = len(QUESTIONS)
        accuracy = (score / current_q * 100) if current_q > 0 else 0
        text = (
            f"👤 <b>Foydalanuvchi:</b> {message.from_user.first_name}\n"
            f"━━━━━━━━━━━━━━\n"
            f"✅ To'g'ri javoblar: <b>{score} ta</b>\n"
            f"📝 Jami urinishlar: <b>{current_q} ta</b>\n"
            f"🎯 Aniqlik ko'rsatkichi: <b>{accuracy:.1f}%</b>\n"
            f"🏁 Qolgan savollar: <b>{total - current_q} ta</b>\n"
            f"━━━━━━━━━━━━━━"
        )
    else:
        text = "⚠️ Siz hali testlarni boshlamadingiz. /quiz buyrug'ini kiriting!"
    await message.answer(text, parse_mode="HTML")

@dp.message(Command("top"))
async def show_leaderboard(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT full_name, score FROM users ORDER BY score DESC LIMIT 10")
    top_users = cursor.fetchall()
    cursor.close()
    conn.close()

    text = "🏆 <b>TOP 10 BILIMDONLAR</b> 🏆\n\n"
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
    
    for i, (name, score) in enumerate(top_users):    
        text += f"{medals[i]} {name} — <b>{score} ball</b>\n"
    
    
    text += "\n🔥 Siz ham ro'yxatga kirishingiz mumkin! Bilimingizni ko'rsating.. Buning uchun quiz.botni do'stlaringizga yuboring va testda birga ishtirok eting!"
    
    await message.answer(text, parse_mode="HTML")

async def main():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id BIGINT PRIMARY KEY, 
            full_name TEXT, 
            score INTEGER DEFAULT 0, 
            current_q INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()
    
    await set_commands(bot)
    await run_health_server() 
    print("quiz.bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())