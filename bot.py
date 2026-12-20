import os
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telethon import TelegramClient
from telethon.sessions import StringSession

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION_STRING = os.environ["SESSION_STRING"]
CHANNEL1 = os.environ["CHANNEL1"]
CHANNEL2 = os.environ["CHANNEL2"]
OWNER_ID = int(os.environ["OWNER_ID"])

client = TelegramClient(
    StringSession(SESSION_STRING),
    API_ID,
    API_HASH
)


async def startup(app):
    await client.connect()
    if not await client.is_user_authorized():
        raise RuntimeError("Telegram user session is not authorized")


async def shutdown(app):
    await client.disconnect()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    await update.message.reply_text(
        "أهلاً بك في القادة للنشر 🌹\n\n"
        "أرسل الهاشتاق في السطر الأول، "
        "ثم نص المنشور، ثم الرابط في السطر الأخير."
    )


async def publish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    lines = update.message.text.strip().splitlines()

    if len(lines) < 3:
        await update.message.reply_text(
            "صيغة الإرسال غير صحيحة.\n\n"
            "مثال:\n"
            "#العمل_الثقافي\n"
            "نص المنشور هنا\n"
            "https://example.com"
        )
        return

    hashtag = lines[0].strip()
    link = lines[-1].strip()
    content = "\n".join(lines[1:-1]).strip()

    if not hashtag.startswith("#") or not content or not link:
        await update.message.reply_text("تأكد من الهاشتاق والنص والرابط.")
        return

    post1 = f"{hashtag}\n🔸{content}\n{link}"
    post2 = f"{hashtag}\n{content}\n{link}"

    try:
        await client.send_message(CHANNEL1, post1, link_preview=False)
        await client.send_message(CHANNEL2, post2, link_preview=False)

        await update.message.reply_text(
            "تم النشر في القناتين بنجاح 🌹"
        )

    except Exception:
        logger.exception("Publishing failed")
        await update.message.reply_text(
            "تعذر النشر. تحقق من إعدادات القنوات وحساب تيليغرام."
        )


def main():
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(startup)
        .post_shutdown(shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, publish)
    )

    app.run_polling()


if __name__ == "__main__":
    main()
