import os
import datetime
from flask import request, current_app
from flask_restful import Resource
from werkzeug.utils import secure_filename
from main.database.models import Admin, db, RoleEnum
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

class AdminRegistrationResource(Resource):
    def post(self):
        if request.content_type.startswith('multipart/form-data'):
            data = request.form
            profile_pic = request.files.get('profile_pic')
        else:
            data = request.get_json() or {}
            profile_pic = None

        required_fields = ["email", "password", "full_name"]
        if not all(data.get(field) for field in required_fields):
            return {"code": 400, "message": "Missing required fields", "status": 0}, 400

        if Admin.query.filter_by(email=data["email"]).first():
            return {"code": 400, "message": "Email already registered", "status": 0}, 400

        try:
            new_admin = Admin(
                full_name=data["full_name"],
                email=data["email"],
                profile_picture=None  
            )
            new_admin.set_password(data["password"])

            db.session.add(new_admin)
            db.session.commit()

            if profile_pic:
                new_admin.profile_picture = save_profile_pic(profile_pic, new_admin.id, "admin")
                db.session.commit()

            access_token = generate_token(new_admin.id, RoleEnum.ADMIN.value, expires_in=3600)

            return {
                "code": 201,
                "data": {
                    "id": new_admin.id,
                    "email": new_admin.email,
                    "full_name": new_admin.full_name,
                    "profile_pic": new_admin.profile_picture,
                    "user_type": RoleEnum.ADMIN.value,
                    "account_status": "2"
                },
                "message": "Admin registered successfully",
                "status": 1,
                "token": access_token
            }, 201

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to register admin: {str(e)}", "status": 0}, 500

class AdminLoginResource(Resource):
    def post(self):
        if request.content_type.startswith('multipart/form-data'):
            data = request.form
        else:
            data = request.get_json() or {}

        if not data.get("email") or not data.get("password"):
            return {"code": 400, "message": "Email and password are required", "status": 0}, 400

        admin = Admin.query.filter_by(email=data.get("email")).first()

        if not admin or not admin.check_password(data.get("password")):
            return {"code": 401, "message": "Invalid credentials", "status": 0}, 401

        access_token = generate_token(admin.id, RoleEnum.ADMIN.value, expires_in=3600)

        return {
            "code": 200,
            "data": {
                "id": admin.id,
                "email": admin.email,
                "full_name": admin.full_name,
                "profile_pic": admin.profile_picture,
                "user_type": RoleEnum.ADMIN.value,
                "account_status": "2"
            },
            "message": "Login successful",
            "status": 1,
            "token": access_token
        }, 200

class AdminProfileResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        admin = Admin.query.get(user_id)
        if not admin:
            return {"code": 404, "message": "Admin not found", "status": 0}, 404

        return {
            "code": 200,
            "data": {
                "id": admin.id,
                "email": admin.email,
                "full_name": admin.full_name,
                "profile_pic": admin.profile_picture,
                "user_type": RoleEnum.ADMIN.value,
                "account_status": "2"
            },
            "status": 1
        }, 200

    @token_required
    def put(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        admin = Admin.query.get(user_id)
        if not admin:
            return {"code": 404, "message": "Admin not found", "status": 0}, 404

        if request.content_type.startswith('multipart/form-data'):
            data = request.form
            profile_pic = request.files.get('profile_pic')
        else:
            data = request.get_json() or {}
            profile_pic = None

        admin.full_name = data.get("full_name", admin.full_name)
        admin.email = data.get("email", admin.email)

        if profile_pic:
            admin.profile_picture = save_profile_pic(profile_pic, admin.id, "admin")

        try:
            db.session.commit()

            return {
                "code": 200,
                "data": {
                    "id": admin.id,
                    "email": admin.email,
                    "full_name": admin.full_name,
                    "profile_pic": admin.profile_picture,
                    "user_type": RoleEnum.ADMIN.value,
                    "account_status": "2"
                },
                "message": "Profile updated successfully",
                "status": 1
            }, 200

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to update profile: {str(e)}", "status": 0}, 500

class AdminLogoutResource(Resource):
    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        return {
            "code": 200,
            "message": "Logged out successfully",
            "status": 1
        }, 200
