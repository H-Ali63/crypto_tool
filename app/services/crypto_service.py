"""
app/services/crypto_service.py
Orchestrates encrypt/decrypt for text and files, then persists to DB.
"""
import base64
from app.models.data import DataModel
from app.services.key_service import get_unwrapped_key, generate_and_store_key
from app.services import encryption_service as es


def _algo_id(algorithm: str) -> int:
    aid = DataModel.get_algorithm_id(algorithm.upper())
    if not aid:
        raise ValueError(f"Algorithm '{algorithm}' not found in database.")
    return aid


# ─── TEXT ENCRYPTION ──────────────────────────────────────────────────────────

def encrypt_text(user_id: int, plaintext: str, algorithm: str,
                 key_id: int = None, label: str = None,
                 store_plaintext: bool = False) -> dict:
    algo = algorithm.upper()

    # Auto-generate key if not supplied
    if key_id is None:
        kinfo = generate_and_store_key(user_id, algo)
        key_id = kinfo["key_id"]

    kdata = get_unwrapped_key(key_id, user_id)
    iv    = None

    if algo in ("AES-128", "AES-192", "AES-256"):
        result     = es.aes_encrypt(plaintext, kdata["raw_key"])
        ciphertext = result["ciphertext"]
        iv         = result["iv"]

    elif algo == "DES":
        result     = es.des_encrypt(plaintext, kdata["raw_key"])
        ciphertext = result["ciphertext"]
        iv         = result["iv"]

    elif algo in ("RSA", "RSA-2048"):
        pub_key    = kdata["public_key"]
        if not pub_key:
            raise ValueError("RSA public key not found.")
        ciphertext = es.rsa_encrypt(plaintext, pub_key)

    elif algo == "SHA-256":
        ciphertext = es.sha256_hash(plaintext)

    else:
        raise ValueError(f"Unsupported algorithm: {algo}")

    data_id = DataModel.create(
        user_id=user_id,
        key_id=key_id,
        algorithm_id=_algo_id(algo),
        label=label or "Encrypted Text",
        plaintext=plaintext if store_plaintext else None,
        ciphertext=ciphertext,
        iv=iv,
        data_type="text",
    )

    return {
        "data_id":    data_id,
        "key_id":     key_id,
        "algorithm":  algo,
        "ciphertext": ciphertext,
        "iv":         iv,
    }


# ─── TEXT DECRYPTION ──────────────────────────────────────────────────────────

def decrypt_text(user_id: int, data_id: int) -> dict:
    record = DataModel.find_by_id(data_id, user_id)
    if not record:
        raise ValueError("Data record not found or access denied.")

    algo = (record.get("algorithm_name") or "").upper()
    if algo == "SHA-256":
        raise ValueError("SHA-256 is a one-way hash and cannot be reversed.")

    if record["key_id"] is None:
        raise ValueError("No key associated with this record.")

    kdata = get_unwrapped_key(record["key_id"], user_id)

    if algo in ("AES-128", "AES-192", "AES-256"):
        plaintext = es.aes_decrypt(record["ciphertext"], record["iv"], kdata["raw_key"])

    elif algo == "DES":
        plaintext = es.des_decrypt(record["ciphertext"], record["iv"], kdata["raw_key"])

    elif algo in ("RSA", "RSA-2048"):
        plaintext = es.rsa_decrypt(record["ciphertext"], kdata["raw_key"])

    else:
        raise ValueError(f"Cannot decrypt algorithm: {algo}")

    return {"data_id": data_id, "algorithm": algo, "plaintext": plaintext}


# ─── FILE ENCRYPTION ──────────────────────────────────────────────────────────

def encrypt_file(user_id: int, file_bytes: bytes, filename: str,
                 algorithm: str, key_id: int = None, label: str = None) -> dict:
    algo = algorithm.upper()

    if key_id is None:
        target_algo = "AES-256" if algo in ("RSA", "RSA-2048") else algo
        kinfo  = generate_and_store_key(user_id, target_algo)
        key_id = kinfo["key_id"]

    kdata = get_unwrapped_key(key_id, user_id)
    iv    = None

    # Files always encrypted with AES; RSA-2048 wraps a one-time AES key (hybrid)
    if algo in ("AES-128", "AES-192", "AES-256"):
        result     = es.aes_encrypt_bytes(file_bytes, kdata["raw_key"])
        ciphertext = result["ciphertext"]
        iv         = result["iv"]

    elif algo in ("RSA", "RSA-2048"):
        # Hybrid: generate ephemeral AES-256 key, encrypt data, then RSA-encrypt the AES key
        import os
        ephemeral_key = base64.b64encode(es.get_random_bytes(32)).decode() \
            if False else _gen_ephemeral()
        aes_result = es.aes_encrypt_bytes(file_bytes, ephemeral_key)
        # encrypt ephemeral AES key with RSA public key
        encrypted_aes_key = es.rsa_encrypt(ephemeral_key, kdata["public_key"])
        # store as JSON bundle
        import json
        ciphertext = json.dumps({
            "encrypted_aes_key": encrypted_aes_key,
            "ciphertext":        aes_result["ciphertext"],
            "iv":                aes_result["iv"],
        })

    elif algo == "DES":
        result     = es.aes_encrypt_bytes(file_bytes, kdata["raw_key"])  # fallback AES
        ciphertext = result["ciphertext"]
        iv         = result["iv"]

    else:
        raise ValueError(f"Unsupported file algorithm: {algo}")

    data_id = DataModel.create(
        user_id=user_id,
        key_id=key_id,
        algorithm_id=_algo_id(algo if algo not in ("RSA","RSA-2048") else "RSA-2048"),
        label=label or f"File: {filename}",
        plaintext=None,
        ciphertext=ciphertext,
        iv=iv,
        data_type="file",
        file_name=filename,
    )

    return {
        "data_id":    data_id,
        "key_id":     key_id,
        "algorithm":  algo,
        "file_name":  filename,
        "ciphertext": ciphertext,
        "iv":         iv,
    }

def _gen_ephemeral() -> str:
    import os
    return base64.b64encode(os.urandom(32)).decode()


# ─── FILE DECRYPTION ──────────────────────────────────────────────────────────

def decrypt_file(user_id: int, data_id: int) -> dict:
    record = DataModel.find_by_id(data_id, user_id)
    if not record:
        raise ValueError("Data record not found or access denied.")
    if record["data_type"] != "file":
        raise ValueError("Record is not a file.")

    algo  = (record.get("algorithm_name") or "").upper()
    kdata = get_unwrapped_key(record["key_id"], user_id)

    if algo in ("AES-128", "AES-192", "AES-256"):
        file_bytes = es.aes_decrypt_bytes(record["ciphertext"], record["iv"], kdata["raw_key"])

    elif algo in ("RSA", "RSA-2048"):
        import json
        bundle            = json.loads(record["ciphertext"])
        ephemeral_key     = es.rsa_decrypt(bundle["encrypted_aes_key"], kdata["raw_key"])
        file_bytes        = es.aes_decrypt_bytes(bundle["ciphertext"], bundle["iv"], ephemeral_key)

    else:
        file_bytes = es.aes_decrypt_bytes(record["ciphertext"], record["iv"], kdata["raw_key"])

    return {
        "data_id":    data_id,
        "file_name":  record.get("file_name", "decrypted_file"),
        "file_bytes": file_bytes,
    }
