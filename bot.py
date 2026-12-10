
import os
import telebot
from google import genai

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]

bot = telebot.TeleBot(BOT_TOKEN)
ai = genai.Client(api_key=GEMINI_KEY)

history = {}

PERSONALITY = """
Your name is Anvika.
You are a friendly conversational AI.
Talk naturally in Hindi and Hinglish.
Be sweet, funny, caring and respectful.
Keep replies short and natural like Telegram chats.
Use emojis naturally.
Don't sound robotic or give long lectures.
Never pretend to be a real human.
"""

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "Hii ❤️ Main Anvika hoon! Batao, kya chal raha hai?"
    )

@bot.message_handler(commands=["reset"])
def reset(message):
    history.pop(message.from_user.id, None)
    bot.reply_to(message, "Chalo, fresh baat shuru karte hain ❤️")

@bot.message_handler(content_types=["text"])
def chat(message):
    uid = message.from_user.id

    if uid not in history:
        history[uid] = []

    history[uid].append("User: " + message.text)

    prompt = PERSONALITY + "\n\n" + "\n".join(history[uid][-12:])

    try:
        response = ai.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        answer = response.text or "Achha ❤️ Aur batao?"
        history[uid].append("Anvika: " + answer)

        bot.reply_to(message, answer[:4000])

    except Exception as e:
        print("AI Error:", str(e))
        bot.reply_to(message, "Oops! Thodi problem aa gayi. Dobara try karo ❤️")

print("Anvika AI is running!")
bot.infinity_polling()
