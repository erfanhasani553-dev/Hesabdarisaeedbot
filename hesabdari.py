import requests
import time
import json
import os
from datetime import datetime, timedelta

TOKEN = "8853936055:AAEFlmYO_L0pjB5ogWL2wR-pcvUJ0SCicFw"
URL = f"https://api.telegram.org/bot{TOKEN}"

FILE_NAME = "data.json"
offset = 0


def load_data():
    if not os.path.exists(FILE_NAME):
        return {}

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 🛡️ اگر خراب بود ریست کن
        if not isinstance(data, dict):
            return {}

        return data

    except:
        return {}


def save_data(data):
    with open(FILE_NAME, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def send(chat_id, text):
    requests.get(URL + "/sendMessage", params={
        "chat_id": chat_id,
        "text": text
    })


def handle(msg):

    text = msg.get("text")
    if not text:
        return

    text = text.strip()
    chat_id = msg["chat"]["id"]
    user_id = str(msg["from"]["id"])

    data = load_data()

    if user_id not in data or not isinstance(data[user_id], list):
        data[user_id] = []

    # ---------------- مجموع ----------------
    if text == "مجموع":

        total = sum(
            item.get("amount", 0)
            for item in data[user_id]
            if isinstance(item, dict)
        )

        send(chat_id, f"💰 مجموع:\n{total:,} تومان")
        return

    # ---------------- هفتگی ----------------
    if text == "گزارش هفتگی":

        week = datetime.now() - timedelta(days=7)
        total = 0

        for item in data[user_id]:
            try:
                if isinstance(item, dict):
                    if datetime.fromisoformat(item.get("date", "")) >= week:
                        total += item.get("amount", 0)
            except:
                pass

        send(chat_id, f"📊 ۷ روز اخیر:\n{total:,} تومان")
        return

    # ---------------- عدد ----------------
    try:
        amount = int(text) * 1000

        data[user_id].append({
            "amount": amount,
            "date": datetime.now().isoformat()
        })

        save_data(data)

        total = sum(x["amount"] for x in data[user_id] if isinstance(x, dict))

        if amount >= 0:
            send(chat_id, f"✅ {amount:,} تومان اضافه شد\n💰 مجموع: {total:,}")
        else:
            send(chat_id, f"🔻 {abs(amount):,} تومان کم شد\n💰 مجموع: {total:,}")

    except:
        if text == "محموع":
            send(chat_id, "❌ منظورت 'مجموع' بود؟ 😄")
        else:
            send(chat_id,
                "❌ فقط اینا:\n"
                "100\n-50\nمجموع\nگزارش هفتگی"
            )


def get_updates():
    global offset

    r = requests.get(URL + "/getUpdates", params={
        "offset": offset,
        "timeout": 10
    })

    return r.json().get("result", [])


print("ربات روشن شد ✅")

while True:
    try:
        updates = get_updates()

        for u in updates:
            offset = u["update_id"] + 1

            if "message" in u:
                handle(u["message"])

    except Exception as e:
        print("LOOP ERROR:", e)
        time.sleep(2)