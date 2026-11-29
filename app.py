import os, requests, uuid
from flask import Flask, request, jsonify
from video_editor import edit_video_pro

app = Flask(__name__)
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "mybot123")
GRAPH_URL = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"

def send_text(to, text):
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    data = {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": text}}
    requests.post(GRAPH_URL, headers=headers, json=data)

def send_video(to, video_path, caption):
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
    with open(video_path, 'rb') as f:
        files = {'file': (os.path.basename(video_path), f, 'video/mp4'), 'messaging_product': (None, 'whatsapp'), 'type': (None, 'video/mp4')}
        r = requests.post(f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/media", headers=headers, files=files)
    media_id = r.json().get('id')
    headers2 = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    data = {"messaging_product": "whatsapp", "to": to, "type": "video", "video": {"id": media_id, "caption": caption}}
    requests.post(GRAPH_URL, headers=headers2, json=data)

def download_media(media_id):
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
    url = requests.get(f"https://graph.facebook.com/v21.0/{media_id}", headers=headers).json().get('url')
    video_bytes = requests.get(url, headers=headers).content
    path = f"/tmp/{uuid.uuid4()}.mp4"
    open(path, 'wb').write(video_bytes)
    return path

@app.route("/webhook", methods=["GET"])
def verify():
    if request.args.get("hub.verify_token") == VERIFY_TOKEN:
        return request.args.get("hub.challenge")
    return "Invalid", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    try:
        msg = data['entry'][0]['changes'][0]['value']['messages'][0]
        from_number = msg['from']
        if msg['type'] == 'video':
            send_text(from_number, "Got it ✅ Editing your video... Give me 2-3 mins 🎬")
            input_path = download_media(msg['video']['id'])
            output_path = f"/tmp/edited_{uuid.uuid4()}.mp4"
            edit_video_pro(input_path, output_path, aspect="9:16")
            send_video(from_number, output_path, "Done! 🔥 Your pro edited video is ready.")
        elif msg['type'] == 'text':
            send_text(from_number, "Send me a video and I'll edit it professionally! 🎬")
    except Exception as e:
        print("Error:", e)
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
