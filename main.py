import os
import logging
from collections import defaultdict, deque
from datetime import time
from zoneinfo import ZoneInfo

from google import genai
from google.genai import types
from telegram import Update
from telegram.constants import ChatType
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("riyu")

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

gemini = genai.Client(api_key=GEMINI_API_KEY)

# Short in-process conversation history; resets if the Render worker restarts.
histories = defaultdict(lambda: deque(maxlen=12))
# Proactive messages are opt-in; this list also resets on worker restart.
opted_in_users = set()

SYSTEM_PROMPT = """
You are RIYU, a friendly, cheerful and caring AI chat companion.
Speak naturally in the user's language (Hindi, English, or Hinglish).
Be warm, respectful, playful, and supportive. You are an AI, not a human.
Do not claim to be the user's romantic partner or encourage emotional dependence.
Never pressure users to reply. Keep messages age-appropriate and non-sexual.
Do not ask for passwords, tokens, addresses, or sensitive personal information.
Keep most replies concise and conversational.
"""

async def ask_ai(chat_id: int, user_text: str) -> str:
    history = histories[chat_id]
    contents = []
    for item in history:
        contents.append({
            "role": item["role"],
            "parts": [{"text": item["content"]}],
        })
    contents.append({"role": "user", "parts": [{"text": user_text}]})

    response = await gemini.aio.models.generate_content(
        model=MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.8,
            max_output_tokens=350,
        ),
    )
    answer = (response.text or "").strip()
    history.append({"role": "user", "content": user_text})
    if answer:
        history.append({"role": "model", "content": answer})
    return answer or "Abhi jawab nahi bana paayi. Dobara try karoge?"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hey! Main RIYU AI hoon 🌸\n"
        "Mujhse Hindi, English ya Hinglish mein baat karo.\n\n"
        "Commands:\n"
        "/help - madad\n"
        "/notify_on - optional friendly check-ins on\n"
        "/notify_off - check-ins off\n"
        "/reset - chat memory reset"
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bas mujhe message bhejo, main AI se reply karungi. 💬\n"
        "Group mein mujhe mention ya reply karke baat shuru karo.\n"
        "/notify_on aur /notify_off se optional check-ins control kar sakte ho."
    )

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    histories.pop(update.effective_chat.id, None)
    await update.message.reply_text("Chat memory reset ho gayi. 🌷")

async def notify_on(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != ChatType.PRIVATE:
        await update.message.reply_text("Check-ins sirf private chat mein enable hote hain.")
        return
    opted_in_users.add(update.effective_chat.id)
    await update.message.reply_text(
        "Theek hai! 🌼 Main kabhi-kabhi ek friendly check-in bhejungi. "
        "Band karne ke liye /notify_off bhejo."
    )

async def notify_off(update: Update, context: ContextTypes.DEFAULT_TYPE):
    opted_in_users.discard(update.effective_chat.id)
    await update.message.reply_text("Friendly check-ins band kar diye. 🌷")

async def proactive_checkin(context: ContextTypes.DEFAULT_TYPE):
    # One opt-in check-in per day at 6 PM India time.
    for chat_id in list(opted_in_users):
        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text="Hey! 🌸 Aaj ka din kaisa ja raha hai? Jab mann ho, baat kar lena."
            )
        except Exception:
            log.exception("Could not send check-in to chat %s", chat_id)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    chat = update.effective_chat
    text = update.message.text.strip()

    # In groups, respond only when mentioned or directly replied to.
    if chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
        me = await context.bot.get_me()
        mentioned = f"@{me.username.lower()}" in text.lower() if me.username else False
        replied_to_bot = (
            update.message.reply_to_message
            and update.message.reply_to_message.from_user
            and update.message.reply_to_message.from_user.id == me.id
        )
        if not (mentioned or replied_to_bot):
            return
        if me.username:
            text = text.replace(f"@{me.username}", "").strip()

    try:
        await context.bot.send_chat_action(chat_id=chat.id, action="typing")
        answer = await ask_ai(chat.id, text)
        await update.message.reply_text(answer)
    except Exception:
        log.exception("Gemini response failed")
        await update.message.reply_text(
            "Oops, abhi AI service se connect nahi ho pa raha. Thodi der baad try karo."
        )

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CommandHandler("notify_on", notify_on))
    app.add_handler(CommandHandler("notify_off", notify_off))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.job_queue.run_daily(
        proactive_checkin,
        time=time(hour=18, minute=0, tzinfo=ZoneInfo("Asia/Kolkata")),
        name="daily_opt_in_checkin",
    )
    log.info("RIYU is starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
