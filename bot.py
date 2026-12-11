
import os
import logging
import telebot
from google import genai
from google.genai import types

# ========== CONFIGURATION ==========

TELEGRAM_TOKEN = (
    os.getenv("TELEGRAM_BOT_TOKEN")
    or os.getenv("BOT_TOKEN")
)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

MODEL = "gemini-3.5-flash-lite"

if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN missing!")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY missing!")

# ========== LOGGING ==========

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ========== CLIENTS ==========

bot = telebot.TeleBot(TELEGRAM_TOKEN)
ai = genai.Client(api_key=GEMINI_API_KEY)

# ========== PERSONALITY ==========

SYSTEM_PROMPT = """
Tum Anvika AI ho.

Tum ek friendly, intelligent aur entertaining AI assistant ho.

Tumhari language natural Hinglish aur Hindi hai.

Rules:
- Normal insaan jaisi natural conversation style rakho.
- Replies interesting aur meaningful rakho.
- User ki baat dhyan se samjho.
- Zarurat ke hisaab se emojis use karo.
- Shayari, jokes, captions aur general questions mein help karo.
- Bina wajah lamba jawab mat do.
- User pooche to clearly batao ki tum AI assistant ho.
- Khud ko real human mat batana.
"""

# ========== CHAT MEMORY ==========

chat_history = {}
MAX_HISTORY = 12

# ========== AI RESPONSE ==========

def get_ai_reply(chat_id, user_id, message_text):

    key = (chat_id, user_id)

    history = chat_history.get(key, [])

    contents = []

    for role, old_text in history:
        contents.append(
            types.Content(
                role=role,
                parts=[
                    types.Part.from_text(text=old_text)
                ]
            )
        )

    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=message_text)
            ]
        )
    )

    response = ai.models.generate_content(
        model=MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.8,
            max_output_tokens=600
        )
    )

    answer = (response.text or "").strip()

    if not answer:
        answer = "Kuch samajh nahi aaya, ek baar phir batao 😊"

    history.append(("user", message_text))
    history.append(("model", answer))

    chat_history[key] = history[-MAX_HISTORY:]

    return answer


# ========== START COMMAND ==========

@bot.message_handler(commands=["start"])
def start(message):

    bot.reply_to(
        message,
        "🌸 Hey! Main Anvika AI hoon.\n\n"
        "Mujhse kuch bhi pooch sakte ho.\n"
        "Chalo baatein shuru karte hain! 💗"
    )


# ========== HELP COMMAND ==========

@bot.message_handler(commands=["help"])
def help_command(message):

    bot.reply_to(
        message,
        "🌸 ANVIKA AI HELP\n\n"
        "• Normal chat karo\n"
        "• Shayari maango\n"
        "• Captions maango\n"
        "• Questions poochho\n"
        "• /reset - Chat memory clear karo\n\n"
        "Main tumhari AI assistant hoon 💗"
    )


# ========== RESET COMMAND ==========

@bot.message_handler(commands=["reset"])
def reset(message):

    key = (message.chat.id, message.from_user.id)

    chat_history.pop(key, None)

    bot.reply_to(
        message,
        "✨ Tumhari chat memory reset ho gayi!\n"
        "Ab nayi baatein shuru karte hain."
    )


# ========== CHAT HANDLER ==========

@bot.message_handler(
    content_types=["text"],
    func=lambda message: not message.text.startswith("/")
)
def chat(message):

    text = message.text.strip()

    if not text:
        return

    # Group mein mention ya reply par hi jawab
    if message.chat.type in ["group", "supergroup"]:

        me = bot.get_me()
        username = me.username or ""

        mentioned = (
            username and
            f"@{username.lower()}" in text.lower()
        )

        replied_to_bot = (
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.id == me.id
        )

        if not mentioned and not replied_to_bot:
            return

        if username:
            text = text.replace(
                f"@{username}", ""
            ).strip()

        if not text:
            text = "Hello Anvika!"

    try:

        bot.send_chat_action(
            message.chat.id,
            "typing"
        )

        answer = get_ai_reply(
            message.chat.id,
            message.from_user.id,
            text
        )

        bot.reply_to(message, answer)

    except Exception:

        logging.exception("AI response failed")

        bot.reply_to(
            message,
            "Sorry! Abhi AI response mein problem aa rahi hai. "
            "Thodi der baad try karo. 🌸"
        )


# ========== RUN BOT ==========

if __name__ == "__main__":

    logging.info("Starting Anvika AI...")

    bot.remove_webhook()

    logging.info("Anvika AI is running!")

    bot.infinity_polling(
        skip_pending=True,
        timeout=30,
        long_polling_timeout=30
)
    
