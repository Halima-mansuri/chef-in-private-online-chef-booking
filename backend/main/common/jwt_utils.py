import jwt
import datetime
import os
from flask import request, jsonify
from functools import wraps

SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey")

def generate_token(user_id, role, expires_in=3600):
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=expires_in)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def decode_token(token):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").split("Bearer ")[-1]

        if not token:
            return {"code": 401, "message": "Token is missing!", "status": 0}, 401

        data = decode_token(token)
        if not data:
            return {"code": 401, "message": "Token is invalid or expired!", "status": 0}, 401

        return f(*args, **kwargs, user_id=data['user_id'], role=data['role'])

    return decorated
