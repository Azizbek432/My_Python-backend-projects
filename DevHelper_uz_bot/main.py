import os
import psycopg2
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest
from dotenv import load_dotenv
from aiohttp import web

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
TOKEN = os.getenv("BOT_TOKEN")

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
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dev_projects (
        id SERIAL PRIMARY KEY,
        user_id BIGINT,
        name TEXT,
        deadline TEXT,
        status TEXT DEFAULT 'Jarayonda'
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dev_snippets (
        id SERIAL PRIMARY KEY,
        user_id BIGINT,
        title TEXT,
        code TEXT
    )
    """)
    conn.commit()
    cursor.close()
    conn.close()

def main_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="📂 Loyihalar", callback_data="my_projects")
    builder.button(text="📝 Snippetlar", callback_data="my_snippets")
    builder.button(text="🗺 Roadmaps", callback_data="roadmaps")
    builder.button(text="🛠 Dev Tools", callback_data="dev_tools")
    builder.adjust(2)
    return builder.as_markup()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👨‍💻 **DevHelper Bot**\n\nDasturchi yordamchisi tayyor! Loyihalaringiz va kodlaringizni shu yerda boshqaring:",
        reply_markup=main_menu(),
        parse_mode="Markdown"
    )

@dp.message(Command("save_code"))
async def save_snippet(message: types.Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("⚠️ Format: `/save_code Nom Kod` (masalan: `/save_code Print print('hi')`)")
        return
    
    title, code = parts[1], parts[2]
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO dev_snippets (user_id, title, code) VALUES (%s, %s, %s)", 
                   (message.from_user.id, title, code))
    conn.commit()
    cursor.close()
    conn.close()
    await message.answer(f"✅ Snippet saqlandi: **{title}**", parse_mode="Markdown")

@dp.message(Command("new_project"))
async def add_project(message: types.Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("⚠️ Format: `/new_project Nom Muddat` (masalan: `/new_project Bot 25-Yanvar`)")
        return
    name, deadline = parts[1], parts[2]
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO dev_projects (user_id, name, deadline) VALUES (%s, %s, %s)", 
                   (message.from_user.id, name, deadline))
    conn.commit()
    cursor.close()
    conn.close()
    await message.answer(f"🚀 Loyiha ro'yxatga olindi: **{name}**", parse_mode="Markdown")

@dp.callback_query(F.data == "my_snippets")
async def list_snippets(call: types.CallbackQuery):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, code FROM dev_snippets WHERE user_id = %s", (call.from_user.id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    if not rows:
        await call.message.edit_text("📭 Snippetlar yo'q. Yangi snippet yaratish uchun /save_code buyrug'idan foydalaning!", reply_markup=main_menu())
        return

    builder = InlineKeyboardBuilder()
    text = "📝 **Sizning snippetlaringiz:**\n\n"
    for sid, title, code in rows:
        text += f"▪️ **{title}**:\n`{code}`\n\n"
        builder.button(text=f"🗑 {title}", callback_data=f"del_snip_{sid}")
    
    builder.button(text="🔙 Orqaga", callback_data="back_home")
    builder.adjust(1)
    await call.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data.startswith("del_snip_"))
async def delete_snippet(call: types.CallbackQuery):
    sid = call.data.split("_")[2]
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM dev_snippets WHERE id = %s", (sid,))
    conn.commit()
    cursor.close()
    conn.close()
    await call.answer("Snippet o'chirildi!")
    await list_snippets(call) 

@dp.callback_query(F.data == "my_projects")
async def list_projects(call: types.CallbackQuery):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, deadline, status FROM dev_projects WHERE user_id = %s", (call.from_user.id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    if not rows:
        await call.message.edit_text("📭 Loyihalar yo'q. Yangi loyiha yaratish uchun /new_project buyrug'ini kiriting!", reply_markup=main_menu())
        return

    builder = InlineKeyboardBuilder()
    text = "📂 **Loyihalar boshqaruvi:**\n\n"
    for pid, name, deadline, status in rows:
        text += f"▪️ **{name}**\n   📅 {deadline} | {status}\n\n"
        builder.button(text=f"🗑 {name}", callback_data=f"del_proj_{pid}")
    
    builder.button(text="🔙 Orqaga", callback_data="back_home")
    builder.adjust(1)
    await call.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data.startswith("del_proj_"))
async def delete_project(call: types.CallbackQuery):
    pid = call.data.split("_")[2]
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM dev_projects WHERE id = %s", (pid,))
    conn.commit()
    cursor.close()
    conn.close()
    await call.answer("Loyiha o'chirildi!")
    await list_projects(call)

@dp.callback_query(F.data == "roadmaps")
async def process_roadmaps(call: types.CallbackQuery):
    text = "🗺 **Dasturlash yo'l xaritalari (Roadmaps):**\nO'zingizga kerakli yo'nalishni tanlang:"
    builder = InlineKeyboardBuilder()    
    
    builder.button(text="🐍 Python Backend", url="https://roadmap.sh/python")
    builder.button(text="🌐 Frontend", url="https://roadmap.sh/frontend")
    builder.button(text="🗄 Backend (General)", url="https://roadmap.sh/backend")
    builder.button(text="📱 Android", url="https://roadmap.sh/android")
    builder.button(text="🖥 Fullstack", url="https://roadmap.sh/full-stack")
    builder.button(text="📊 Data Science", url="https://roadmap.sh/data-scientist")
    builder.button(text="🔙 Orqaga", callback_data="back_home")
    
    builder.adjust(2)
    
    try:
        await call.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")
    except TelegramBadRequest:
        await call.answer()

@dp.callback_query(F.data == "dev_tools")
async def process_dev_tools(call: types.CallbackQuery):
    text = "🛠 **Dasturchilar uchun foydali vositalar:**\nIshingizni osonlashtiruvchi resurslar:"
    builder = InlineKeyboardBuilder()
    
    
    builder.button(text="📜 JSON Formatter", url="https://jsonformatter.org/")
    builder.button(text="🎨 Color Picker", url="https://htmlcolorcodes.com/")
    builder.button(text="🔍 Regex Tester", url="https://regex101.com/")
    builder.button(text="📦 GitHub", url="https://github.com/")
    builder.button(text="🔙 Orqaga", callback_data="back_home")
    
    builder.adjust(2) 
    
    try:
        await call.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")
    except TelegramBadRequest:
        await call.answer()

@dp.callback_query(F.data == "back_home")
async def back_to_home(call: types.CallbackQuery):
    await call.message.edit_text("👨‍💻 **DevHelper Bot**\n\nAsosiy menyuga qaytdingiz:", reply_markup=main_menu(), parse_mode="Markdown")

async def main():
    init_db()
    await run_health_server()
    print("DevHelper_Uz_bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass