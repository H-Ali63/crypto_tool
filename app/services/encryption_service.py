"""
app/services/encryption_service.py
Handles AES (128/192/256), DES, RSA, SHA-256
"""
import os
import base64
import hashlib

from Cryptodome.Cipher import AES, DES, PKCS1_OAEP
from Cryptodome.Util.Padding import pad, unpad
from Cryptodome.PublicKey import RSA
from Cryptodome.Random import get_random_bytes


# ── Helpers ────────────────────────────────────────────────────────────────

def _b64e(data: bytes) -> str:
    return base64.b64encode(data).decode()

def _b64d(s: str) -> bytes:
    return base64.b64decode(s)


# ── AES ────────────────────────────────────────────────────────────────────

AES_KEY_SIZES = {
    "AES-128": 16,
    "AES-192": 24,
    "AES-256": 32,
}

def generate_aes_key(algorithm: str = "AES-256") -> str:
    """Return base64-encoded AES key."""
    size = AES_KEY_SIZES.get(algorithm, 32)
    return _b64e(get_random_bytes(size))

def aes_encrypt(plaintext: str, key_b64: str) -> dict:
    """
    Encrypt plaintext with AES-CBC.
    Returns {'ciphertext': str, 'iv': str}  (both base64)
    """
    key = _b64d(key_b64)
    iv  = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ct = cipher.encrypt(pad(plaintext.encode(), AES.block_size))
    return {"ciphertext": _b64e(ct), "iv": _b64e(iv)}

def aes_decrypt(ciphertext_b64: str, iv_b64: str, key_b64: str) -> str:
    """Decrypt AES-CBC ciphertext; returns plaintext string."""
    key    = _b64d(key_b64)
    iv     = _b64d(iv_b64)
    ct     = _b64d(ciphertext_b64)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ct), AES.block_size).decode()

def aes_encrypt_bytes(data: bytes, key_b64: str) -> dict:
    key = _b64d(key_b64)
    iv  = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ct = cipher.encrypt(pad(data, AES.block_size))
    return {"ciphertext": _b64e(ct), "iv": _b64e(iv)}

def aes_decrypt_bytes(ciphertext_b64: str, iv_b64: str, key_b64: str) -> bytes:
    key    = _b64d(key_b64)
    iv     = _b64d(iv_b64)
    ct     = _b64d(ciphertext_b64)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ct), AES.block_size)


# ── DES ────────────────────────────────────────────────────────────────────

def generate_des_key() -> str:
    """8-byte DES key, base64-encoded."""
    return _b64e(get_random_bytes(8))

def des_encrypt(plaintext: str, key_b64: str) -> dict:
    key    = _b64d(key_b64)
    iv     = get_random_bytes(8)
    cipher = DES.new(key, DES.MODE_CBC, iv)
    ct     = cipher.encrypt(pad(plaintext.encode(), DES.block_size))
    return {"ciphertext": _b64e(ct), "iv": _b64e(iv)}

def des_decrypt(ciphertext_b64: str, iv_b64: str, key_b64: str) -> str:
    key    = _b64d(key_b64)
    iv     = _b64d(iv_b64)
    ct     = _b64d(ciphertext_b64)
    cipher = DES.new(key, DES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ct), DES.block_size).decode()


# ── RSA ────────────────────────────────────────────────────────────────────

def generate_rsa_keypair() -> dict:
    """
    Returns {'private_key': str (PEM), 'public_key': str (PEM)}
    """
    key = RSA.generate(2048)
    return {
        "private_key": key.export_key().decode(),
        "public_key":  key.publickey().export_key().decode(),
    }

def rsa_encrypt(plaintext: str, public_key_pem: str) -> str:
    """Encrypt with RSA public key; returns base64 ciphertext."""
    pub = RSA.import_key(public_key_pem)
    cipher = PKCS1_OAEP.new(pub)
    ct = cipher.encrypt(plaintext.encode())
    return _b64e(ct)

def rsa_decrypt(ciphertext_b64: str, private_key_pem: str) -> str:
    """Decrypt with RSA private key."""
    priv   = RSA.import_key(private_key_pem)
    cipher = PKCS1_OAEP.new(priv)
    return cipher.decrypt(_b64d(ciphertext_b64)).decode()


# ── SHA-256 ────────────────────────────────────────────────────────────────

def sha256_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


# ── Key wrapping (protect stored AES keys at rest) ─────────────────────────

import os as _os

_WRAP_SECRET = _os.getenv("KEY_WRAP_SECRET", "default_wrap_secret_change_me!!")

def _derive_wrap_key(secret: str = _WRAP_SECRET) -> bytes:
    return hashlib.sha256(secret.encode()).digest()   # 32-byte AES-256 key

def wrap_key(raw_key_b64: str) -> str:
    """Encrypt the raw key with the server-side wrap secret. Returns base64 bundle."""
    wrap_key_bytes = _derive_wrap_key()
    iv = get_random_bytes(16)
    cipher = AES.new(wrap_key_bytes, AES.MODE_CBC, iv)
    padded = pad(raw_key_b64.encode(), AES.block_size)
    return _b64e(iv + cipher.encrypt(padded))

def unwrap_key(bundle_b64: str) -> str:
    """Decrypt wrapped key; returns original base64 key string."""
    wrap_key_bytes = _derive_wrap_key()
    bundle = _b64d(bundle_b64)
    iv, ct = bundle[:16], bundle[16:]
    cipher = AES.new(wrap_key_bytes, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ct), AES.block_size).decode()
