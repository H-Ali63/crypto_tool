"""app/services/key_service.py"""
from app.models.key import KeyModel
from app.services.encryption_service import (
    generate_aes_key, generate_des_key, generate_rsa_keypair,
    wrap_key, unwrap_key,
)


def generate_and_store_key(user_id: int, algorithm: str, key_name: str = None) -> dict:
    """
    Generate a key for the given algorithm, wrap it, and persist to DB.
    Returns a safe dict (no raw key material).
    """
    algo_upper = algorithm.upper()

    if algo_upper in ("AES-128", "AES-192", "AES-256"):
        raw_key = generate_aes_key(algo_upper)
        wrapped = wrap_key(raw_key)
        key_id  = KeyModel.create(
            user_id=user_id,
            key_name=key_name or f"{algo_upper} Key",
            key_value=wrapped,
            key_type="symmetric",
            algorithm=algo_upper,
        )
        return {"key_id": key_id, "algorithm": algo_upper, "key_type": "symmetric",
                "message": "Key generated and stored securely."}

    elif algo_upper == "DES":
        raw_key = generate_des_key()
        wrapped = wrap_key(raw_key)
        key_id  = KeyModel.create(
            user_id=user_id,
            key_name=key_name or "DES Key",
            key_value=wrapped,
            key_type="symmetric",
            algorithm="DES",
        )
        return {"key_id": key_id, "algorithm": "DES", "key_type": "symmetric",
                "message": "Key generated and stored securely."}

    elif algo_upper in ("RSA", "RSA-2048"):
        pair   = generate_rsa_keypair()
        # wrap private key at rest
        wrapped_priv = wrap_key(pair["private_key"])
        key_id = KeyModel.create(
            user_id=user_id,
            key_name=key_name or "RSA-2048 Key Pair",
            key_value=wrapped_priv,
            key_type="asymmetric",
            algorithm="RSA-2048",
            public_key=pair["public_key"],
        )
        return {"key_id": key_id, "algorithm": "RSA-2048", "key_type": "asymmetric",
                "public_key": pair["public_key"],
                "message": "RSA key pair generated. Private key stored securely."}

    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")


def get_unwrapped_key(key_id: int, user_id: int) -> dict:
    """Retrieve and unwrap key material for use in encryption/decryption."""
    row = KeyModel.find_by_id(key_id, user_id)
    if not row:
        raise ValueError("Key not found or access denied.")
    raw = unwrap_key(row["key_value"])
    return {
        "key_id":     row["key_id"],
        "raw_key":    raw,
        "key_type":   row["key_type"],
        "algorithm":  row["algorithm"],
        "public_key": row.get("public_key"),
    }
