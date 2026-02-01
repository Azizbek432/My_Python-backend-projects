import asyncio
import psycopg2  
import os  
from dotenv import load_dotenv 
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiohttp import web

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL") 

bot = Bot(token=TOKEN)
dp = Dispatcher()

async def handle_ping(request):    
    return web.Response(text="ok")

async def run_health_server():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 10000)
    await site.start()

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS tasks 
                      (id SERIAL PRIMARY KEY, 
                       user_id BIGINT, 
                       task_text TEXT)''')
    conn.commit()
    cursor.close()
    conn.close()

@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    await message.answer(f"👋 Salom, {message.from_user.first_name}! Rejalaringiz bazada xavfsiz saqlanadi.")

@dp.message(Command("add"))
async def add_task_cmd(message: types.Message):
    task = message.text[5:].strip()
    if not task:
        await message.answer("⚠️ Vazifani yozing. Masalan: `/add Kitob o'qish`")
        return
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tasks (user_id, task_text) VALUES (%s, %s)", (message.from_user.id, task))
    conn.commit()
    cursor.close()
    conn.close()
    await message.answer(f"✅ Saqlandi: {task}")

@dp.message(Command("list"))
async def list_tasks(message: types.Message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, task_text FROM tasks WHERE user_id = %s", (message.from_user.id,))
    tasks = cursor.fetchall()
    cursor.close()
    conn.close()
    
    if not tasks:
        await message.answer("📭 Rejalaringiz ro'yxati bo'sh.")
        return

    builder = InlineKeyboardBuilder()
    text = "📌 **Sizning rejalaringiz:**\n\n"
    for i, (task_id, task_text) in enumerate(tasks, 1):
        text += f"{i}. {task_text}\n"
        builder.button(text=f"❌ {i}-ni o'chirish", callback_data=f"del_{task_id}")
    
    builder.adjust(1)
    await message.answer(text, reply_markup=builder.as_markup())

@dp.callback_query(F.data.startswith("del_"))
async def delete_callback(callback: types.CallbackQuery):
    task_id = int(callback.data.split("_")[1])
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    conn.commit()
    cursor.close()
    conn.close()
    await callback.answer("O'chirildi!")
    await list_tasks(callback.message) 

async def main():
    init_db()
    
    await run_health_server()
    print("To do list boti ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Bot to'xtatildi")