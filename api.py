"""Serve the UI and connect each endpoint to a small use-case module."""

import re

from flask import Flask, abort, request, send_from_directory
from werkzeug.exceptions import HTTPException

from usecases.file_verification import hash_file, verify_file
from usecases.password_hashing import hash_password, verify_password

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MiB per request.


@app.get("/")
def index():
    return send_from_directory(app.root_path, "index.html")


def json_string(name):
    data = request.get_json()
    value = data.get(name) if isinstance(data, dict) else None
    if not isinstance(value, str) or not value:
        abort(400, description=f"'{name}' must be a non-empty string.")
    return value


@app.post("/api/password/hash")
def password_hash():
    return {"hash": hash_password(json_string("password"))}


@app.post("/api/password/verify")
def password_verify():
    password = json_string("password")
    stored_hash = json_string("hash")
    return {"valid": verify_password(password, stored_hash)}


def uploaded_file():
    file = request.files.get("file")
    if file is None or not file.filename:
        abort(400, description="Choose a file to upload.")
    return file.stream


@app.post("/api/file/hash")
def file_hash():
    return {"hash": hash_file(uploaded_file())}


@app.post("/api/file/verify")
def file_verify():
    expected_hash = request.form.get("hash", "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
        abort(400, description="Expected hash must be 64 hexadecimal characters.")
    return {"valid": verify_file(uploaded_file(), expected_hash)}


@app.errorhandler(HTTPException)
def http_error(error):
    return {"error": error.description}, error.code


if __name__ == "__main__":
    app.run()
