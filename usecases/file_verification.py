"""Check a file or certificate against a known SHA-256 fingerprint."""

import hashlib
from typing import BinaryIO


def hash_file(file: BinaryIO) -> str:
    # 1. Create a SHA-256 hasher, which tracks the digest as bytes arrive.
    hasher = hashlib.sha256()

    # 2. Read and hash small chunks instead of loading the entire file at once.
    while True:
        chunk = file.read(8192)
        if not chunk:
            break
        hasher.update(chunk)

    # 3. Return the final fingerprint as 64 readable hexadecimal characters.
    return hasher.hexdigest()


def verify_file(file: BinaryIO, expected_hash: str) -> bool:
    # 1. Normalize copied hashes so capitalization and outer spaces don't matter.
    expected_hash = expected_hash.strip().lower()

    # 2. Compute a fresh fingerprint from the uploaded file's actual bytes.
    actual_hash = hash_file(file)

    # 3. A match means the file agrees with the trusted reference fingerprint.
    return actual_hash == expected_hash
