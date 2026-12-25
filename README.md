# RIYU AI — Gemini version

Telegram AI chatbot starter for a Render Background Worker.

## Included
- Gemini-powered Hindi, English, and Hinglish chat
- Short in-memory conversation context
- Group replies only on mention or reply to the bot
- Optional daily friendly check-in after `/notify_on`
- `/notify_off`, `/reset`, and `/help`

## GitHub
Create a repository such as `riyu-ai-bot` and upload all files in this folder.
Never upload API keys or Telegram bot tokens.

## Render deployment
1. In Render, choose New + -> Blueprint and connect this GitHub repository.
2. Render reads `render.yaml` and creates a Background Worker.
3. Add environment variables in the Render service:
   - `BOT_TOKEN`: Telegram token from BotFather
   - `GEMINI_API_KEY`: your Gemini API key
   - `GEMINI_MODEL`: `gemini-2.5-flash` (optional; default is set)
4. Deploy and inspect Logs for `RIYU is starting...`.

## Test
Open the Telegram bot, send `/start`, then send a message.
In groups, mention the bot or reply to one of its messages.

## Notes
- Keep secrets only in Render Environment Variables.
- Gemini API usage may have quotas or charges depending on your account and model.
- Proactive messages are opt-in: users must send `/notify_on`; `/notify_off` disables them.
- Chat history and opt-in status are in memory and reset on worker restart/redeploy.
  A persistent database is needed for durable memory and subscriptions.
- RIYU is an AI companion, not a human or romantic partner. It must not pressure users to chat.
