import os
import uuid
import threading
import requests
from flask import Flask, request, jsonify
from video_editor import edit_video_pro

app = Flask(__name__)

WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "mybot123")
API = "https://graph.facebook.com/v21.0"
GRAPH_URL = f"{API}/{PHONE_NUMBER_ID}/messages"
AUTH = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
MAX_UPLOAD = 16 * 1024 * 1024  # WhatsApp video limit

seen_ids = set()                 # ignore Meta retries
seen_lock = threading.Lock()
user_aspect = {}                 # remembers 9:16 or 16:9 per user


def send_text(to, text):
    data = {"messaging_product": "whatsapp", "to": to,
            "type": "text", "text": {"body": text}}
    r = requests.post(GRAPH_URL, headers=AUTH, json=data, timeout=30)
    if not r.ok:
        print("send_text failed:", r.status_code, r.text)


def send_video(to, video_path, caption):
    with open(video_path, "rb") as f:
        files = {"file": (os.path.basename(video_path), f, "video/mp4")}
        form = {"messaging_product": "whatsapp", "type": "video/mp4"}
        r = requests.post(f"{API}/{PHONE_NUMBER_ID}/media", headers=AUTH,
                          data=form, files=files, timeout=300)
    if not r.ok:
        raise RuntimeError(f"media upload failed: {r.status_code} {r.text}")
    media_id = r.json()["id"]

    data = {"messaging_product": "whatsapp", "to": to, "type": "video",
            "video": {"id": media_id, "caption": caption}}
    r = requests.post(GRAPH_URL, headers=AUTH, json=data, timeout=30)
    if not r.ok:
        raise RuntimeError(f"send video failed: {r.status_code} {r.text}")


def download_media(media_id):
    r = requests.get(f"{API}/{media_id}", headers=AUTH, timeout=30)
    r.raise_for_status()
    url = r.json()["url"]
    path = f"/tmp/{uuid.uuid4()}.mp4"
    with requests.get(url, headers=AUTH, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        with open(path, "wb") as f:
            for chunk in resp.iter_content(1024 * 1024):
                f.write(chunk)
    return path


def process_video(from_number, media_id):
    input_path = output_path = None
    try:
        send_text(from_number, "Got it ✅ Editing your video... Give me 2-3 mins 🎬")
        input_path = download_media(media_id)
