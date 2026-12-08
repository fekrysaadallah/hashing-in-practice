"""Hash passwords with scrypt and a random salt, then verify them."""

import hashlib
import secrets

# Scrypt's work settings: CPU/memory cost, block size, and parallelism.
N, R, P = 32768, 8, 1
METHOD = f"scrypt:{N}:{R}:{P}"


def hash_password(password: str) -> str:
    # 1. Generate a fresh random salt so identical passwords hash differently.
    salt = secrets.token_hex(16)

    # 2. Convert text to bytes; cryptographic functions operate on bytes.
    password_bytes = password.encode("utf-8")
    salt_bytes = salt.encode("utf-8")

    # 3. Let Python's library perform scrypt; do not implement it ourselves.
    digest = hashlib.scrypt(
        password_bytes, salt=salt_bytes, n=N, r=R, p=P,
        maxmem=64 * 1024 * 1024, dklen=64,
    )

    # 4. Save the settings, salt, and hexadecimal hash together, not the password.
    return f"{METHOD}${salt}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    # 1. Extract the saved settings, salt, and hash. Reject malformed values.
    try:
        method, salt, expected_hex = stored_hash.split("$")
        expected_digest = bytes.fromhex(expected_hex)
    except ValueError:
        return False

    # This demo accepts only its fixed settings, not arbitrary work costs.
    if method != METHOD or not salt or len(expected_digest) != 64:
        return False

    # 2. Hash the candidate password with the SAME salt and settings.
    actual_digest = hashlib.scrypt(
        password.encode("utf-8"), salt=salt.encode("utf-8"), n=N, r=R, p=P,
        maxmem=64 * 1024 * 1024, dklen=64,
    )

    # 3. Compare in constant time to reduce timing leaks. No decryption happens.
    return secrets.compare_digest(actual_digest, expected_digest)
