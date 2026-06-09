import asyncio
import os
import glob
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.utils.chat_action import ChatActionSender
from dotenv import load_dotenv
from yt_dlp import YoutubeDL

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    welcome_text = (
        f"🎵 <b>MusicFinder Botiga xush kelibsiz!</b> 👋\n\n"
        f"Salom, {message.from_user.first_name}!\n"
        f"Menga istalgan qo'shiq nomi yoki ijrochining ismini yozib yuboring, "
        f"men uni sizga topib va yuklab beraman! 🎧🚀\n\n"
        f"<i>Misol: Shoxrux - Xato</i>"
    )
    await message.answer(text=welcome_text, parse_mode="HTML")

@dp.message()
async def music_search_handler(message: types.Message):
    query = message.text
    user_id = message.from_user.id
    
    waiting_message = await message.answer(f"🔍 <b>'{query}'</b> qidirilmoqda, iltimos kuting...", parse_mode="HTML")
    
    unique_filename = f"downloads/{user_id}_%(title)s.%(ext)s"
    
    ytdl_options = {
        'format': 'bestaudio/best',
        'outtmpl': unique_filename,
        'noplaylist': True,
        'postprocessors': [{    
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True
    }
    
    async with ChatActionSender.upload_document(bot=bot, chat_id=message.chat.id):
        latest_file = None
        try:
            if not os.path.exists('downloads'):
                os.makedirs('downloads')

            with YoutubeDL(ytdl_options) as ydl:    
                info = ydl.extract_info(f"ytsearch1:{query} audio", download=True)
                if not info['entries']:
                    await waiting_message.edit_text("❌ Kechirasiz, bunday musiqa topilmadi.")
                    return
                
                video_title = info['entries'][0]['title']

            list_of_files = glob.glob(f'downloads/{user_id}_*.mp3')
            if not list_of_files:
                await waiting_message.edit_text("❌ Audio faylni shakllantirishda xatolik yuz berdi.")
                return
            
            latest_file = max(list_of_files, key=os.path.getctime)

            audio_file = types.FSInputFile(latest_file, filename=f"{video_title}.mp3")
            await message.answer_audio(audio=audio_file, caption=f"🎵 {video_title}\n\n@Uz_MusicFinder_bot orqali topildi 🔥")
            
            await waiting_message.delete()

        except Exception as e:
            await waiting_message.edit_text("❌ Kechirasiz, musiqani yuklash jarayonida xatolik yuz berdi.")
            print(f"Xatolik: {e}")
            
        finally:
            if latest_file and os.path.exists(latest_file):
                try:
                    os.remove(latest_file)
                except Exception as del_e:
                    print(f"Faylni o'chirishda xato: {del_e}")

async def main():
    print("MusicFinder bot muvaffaqiyatli ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())