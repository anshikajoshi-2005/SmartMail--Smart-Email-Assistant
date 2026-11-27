import os
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr

from flask import Flask, jsonify, render_template, request

from email_agent import process_email

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/assistant")
def assistant():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_email():
    file = request.files.get("file")

    if not file:
        return jsonify({"error": "No file uploaded"}), 400

    if not file.filename.lower().endswith(".eml"):
        return jsonify({"error": "Please upload an .eml file"}), 400

    content = file.read()
    sender = ""

    try:
        message = BytesParser(policy=policy.default).parsebytes(content)
        sender = parseaddr(str(message.get("From", "")))[1]

        body = message.get_body(preferencelist=("plain", "html"))
        if body:
            email_text = body.get_content()
        else:
            email_text = content.decode("utf-8", errors="ignore")
    except Exception:
        email_text = content.decode("utf-8", errors="ignore")

    return jsonify({"email": email_text, "sender": sender})


@app.route("/process", methods=["POST"])
def process():
    data = request.get_json(silent=True) or {}

    email_text = (data.get("email") or "").strip()
    if not email_text:
        return jsonify({"error": "Email text is required"}), 400

    sender = (data.get("sender") or "").strip()

    try:
        result = process_email(email_text, sender)
    except Exception:
        app.logger.exception("Agent run failed")
        return jsonify({"error": "Processing failed. Check server logs."}), 500

    return jsonify({
        "priority": result["priority"],
        "ticket_id": result["ticket_id"],
        "reply": result["reply"],
        "trace": result["trace"],
    })


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")