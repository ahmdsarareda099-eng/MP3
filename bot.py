import os
import yt_dlp
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ضع توكن البوت الخاص بك من BotFather هنا، أو أضفه كمتغير بيئة في منصة الاستضافة
TOKEN = os.environ.get("BOT_TOKEN", "ضع_التوكن_هنا")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً بك! أرسل لي رابط فيديو من يوتيوب وسأقوم بتحويله إلى ملف صوتي MP3.")

async def download_mp3(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("يرجى إرسال رابط يوتيوب صحيح.")
        return

    status_msg = await update.message.reply_text("جاري التحميل والتحويل إلى MP3، يرجى الانتظار...")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'downloads/%(title)s.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True,
        'no_warnings': True,
    }

    try:
        os.makedirs("downloads", exist_ok=True)
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            mp3_file = os.path.splitext(filename)[0] + ".mp3"

        await status_msg.edit_text("جاري إرسال الملف الصوتي...")
        with open(mp3_file, 'rb') as audio:
            await update.message.reply_audio(audio=audio, title=info.get('title', 'Audio'))
        
        os.remove(mp3_file)
        await status_msg.delete()
        
    except Exception as e:
        await status_msg.edit_text(f"حدث خطأ أثناء التحميل:\n{str(e)}")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_mp3))
    print("Bot is running...")
    app.run_polling()

if __name__ == '__main__':
    main()
