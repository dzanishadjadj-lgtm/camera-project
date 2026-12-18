from flask import Flask, request, jsonify
import os
import requests

app = Flask(__name__)

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

@app.route("/send-photo", methods=["POST"])
def send_photo():
    if not TOKEN or not CHAT_ID:
        return jsonify({"error": "Server not configured"}), 500

    photo = request.files.get("photo")
    if not photo:
        return jsonify({"error": "No photo received"}), 400

    response = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendPhoto",
        data={"chat_id": CHAT_ID},
        files={"photo": (photo.filename or "photo.jpg", photo.stream, "image/jpeg")},
        timeout=30
    )

    return jsonify({"sent": response.ok}), (200 if response.ok else 502)

if __name__ == "__main__":
   app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))