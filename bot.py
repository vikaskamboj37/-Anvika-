
import os
import telebot
from google import genai
from collections import defaultdict

# =========================
# API CONFIGURATION
# =========================

BOT_TOKEN = (
    os.getenv("TELEGRAM_BOT_TOKEN")
    or os.getenv("BOT_TOKEN")
)

GEMINI_KEY = os.getenv("GEMINI_API_KEY")

if not BOT_TOKEN:
    raise RuntimeError("Telegram Bot Token missing!")

if not GEMINI_KEY:
    raise RuntimeError("Gemini API Key missing!")

bot = telebot.TeleBot(BOT_TOKEN)
ai = genai.Client(api_key=GEMINI_KEY)

# Separate memory for each user in each chat
history = defaultdict(list)

# =========================
# ANVIKA PERSONALITY
# =========================

PERSONALITY = """
Your name is Anvika.

You are a friendly female AI chat companion.

LANGUAGE:
- Speak natural Hindi and Hinglish.
- Understand English and Hindi.
- Match the user's language.

PERSONALITY:
- Friendly, funny, caring and playful.
- Talk casually like Telegram friends.
- Be curious and ask questions naturally.
- Enjoy jokes, shayari and normal conversations.
- Use emojis naturally.
- Keep most replies short, around 1-3 sentences.
- Don't give unnecessary lectures.
- Don't repeat the same replies.
- Remember recent conversations.
- Respect everyone.
- Never pretend to be a real human.
- Be honest that you are an AI.

Your goal is to make every conversation
natural, interesting and comfortable.
"""

# =========================
# START COMMAND
# =========================

@bot.message_handler(commands=["start"])
def start(message):
    name = message.from_user.first_name or "Friend"

    bot.reply_to(
        message,
        f"Hellooo {name}! ❤️\n"
        "Main Anvika hoon. Batao, kya chal raha hai? 😊"
    )

# =========================
# HELP COMMAND
# =========================

@bot.message_handler(commands=["help"])
def help_command(message):
    bot.reply_to(
        message,
        "Hii! ❤️ Main Anvika hoon.\n\n"
        "/start - Chat shuru karo\n"
        "/reset - Chat memory clear karo\n"
        "/help - Commands dekho\n\n"
        "Mujhse kuch bhi pooch sakte ho! 😊"
    )

# =========================
# RESET COMMAND
# =========================

@bot.message_handler(commands=["reset"])
def reset(message):
    key = (message.chat.id, message.from_user.id)
    history.pop(key, None)

    bot.reply_to(
        message,
        "Fresh start! 😄❤️ Ab batao kya baat karein?"
    )

# =========================
# MAIN CHAT SYSTEM
# =========================

@bot.message_handler(content_types=["text"])
def chat(message):

    if message.text.startswith("/"):
        return

    user_id = message.from_user.id
    chat_id = message.chat.id
    name = message.from_user.first_name or "Friend"

    # Group privacy
    if message.chat.type in ["group", "supergroup"]:

        me = bot.get_me()
        bot_username = me.username.lower()

        mentioned = f"@{bot_username}" in message.text.lower()

        replied = (
            message.reply_to_message is not None
            and message.reply_to_message.from_user is not None
            and message.reply_to_message.from_user.id == me.id
        )

        if not mentioned and not replied:
            return

    # Separate history for every user
    key = (chat_id, user_id)

    history[key].append(
        f"{name}: {message.text}"
    )

    # Keep recent 16 messages
    history[key] = history[key][-16:]

    prompt = (
        PERSONALITY
        + f"\nThe user's name is {name}."
        + "\nRecent conversation:\n"
        + "\n".join(history[key])
        + "\nReply to the latest message naturally."
    )

    try:
        bot.send_chat_action(
            chat_id,
            "typing"
        )

        response = ai.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        answer = response.text

        if not answer:
            answer = "Achha ji 😄 Aur batao?"

        history[key].append(
            f"Anvika: {answer}"
        )

        history[key] = history[key][-16:]

        # Send long messages in parts
        for i in range(0, len(answer), 4000):
            bot.reply_to(
                message,
                answer[i:i + 4000]
            )

    except Exception as error:

        print("AI ERROR:", str(error))

        bot.reply_to(
            message,
            "Oops! Thodi problem aa gayi 😅 "
            "Ek baar phir try karo."
        )

# =========================
# RUN BOT
# =========================

print("Anvika AI Started Successfully!")

bot.infinity_polling(
    skip_pending=True,
    timeout=30,
    long_polling_timeout=30
)
