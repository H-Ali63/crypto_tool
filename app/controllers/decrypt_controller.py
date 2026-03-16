"""app/controllers/decrypt_controller.py"""
from flask import request, jsonify, send_file
from flask_jwt_extended import get_jwt_identity
from app.services.crypto_service import decrypt_text, decrypt_file
import io


def decrypt_text_handler():
    user_id = int(get_jwt_identity())
    data    = request.get_json() or {}
    try:
        result = decrypt_text(user_id=user_id, data_id=int(data["data_id"]))
        return jsonify({"message": "Decrypted successfully.", "result": result}), 200
    except KeyError:
        return jsonify({"error": "Missing 'data_id' field."}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


def decrypt_file_handler():
    user_id = int(get_jwt_identity())
    data    = request.get_json() or {}
    try:
        result     = decrypt_file(user_id=user_id, data_id=int(data["data_id"]))
        file_bytes = result["file_bytes"]
        file_name  = result["file_name"]
        return send_file(
            io.BytesIO(file_bytes),
            download_name=f"decrypted_{file_name}",
            as_attachment=True,
        )
    except KeyError:
        return jsonify({"error": "Missing 'data_id' field."}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
