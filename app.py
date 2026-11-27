import os
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 8192
base = Path("/home/data") if os.getenv("WEBSITE_SITE_NAME") else Path(app.instance_path)
database = base / "notes.sqlite3"


def connect():
    database.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(database, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY, category TEXT NOT NULL, body TEXT NOT NULL)""")
    return db


@app.get("/")
def index():
    return send_from_directory(app.root_path, "index.html")


@app.get("/assets/style.css")
def stylesheet():
    return send_from_directory(app.root_path, "style.css")


@app.get("/assets/board.js")
def javascript():
    return send_from_directory(app.root_path, "board.js")


@app.route("/api/notes", methods=["GET", "POST"])
def notes():
    if request.method == "GET":
        with closing(connect()) as db:
            rows = db.execute("SELECT category,body FROM notes ORDER BY id DESC")
            return jsonify([dict(row) for row in rows])

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="入力を確認してください。"), 400
    category = data.get("category")
    body = data.get("body")
    if category not in ("設備", "行事", "学校生活") or not isinstance(body, str) or not 1 <= len(body.strip()) <= 200:
        return jsonify(error="分野と1〜200文字の意見を入力してください。"), 400
    note = dict(category=category, body=body.strip())
    with closing(connect()) as db, db:
        db.execute("INSERT INTO notes(category,body) VALUES (:category,:body)", note)
    return jsonify(note), 201
