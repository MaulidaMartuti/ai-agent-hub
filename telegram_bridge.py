import os
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

load_dotenv()

API_URL = "http://127.0.0.1:8000/chat"
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pesan_user = update.message.text
    # Teruskan pesan Telegram ke otak AI yang sama (brain_server.py)
    res = requests.post(
        API_URL,
        json={"message": pesan_user, "channel": "Telegram"},
        headers={"x-api-token": "token-staff"},
    )
    if res.status_code == 200:
        balasan = res.json()["reply"]
    else:
        balasan = "Maaf, sedang ada kendala koneksi ke server pusat."

    await update.message.reply_text(balasan)

if __name__ == "__main__":
    print("Bridge Telegram aktif! Silakan chat bot kamu di Telegram...")
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()