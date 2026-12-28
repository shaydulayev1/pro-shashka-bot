
import os
import requests
from flask import Flask, request

app = Flask(__name__)

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = "@birfikrlabkor"
GAME_URL = "https://t.me/Proshashkabot/proshashka_game"

API = f"https://api.telegram.org/bot{TOKEN}/"

def telegram(method, data):
    return requests.post(
        API + method, json=data, timeout=20
    ).json()

def send_message(chat_id, text, keyboard):
    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": text,
        "reply_markup": {"inline_keyboard": keyboard}
    })

@app.route("/", methods=["GET"])
def home():
    return "PRO SHASHKA BOT IS RUNNING!"

@app.route("/webhook", methods=["POST"])
def webhook():
    update = request.json

    if "message" in update:
        msg = update["message"]
        chat_id = msg["chat"]["id"]
        if msg.get("text") == "/start":
            send_message(
                chat_id,
                "👑 PRO SHASHKA botiga xush kelibsiz!\n\n"
                "Botdan foydalanish uchun kanalimizga obuna bo'ling.",
                [
                    [{"text": "📢 Kanalga obuna bo'lish",
                      "url": "https://t.me/birfikrlabkor"}],
                    [{"text": "✅ Obunani tekshirish",
                      "callback_data": "check"}]
                ]
            )

    if "callback_query" in update:
        cb = update["callback_query"]
        user_id = cb["from"]["id"]
        chat_id = cb["message"]["chat"]["id"]

        result = telegram("getChatMember", {
            "chat_id": CHANNEL,
            "user_id": user_id
        })

        if result.get("ok"):
            member = result["result"]
            status = member["status"]
            joined = status in ["creator", "administrator", "member"]
            if status == "restricted":
                joined = member.get("is_member", False)
        else:
            joined = False

        if joined:
            telegram("answerCallbackQuery", {
                "callback_query_id": cb["id"],
                "text": "Obuna tasdiqlandi! ✅"
            })
            send_message(
                chat_id,
                "👑 PRO SHASHKA botiga xush kelibsiz!\n\n"
                "Shashka o‘ynashga tayyormisiz? 🏆",
                [[{"text": "♟️ SHASHKA O‘YNASH",
                  "url": GAME_URL}]]
            )
        else:
            telegram("answerCallbackQuery", {
                "callback_query_id": cb["id"],
                "text": "Avval kanalga obuna bo‘ling! ❌",
                "show_alert": True
            })

    return "OK", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
