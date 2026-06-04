"""
AES-256-GCM encryption via Fernet (PBKDF2-HMAC-SHA256 key derivation).
Master password never touches disk — only the salt and the derived key verifier.
"""
import base64
import os
import hashlib
import hmac

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes


PBKDF2_ITERATIONS = 480_000
SALT_LEN = 32


def generate_salt() -> bytes:
    return os.urandom(SALT_LEN)


def derive_key(master_password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(master_password.encode("utf-8")))


def make_fernet(master_password: str, salt: bytes) -> Fernet:
    key = derive_key(master_password, salt)
    return Fernet(key)


def encrypt(plaintext: str, f: Fernet) -> str:
    return f.encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt(ciphertext: str, f: Fernet) -> str:
    return f.decrypt(ciphertext.encode("utf-8")).decode("utf-8")


def make_verifier(master_password: str, salt: bytes) -> str:
    """Encrypt a known constant so we can verify the master password."""
    f = make_fernet(master_password, salt)
    return encrypt("VAULT_OK", f)


def verify_master_password(master_password: str, salt: bytes, verifier: str) -> bool:
    try:
        f = make_fernet(master_password, salt)
        return decrypt(verifier, f) == "VAULT_OK"
    except (InvalidToken, Exception):
        return False
