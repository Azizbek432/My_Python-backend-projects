import os
import asyncio
import psycopg2
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import BotCommand 
from dotenv import load_dotenv
from aiohttp import web

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

async def set_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Botni qayta yoqish"),
        BotCommand(command="list", description="Vazifalar ro'yxati"),
        BotCommand(command="links", description="Foydali manbalar"),
        BotCommand(command="quote", description="Motivatsiya"),
        BotCommand(command="pomodoro", description="Fokus taymeri")
    ]
    await bot.set_my_commands(commands)

async def handle_ping(request):
    return web.Response(text="StudyMate is alive! ✅")

async def run_health_server():
    try:
        app = web.Application()
        app.router.add_get("/", handle_ping)
        runner = web.AppRunner(app)
        await runner.setup()
        port = int(os.environ.get("PORT", 10000))
        site = web.TCPSite(runner, '0.0.0.0', port)
        await site.start()
        print(f"Health server {port}-portda ishlamoqda...")
    except Exception as e:
        print(f"Health server ishga tushmadi (Localda bo'lsangiz oddiy hol): {e}")

QUOTES = [
    "Muvaffaqiyat — bu kichik harakatlarning har kuni takrorlanishi. ✨",
    "Bugun o'rgangan narsang, ertangi hayotingni belgilaydi. 📚",
    "Eng qiyin qadam — bu boshlash. Sen buni uddalading! 🚀",
    "Vaqtingni darsga sarfla, natijasi seni albatta xursand qiladi. ⏳",
    "Bilim olishning ildizi achchiq, ammo mevasi shirin. 🍎",
    "To'xtab qolma! Bugungi charchoq — ertangi g'alabang poydevoridir. 💪",
    "Boshqalar uxlayotganda o'qi, boshqalar o'ynayotganda ishla. Keyin ular orzu qilgan hayotda yashaysan. ⭐",
    "Kichik qadamlar bilan ham katta cho'qqilarni zabt etish mumkin. Faqat to'xtama! 🏔️",
    "O'z kelajagingni bugun yaratasan, ertaga emas. 🛠️",
    "Intizom — bu xohlagan narsang va hozir xohlayotgan narsang o'rtasidagi tanlovdir. ⚖️",
    "Agar charchagan bo'lsang, taslim bo'lishni emas, dam olishni o'rgan. 🛌",
    "Muvaffaqiyat senga kelmaydi, sen unga borishing kerak! 🏃",
    "Sening imkoniyatlaring sen o'ylagandan ko'ra ancha kengroq. Ishon! 🔥",
    "Har bir dars — bu sening eng yaxshi versiyangga olib boradigan yo'l. 📈",
    "Bilim — bu dunyoni o'zgartirish uchun ishlata oladigan eng kuchli qurolingdir. 🌍",
    "Bugun dars qilishga erinsang, ertaga orzularingdan voz kechishga to'g'ri keladi. 🚫",
    "Eng katta investitsiya — bu o'zingga, bilimingga tikilgan sarmoyadir. 💰",
    "Qiyinchiliklar seni kuchliroq qiladi. Har bir xato — bu dars! 🎓",
    "Chegaralar faqat sening ongingda. Ularni buzib o't! 🔓",
    "G'oliblar hech qachon taslim bo'lmaydi, taslim bo'lganlar hech qachon g'olib bo'lmaydi. 🏆"
]

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS study_users (
        user_id BIGINT PRIMARY KEY,
        first_name TEXT,
        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS study_tasks (
        id SERIAL PRIMARY KEY,
        user_id BIGINT,
        task TEXT,
        status INTEGER DEFAULT 0
    )
    """)
    conn.commit()
    cursor.close()
    conn.close()

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO study_users (user_id, first_name) VALUES (%s, %s) ON CONFLICT (user_id) DO NOTHING",
        (message.from_user.id, message.from_user.first_name)
    )
    conn.commit()
    cursor.close()
    conn.close()
    
    await message.answer(
        f"🎓 <b>StudyMate_UZ</b>\n\nSalom {message.from_user.first_name}! 👋\n\n"
        "📜 /list - Vazifalar\n💡 /quote - Motivatsiya\n⏳ /pomodoro - Fokus\n 🔗 /links - foydali manbaalar",
        "Vazifa qo'shish uchun matn yozing 👇",
        parse_mode="HTML"
    )

@dp.message(Command("quote"))
async def send_quote(message: types.Message):
    await message.answer(f"💡 {random.choice(QUOTES)}")

@dp.message(Command("links"))
async def send_links(message: types.Message):
    builder = InlineKeyboardBuilder()
    
    builder.row(types.InlineKeyboardButton(
        text="📚 Kutubxona (Z-Lib)", url="https://z-lib.gs/"))
    builder.row(types.InlineKeyboardButton(
        text="🎓 Coursera", url="https://www.coursera.org/"))
    builder.row(types.InlineKeyboardButton(
        text="💻 Khan Academy", url="https://uz.khanacademy.org/"))
    builder.row(types.InlineKeyboardButton(
        text="🤖 ChatGPT (O'qish uchun)", url="https://chat.openai.com/"))
    
    await message.answer(
        "📚 <b>O'qish va rivojlanish uchun foydali manbalar:</b>\n\n"
        "Quyidagi tugmalar orqali kerakli saytga o'tishingiz mumkin 👇",
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )

@dp.message(Command("list"))
async def list_tasks(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, task, status FROM study_tasks WHERE user_id = %s", (message.from_user.id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    if not rows:
        await message.answer("📭 Hozircha vazifalar yo'q. Shunchaki matn yozing!")
        return

    builder = InlineKeyboardBuilder()
    text = "📝 <b>Sizning rejalaringiz:</b>\n\n"
    for tid, task, status in rows:
        mark = "✅" if status == 1 else "⏳"
        text += f"{mark} {task}\n"
        if status == 0:
            builder.button(text=f"Bajarildi ✅", callback_data=f"stdone_{tid}")
        builder.button(text=f"O'chirish 🗑", callback_data=f"stdel_{tid}")
    
    builder.adjust(2)
    await message.answer(text, reply_markup=builder.as_markup(), parse_mode="HTML")

@dp.callback_query(F.data.startswith("stdone_"))
async def complete_task(call: types.CallbackQuery):
    tid = call.data.split("_")[1]
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE study_tasks SET status = 1 WHERE id = %s", (tid,))
    conn.commit()
    cursor.close()
    conn.close()
    await call.answer("Barakalla! ✨")
    await call.message.edit_text("✅ Vazifa bajarildi! Yangilash: /list", parse_mode="HTML")

@dp.callback_query(F.data.startswith("stdel_"))
async def delete_task(call: types.CallbackQuery):
    tid = call.data.split("_")[1]
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM study_tasks WHERE id = %s", (tid,))
    conn.commit()
    cursor.close()
    conn.close()
    await call.answer("O'chirildi")
    await call.message.edit_text("🗑 Vazifa o'chirildi. Yangilash: /list", parse_mode="HTML")

@dp.message(Command("pomodoro"))
async def start_pomodoro(message: types.Message):
    await message.answer("⏳ <b>Fokus (25 min) boshlandi!</b>\nO'qishdan chalg'imang, men vaqt tugagach xabar beraman! 📚", parse_mode="HTML")
    asyncio.create_task(pomodoro_timer(message))

async def pomodoro_timer(message: types.Message):
    await asyncio.sleep(25 * 60)
    await message.answer(f"🔔 <b>{message.from_user.first_name}, vaqt tugadi!</b>\n5 minut dam oling! ☕️", parse_mode="HTML") 

@dp.message(F.text & ~F.text.startswith('/'))
async def auto_add(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO study_tasks (user_id, task) VALUES (%s, %s)", (message.from_user.id, message.text))
    conn.commit()
    cursor.close()
    conn.close()
    await message.answer(f"✅ <b>Saqlandi:</b> {message.text}\nKo'rish: /list", parse_mode="HTML")

async def main():
    try:
        init_db() 
        
        asyncio.create_task(run_health_server()) 
        await set_commands(bot) 
    
        await bot.delete_webhook(drop_pending_updates=True)
        
        print("StudyMate_UZ ishga tushdi...") 
        await dp.start_polling(bot)
    except Exception as e:
        print(f"Xatolik yuz berdi: {e}") 

if __name__ == "__main__":
    asyncio.run(main())