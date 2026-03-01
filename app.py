import os
import yt_dlp
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# আপনার API এবং Bot Token
API_ID = 39063946
API_HASH = "4431c7088c1dcaec43130de8c3641a6f"
BOT_TOKEN = "7988731565:AAGzMDLZEVVBCmgv4oEkfBahbDSV351k5a8"

app = Client("yt_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

@app.on_message(filters.command("start"))
async def start(client, message):
    await message.reply_text(
        "📥 **SL YouTube Downloader**\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "লিংক পাঠান এবং MP3 বা MP4 সিলেক্ট করুন।\n"
        "━━━━━━━━━━━━━━━━━━"
    )

@app.on_message(filters.regex(r"(https?://[^\s]+)"))
async def link_handler(client, message):
    url = message.text
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎬 Video (MP4)", callback_data=f"vid_{url}")],
        [InlineKeyboardButton("🎵 Audio (MP3)", callback_data=f"aud_{url}")]
    ])
    await message.reply_text("কিভাবে ডাউনলোড করতে চান?", reply_markup=keyboard)

@app.on_callback_query(filters.regex(r"^vid_") | filters.regex(r"^aud_"))
async def choice_callback(client, callback_query):
    data = callback_query.data
    url = data.split("_", 1)[1]
    if data.startswith("vid_"):
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("720p", callback_data=f"q_720_{url}")],
            [InlineKeyboardButton("480p", callback_data=f"q_480_{url}")]
        ])
        await callback_query.edit_message_text("ভিডিও কোয়ালিটি সিলেক্ট করুন:", reply_markup=keyboard)
    else:
        await download_now(client, callback_query, url, "mp3")

@app.on_callback_query(filters.regex(r"^q_"))
async def quality_callback(client, callback_query):
    data = callback_query.data.split("_")
    await download_now(client, callback_query, data[2], "mp4", data[1])

async def download_now(client, callback_query, url, type, quality=None):
    await callback_query.edit_message_text("প্রসেসিং হচ্ছে...")
    ydl_opts = {'outtmpl': 'video.%(ext)s', 'max_filesize': 2048*1024*1024}
    if type == "mp3":
        ydl_opts.update({'format': 'bestaudio', 'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}]})
    else:
        ydl_opts.update({'format': f'bestvideo[height<={quality}]+bestaudio/best'})

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            f_path = ydl.prepare_filename(info)
            if type == "mp3": f_path = f_path.rsplit(".", 1)[0] + ".mp3"
        await client.send_document(callback_query.message.chat.id, f_path)
        os.remove(f_path)
    except Exception as e:
        await callback_query.edit_message_text(f"Error: {e}")

app.run()
