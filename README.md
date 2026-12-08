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

| File | Purpose |
| --- | --- |
| `usecases/password_hashing.py` | Hash and verify passwords using scrypt with a random salt. |
| `usecases/file_verification.py` | Hash a binary stream with SHA-256 and compare it to an expected hash. |
| `api.py` | Validate requests, call the use-case functions, and serve the UI. |
| `index.html` | Two tabs using plain HTML, CSS, and JavaScript. |

Both use-case modules show the application steps explicitly, with numbered
comments. Python's standard library performs the cryptographic algorithms.

## Walkthrough for presenting

### Password hashing

1. Generate a random salt with `secrets.token_hex(16)`. The salt is public and
   makes repeated passwords produce different hashes.
2. Encode the password and salt as UTF-8 bytes.
3. Call [`hashlib.scrypt`](https://docs.python.org/3/library/hashlib.html#hashlib.scrypt)
   with explicit work settings. Scrypt deliberately uses CPU time and memory to
   make password guessing expensive. `maxmem` is the library's memory ceiling.
4. Return `scrypt:32768:8:1$salt$hash`, containing everything needed to verify a
   candidate password. Hexadecimal makes the binary digest easy to store as text.
5. For verification, extract the saved salt, hash the candidate with the same
   settings, and use `secrets.compare_digest` to compare the results while
   reducing timing leaks. There is no decryption or new random salt at this step.

**Show the instructor:** hash the same password twice and point out the different
salts and hashes. Both values still verify with the original password. Change the
password and verification fails. Password verification accepts only the work
settings used by this demo.

### File and certificate verification

1. Create a `hashlib.sha256()` object.
2. Read the file in 8 KiB chunks, feeding each chunk to `hasher.update()`. The
   result is the hash of all file bytes, regardless of the chunk boundaries.
3. Call `hexdigest()` to get the final 64-character fingerprint.
4. Normalize the expected fingerprint and compare it with the computed one.

**Show the instructor:** hash a file, verify it, then change its contents and
verify against the original fingerprint. It fails. Renaming the file without
changing its contents keeps the same hash. Unlike password hashing, file hashing
uses no random salt: identical bytes should produce identical fingerprints.

File verification compares the exact file bytes with a known SHA-256 fingerprint
from a trusted source. It works for certificates, PDFs, images, or any other file.
It does **not** check certificate signatures, issuers, trust chains, or expiry.
Different encodings of the same certificate can have different file hashes.

## API

| POST endpoint | Request | Response |
| --- | --- | --- |
| `/api/password/hash` | JSON: `{"password": "hello"}` | `{"hash": "scrypt:..."}` |
| `/api/password/verify` | JSON: `{"password": "hello", "hash": "scrypt:..."}` | `{"valid": true}` |
| `/api/file/hash` | Multipart form: `file` | `{"hash": "64 hexadecimal characters"}` |
| `/api/file/verify` | Multipart form: `file`, `hash` | `{"valid": true}` |

Invalid requests return a JSON `error` and an appropriate HTTP status. A valid
request with a mismatching password or file returns `{"valid": false}`.
Requests are limited to 16 MiB. The app does not persist inputs or results.
This is a local learning demo; there are no accounts or login sessions.

## Add a use case

1. Add a small Python module in `usecases/` with the hashing functions.
2. Import those functions in `api.py` and add explicit routes.
3. Add a tab button and panel in `index.html`. The tab handler discovers buttons
   automatically. Forms with `data-endpoint` use the existing hash/verify handler;
   add a separate handler if the new example needs different inputs or actions.

Keep hashing logic in the use-case modules and HTTP handling in `api.py`.
