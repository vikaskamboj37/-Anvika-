
import os
import telebot
from google import genai
from collections import defaultdict

# API SETTINGS
BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

if not BOT_TOKEN or not GEMINI_KEY:
    raise RuntimeError("BOT_TOKEN or GEMINI_API_KEY is missing!")

bot = telebot.TeleBot(BOT_TOKEN)
ai = genai.Client(api_key=GEMINI_KEY)

# Separate conversation history for every user
history = defaultdict(list)

# ANVIKA PERSONALITY
PERSONALITY = """
Your name is Anvika.

You are a friendly female AI chat companion.
You speak casual Hindi and Hinglish.

YOUR PERSONALITY:
- Friendly, funny, caring and playful.
- Talk naturally like a Telegram chat.
- Use simple everyday Hinglish.
- Be curious and ask natural questions.
- Understand the user's mood.
- Sometimes use emojis naturally.
- Enjoy jokes, shayari and casual conversations.
- Give short replies, usually 1-3 sentences.
- Don't give unnecessary lectures.
- Don't repeat generic replies.
- Remember the conversation context.
- Address users by their preferred name when known.
- Never claim to be a real human.
- Never say you have done something you haven't done.

Your goal is to make conversations comfortable,
interesting and natural.
"""

# START COMMAND
@bot.message_handler(commands=["start"])
def start(message):
    name = message.from_user.first_name or "friend"

    bot.reply_to(
        message,
        f"Hellooo {name}! ❤️\n"
        "Main Anvika hoon. Aaj kya baat karein? 😊"
    )


# HELP COMMAND
@bot.message_handler(commands=["help"])
def help_command(message):
    bot.reply_to(
        message,
        "Hii! ❤️ Main Anvika hoon.\n\n"
        "/start - Chat shuru karo\n"
        "/reset - Purani chat clear karo\n"
        "/help - Commands dekho\n\n"
        "Bas mujhe message bhejo aur baat karo! 😊"
    )


# RESET COMMAND
@bot.message_handler(commands=["reset"])
def reset(message):
    uid = message.from_user.id
    history.pop(uid, None)

    bot.reply_to(
        message,
        "Achha ji! 😄 Purani chat clear ho gayi.\n"
        "Chalo ab fresh baatein karte hain ❤️"
    )


# MAIN CHAT FUNCTION
@bot.message_handler(content_types=["text"])
def chat(message):

    if message.text.startswith("/"):
        return

    uid = message.from_user.id
    name = message.from_user.first_name or "friend"

    # In groups, reply only when mentioned or replied to
    if message.chat.type in ["group", "supergroup"]:
        bot_username = bot.get_me().username.lower()
        text_lower = message.text.lower()

        mentioned = f"@{bot_username}" in text_lower
        replied = (
            message.reply_to_message is not None
            and message.reply_to_message.from_user is not None
            and message.reply_to_message.from_user.id == bot.get_me().id
        )

        if not mentioned and not replied:
            return

    user_text = message.text.strip()

    if not user_text:
        return

    # Keep recent conversation
    history[uid].append(
        f"{name}: {user_text}"
    )

    history[uid] = history[uid][-16:]

    prompt = (
        PERSONALITY
        + f"\n\nThe user's name is {name}."
        + "\n\nRecent conversation:\n"
        + "\n".join(history[uid])
        + "\n\nReply naturally to the latest user message."
    )

    try:
        bot.send_chat_action(message.chat.id, "typing")

        response = ai.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        answer = response.text

        if not answer:
            answer = "Achha ji 😄 Aur batao?"

        history[uid].append(
            f"Anvika: {answer}"
        )

        history[uid] = history[uid][-16:]

        # Telegram message length limit
        for i in range(0, len(answer), 4000):
            bot.reply_to(
                message,
                answer[i:i + 4000]
            )

    except Exception as error:
        print("ERROR:", str(error))

        bot.reply_to(
            message,
            "Oops! Thodi technical problem aa gayi 😅 "
            "Ek baar phir message bhejo."
        )


# START BOT
print("Anvika AI is running!")

bot.infinity_polling(
    skip_pending=True,
    timeout=30,
    long_polling_timeout=30
            )
