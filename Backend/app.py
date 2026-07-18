import os

from flask import Flask, request, jsonify
from flask_cors import CORS

from chatbot import get_response

app = Flask(__name__)
CORS(app)  # In production, restrict origins: CORS(app, origins=["https://your-frontend.com"])


@app.route("/")
def home():
    return jsonify({"status": "ok", "message": "Student Support Chatbot API is running!"})


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Field 'message' is required and cannot be empty."}), 400

    try:
        bot_reply = get_response(user_message)
    except Exception as exc:  # keep the API resilient to unexpected failures
        app.logger.exception("Error while generating chatbot response")
        return jsonify({"error": "Something went wrong while generating a response."}), 500

    return jsonify({"response": bot_reply})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
