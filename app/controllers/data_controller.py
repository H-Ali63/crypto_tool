"""app/controllers/data_controller.py"""
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from app.models.data import DataModel


def list_data():
    user_id = int(get_jwt_identity())
    records = DataModel.find_by_user(user_id)
    return jsonify({"data": records}), 200


def get_data(data_id: int):
    user_id = int(get_jwt_identity())
    record  = DataModel.find_by_id(data_id, user_id)
    if not record:
        return jsonify({"error": "Record not found."}), 404
    # Don't expose raw key_value
    record.pop("key_value", None)
    return jsonify({"record": record}), 200
