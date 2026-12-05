import os
import json
import requests
from dotenv import load_dotenv
from data import last_update_id
from data import last
load_dotenv()
TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
URL_UPD = f"https://api.telegram.org/bot{TOKEN}/getUpdates"

def send(text):
    buttons = {"inline_keyboard": [[{
        "text": "I like it", "callback_data": "1"
    },
    {
        "text": "I don't like it", "callback_data": "0"
    }
    ]]}    
    data = {"chat_id": CHAT_ID, "text": text, "reply_markup": json.dumps(buttons)}
    try:
        r = requests.post(URL,timeout=15, data=data)
    except Exception as e:
        print(type(e).__name__)
        return None
    answer = r.json()
    if answer["ok"] == True:
        return answer["result"]["message_id"]
    return None


def get_feedback():
    try:
        r = requests.get(URL_UPD, 
                         params={"offset": last_update_id() + 1},
                         timeout=15)
    except Exception as e:
        print(type(e).__name__)
        return None
    feedback = r.json()
    for upd in feedback["result"]:
        if "callback_query" in upd:
            cq = upd["callback_query"]
            #print(cq["data"], cq["message"]["message_id"])
        last(upd["update_id"])