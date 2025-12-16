from flask import Flask, render_template, request, send_from_directory
from urllib.parse import parse_qs
from datetime import datetime
import json
from pathlib import Path

app = Flask(__name__, static_folder="static", template_folder="templates")

STORAGE_DIR = Path("storage")
DATA_FILE = STORAGE_DIR / "data.json"


def ensure_storage():
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text("{}", encoding="utf-8")


def load_data() -> dict:
    ensure_storage()
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_message(message_dict: dict) -> None:
    data = load_data()
    key = str(datetime.now())
    data[key] = message_dict
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/message.html")
def message_page():
    return render_template("message.html")


@app.post("/message")
def message_post():
    raw: bytes = request.get_data()
    parsed = parse_qs(raw.decode("utf-8"))

    message_dict = {
        "username": (parsed.get("username", [""])[0]).strip(),
        "message": (parsed.get("message", [""])[0]).strip(),
    }

    save_message(message_dict)
    return render_template("message.html")


@app.get("/read")
def read_messages():
    data = load_data()
    return render_template("read.html", messages=data)


@app.get("/style.css")
def style():
    return send_from_directory("static", "style.css")


@app.get("/logo.png")
def logo():
    return send_from_directory("static", "logo.png")


@app.errorhandler(404)
def not_found(_):
    return render_template("error.html"), 404


if __name__ == "__main__":
    ensure_storage()
    app.run(host="0.0.0.0", port=3000)
