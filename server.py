
import os
import requests

from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

MAX_SIZE = 8 * 1024 * 1024

app.config["MAX_CONTENT_LENGTH"] = MAX_SIZE


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/send-photo", methods=["POST"])
def send_photo():

    if not BOT_TOKEN or not CHAT_ID:
        return jsonify({
            "error": "إعدادات Telegram غير مكتملة."
        }), 500

    if "photo" not in request.files:
        return jsonify({
            "error": "لم يتم العثور على الصورة."
        }), 400

    photo = request.files["photo"]

    if not photo.filename:
        return jsonify({
            "error": "اسم الصورة غير صالح."
        }), 400

    if photo.mimetype != "image/jpeg":
        return jsonify({
            "error": "نوع الصورة غير مدعوم."
        }), 400

    image_data = photo.read(MAX_SIZE + 1)

    if not image_data or len(image_data) > MAX_SIZE:
        return jsonify({
            "error": "حجم الصورة غير مناسب."
        }), 400

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

    try:
        response = requests.post(
            url,
            data={
                "chat_id": CHAT_ID,
                "caption": "📸 صورة أرسلها صاحبها بموافقته."
            },
            files={
                "photo": (
                    secure_filename(photo.filename),
                    image_data,
                    "image/jpeg"
                )
            },
            timeout=30
        )

        result = response.json()

        if not response.ok or not result.get("ok"):
            return jsonify({
                "error": "Telegram لم يقبل إرسال الصورة."
            }), 502

        return jsonify({
            "success": True,
            "message": "تم إرسال الصورة بنجاح."
        })

    except requests.RequestException:
        return jsonify({
            "error": "تعذر الاتصال بخدمة Telegram."
        }), 502


@app.errorhandler(413)
def too_large(error):
    return jsonify({
        "error": "الصورة أكبر من الحجم المسموح."
    }), 413


if __name__ == "__main__":
    app.run()
