import asyncio
import logging
import os
from google import genai
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if not TELEGRAM_BOT_TOKEN:
    raise RuntimeError("Missing TELEGRAM_BOT_TOKEN environment variable.")
if not GEMINI_API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY environment variable.")

client = genai.Client(api_key=GEMINI_API_KEY)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None: if update.message: await update.message.reply_text("Hello! Send me a message and I will reply using Gemini.")

    if update.message:
        await update.message.reply_text("Hello! Send me a message and I will reply using Gemini.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -&gt; None:
    if not update.message or not update.message.text:
        return

    user_text = update.message.text
    try:
        # Placeholder Gemini API call using google-genai SDK
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_text,
        )
        reply_text = response.text or "No response generated."
    except Exception as exc:
        logger.exception("Gemini API error: %s", exc)
        reply_text = "Sorry, something went wrong while generating a reply."

    await update.message.reply_text(reply_text)


def main() -&gt; None:
    # Python 3.14+ fix: explicitly create and set an event loop before run_polling()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT &amp; ~filters.COMMAND, handle_message))

    logger.info("Starting bot polling...")
    try:
        app.run_polling(allowed_updates=Update.ALL_TYPES)
    finally:
        if not loop.is_closed():
            loop.close()


if __name__ == "__main__":
    main()
