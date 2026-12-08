# Hashing in practice

A small Python demo with one module per use case, a Flask API, and a plain HTML
page with a tab for each example. No database, frontend framework, or build step.

## Run

Requires Python 3.11 or newer.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python api.py
```

Open http://127.0.0.1:5000. The API serves `index.html` directly.

## Files

| File                            | Purpose                                                               |
| ------------------------------- | --------------------------------------------------------------------- |
| `usecases/password_hashing.py`  | Hash and verify passwords using scrypt with a random salt.            |
| `usecases/file_verification.py` | Hash a binary stream with SHA-256 and compare it to an expected hash. |
| `api.py`                        | Validate requests, call the use-case functions, and serve the UI.     |
| `index.html`                    | Two tabs using plain HTML, CSS, and JavaScript.                       |

File verification checks file integrity, not certificate signatures, trust, or expiry.

## API

| POST endpoint          | Request                                             | Response                                |
| ---------------------- | --------------------------------------------------- | --------------------------------------- |
| `/api/password/hash`   | JSON: `{"password": "hello"}`                       | `{"hash": "scrypt:..."}`                |
| `/api/password/verify` | JSON: `{"password": "hello", "hash": "scrypt:..."}` | `{"valid": true}`                       |
| `/api/file/hash`       | Multipart form: `file`                              | `{"hash": "64 hexadecimal characters"}` |
| `/api/file/verify`     | Multipart form: `file`, `hash`                      | `{"valid": true}`                       |

Invalid requests return a JSON `error` and an appropriate HTTP status. A valid
request with a mismatching password or file returns `{"valid": false}`.
Requests are limited to 16 MiB. The app does not persist inputs or results.
This is a local learning demo; there are no accounts or login sessions.
