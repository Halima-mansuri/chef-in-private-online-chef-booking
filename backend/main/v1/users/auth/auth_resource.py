import os 
from flask import request, current_app
from flask_restful import Resource
from werkzeug.utils import secure_filename
from main.database.models import User, db, RoleEnum
from main.extension import bcrypt
from main.common.jwt_utils import generate_token, token_required

def save_profile_pic(profile_pic, user_id, user_type):
    if profile_pic:
        folder_path = os.path.join(current_app.root_path, 'static/profile_pics')
        os.makedirs(folder_path, exist_ok=True)  
        
        filename = secure_filename(f"{user_type}_{user_id}_{profile_pic.filename}")
        profile_pic_path = os.path.join(folder_path, filename)
        profile_pic.save(profile_pic_path)
        return f"profile_pics/{filename}"
    return None  

class UserRegistrationResource(Resource):
    def post(self):
        if request.content_type.startswith('multipart/form-data'):
            data = request.form
            profile_pic = request.files.get('profile_pic')
        else:
            data = request.get_json() or {}
            profile_pic = None

        required_fields = ["email", "password", "full_name", "phone"]
        if not all(data.get(field) for field in required_fields):
            return {"code": 400, "message": "Missing required fields", "status": 0}, 400

        if User.query.filter_by(email=data["email"]).first():
            return {"code": 400, "message": "Email already registered", "status": 0}, 400

        new_user = User(
            full_name=data["full_name"],
            email=data["email"],
            phone=data["phone"],
            profile_picture=None
        )
        new_user.set_password(data["password"])

        db.session.add(new_user)
        db.session.commit()

        if profile_pic:
            new_user.profile_picture = save_profile_pic(profile_pic, new_user.id, "user")
            db.session.commit()

        access_token = generate_token(new_user.id, RoleEnum.USER.value, expires_in=3600)

        return {
            "code": 201,
            "data": {
                "id": new_user.id,
                "email": new_user.email,
                "full_name": new_user.full_name,
                "phone": new_user.phone,
                "profile_pic": new_user.profile_picture,
                "user_type": "1",  
                "account_status": "2"
            },
            "message": "User registered successfully",
            "status": 1,
            "token": access_token 
        }, 201

class UserLoginResource(Resource):
    def post(self):
        if request.content_type.startswith('multipart/form-data'):
            data = request.form
        else:
            data = request.get_json() or {}

        if not data.get("email") or not data.get("password"):
            return {"code": 400, "message": "Email and password are required", "status": 0}, 400

        user = User.query.filter_by(email=data.get("email")).first()

        if not user or not user.check_password(data.get("password")):
            return {"code": 401, "message": "Invalid credentials", "status": 0}, 401

        access_token = generate_token(user.id, RoleEnum.USER.value, expires_in=3600)

        return {
            "code": 200,
            "data": {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "phone": user.phone,
                "profile_pic": user.profile_picture,
                "user_type": "1",
                "account_status": "2"
            },
            "message": "Login successful",
            "status": 1,
            "token": access_token
        }, 200

class UserProfileResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        user = User.query.get(user_id)
        if not user:
            return {"code": 404, "message": "User not found", "status": 0}, 404

        return {
            "code": 200,
            "data": {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "phone": user.phone,
                "profile_pic": user.profile_picture,
                "user_type": "1",
                "account_status": "2"
            },
            "status": 1
        }, 200

    @token_required
    def put(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        user = User.query.get(user_id)
        if not user:
            return {"code": 404, "message": "User not found", "status": 0}, 404

        if request.content_type.startswith('multipart/form-data'):
            data = request.form
            profile_pic = request.files.get('profile_pic')
        else:
            data = request.get_json() or {}
            profile_pic = None

        user.full_name = data.get("full_name", user.full_name)
        user.email = data.get("email", user.email)
        user.phone = data.get("phone", user.phone)

        if profile_pic:
            user.profile_picture = save_profile_pic(profile_pic, user.id, "user")

        db.session.commit()

        return {
            "code": 200,
            "data": {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "phone": user.phone,
                "profile_pic": user.profile_picture,
                "user_type": "1",
                "account_status": "2"
            },
            "message": "Profile updated successfully",
            "status": 1
        }, 200

class UserLogoutResource(Resource):
    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        return {
            "code": 200,
            "message": "Logged out successfully",
            "status": 1
        }, 200
