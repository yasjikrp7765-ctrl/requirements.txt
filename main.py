import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp
import os

BOT_TOKEN = "8289128768:AAGRm4uadnDkDMhpWo4h4aQmxxJmMNLh8iE"
bot = telebot.TeleBot(BOT_TOKEN)

user_data = {}

# ================= START =================
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "👋 Welcome!\n\n"
        "🎥 Video | 🎵 Audio | 📝 Caption | 🚀 Fast Download\n\n"
        "👉 Koi bhi PUBLIC video link bhejo"
    )

# ================= LINK HANDLER =================
@bot.message_handler(func=lambda m: m.text and m.text.startswith("http"))
def link_handler(message):
    user_data[message.chat.id] = {"url": message.text}

    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("🎥 Video", callback_data="video"),
        InlineKeyboardButton("🎵 Audio", callback_data="audio")
    )
    kb.row(
        InlineKeyboardButton("📝 Caption", callback_data="caption"),
        InlineKeyboardButton("🚀 Fast Download", callback_data="fast")
    )

    bot.send_message(message.chat.id, "👇 Option select karo:", reply_markup=kb)

# ================= CALLBACK =================
@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    chat_id = call.message.chat.id
    url = user_data.get(chat_id, {}).get("url")

    if not url:
        bot.answer_callback_query(call.id, "Link expire ho gaya, dobara bhejo")
        return

    if call.data == "video":
        quality_buttons(chat_id)

    elif call.data.startswith("q_"):
        quality = call.data.split("_")[1]
        download_video(chat_id, url, quality)

    elif call.data == "audio":
        download_audio(chat_id, url)

    elif call.data == "caption":
        send_caption(chat_id, url)

    elif call.data == "fast":
        fast_download(chat_id, url)

# ================= QUALITY BUTTONS =================
def quality_buttons(chat_id):
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("360p", callback_data="q_360"),
        InlineKeyboardButton("720p", callback_data="q_720"),
        InlineKeyboardButton("1080p", callback_data="q_1080")
    )
    bot.send_message(chat_id, "🎞 Quality select karo:", reply_markup=kb)

# ================= FAST DOWNLOAD =================
def fast_download(chat_id, url):
    try:
        with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
            info = ydl.extract_info(url, download=False)
            direct_url = info["url"]

        bot.send_message(
            chat_id,
            f"🚀 Fast Download Link:\n{direct_url}\n\n"
            "⚠️ Sirf PUBLIC videos ke liye"
        )
    except:
        bot.send_message(chat_id, "❌ Fast download link nahi mil paya")

# ================= VIDEO DOWNLOAD =================
def download_video(chat_id, url, quality):
    try:
        ydl_opts = {
            "format": f"bestvideo[height<={quality}]+bestaudio/best[height<={quality}]",
            "outtmpl": "video.mp4",
            "quiet": True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        size = os.path.getsize("video.mp4")

        if size > 50 * 1024 * 1024:
            bot.send_message(chat_id, "❌ File 50MB se badi hai\n🚀 Fast Download use karo")
            os.remove("video.mp4")
            return

        with open("video.mp4", "rb") as f:
            bot.send_video(chat_id, f)

        os.remove("video.mp4")

    except:
        bot.send_message(chat_id, "❌ Selected quality available nahi hai")

# ================= AUDIO DOWNLOAD =================
def download_audio(chat_id, url):
    try:
        ydl_opts = {
            "format": "bestaudio",
            "outtmpl": "audio.%(ext)s",
            "quiet": True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url)
            file_name = ydl.prepare_filename(info)

        with open(file_name, "rb") as f:
            bot.send_audio(chat_id, f)

        os.remove(file_name)

    except:
        bot.send_message(chat_id, "❌ Audio extract nahi ho paya")

# ================= CAPTION =================
def send_caption(chat_id, url):
    try:
        with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
            info = ydl.extract_info(url, download=False)

        caption = info.get("description")
        if not caption:
            caption = "❌ Caption available nahi hai"

        bot.send_message(chat_id, f"📝 Caption:\n\n{caption[:4000]}")

    except:
        bot.send_message(chat_id, "❌ Caption fetch nahi ho paya")

# ================= RUN =================
bot.polling()
