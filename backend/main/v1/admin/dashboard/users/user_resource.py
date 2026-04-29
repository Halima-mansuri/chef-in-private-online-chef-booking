import os
from flask import request, current_app
from flask_restful import Resource
from werkzeug.utils import secure_filename
from main.database.models import User, db, RoleEnum
from main.common.jwt_utils import token_required

def save_profile_pic(profile_pic, user_id, user_type):
    if profile_pic:
        folder_path = os.path.join(current_app.root_path, 'static/profile_pics')
        os.makedirs(folder_path, exist_ok=True)

        filename = secure_filename(f"{user_type}_{user_id}_{profile_pic.filename}")
        profile_pic_path = os.path.join(folder_path, filename)
        profile_pic.save(profile_pic_path)
        return f"profile_pics/{filename}"
    return None

def parse_request_data():
    if request.content_type.startswith('multipart/form-data'):
        data = request.form
    else:
        data = request.get_json() or {}
    return data

class AdminUserListResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        users = User.query.all()
        user_list = [
            {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "phone": user.phone,
                "profile_pic": user.profile_picture,
                "created_at": user.created_at.isoformat()
            }
            for user in users
        ]

        return {
            "code": 200,
            "data": user_list,
            "status": 1
        }, 200

class AdminUserResource(Resource):
    @token_required
    def get(self, user_id, role, target_user_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        user = User.query.get(target_user_id)
        if not user:
            return {"code": 404, "message": "User not found", "status": 0}, 404

        return {
            "code": 200,
            "data": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "phone": user.phone,
                "profile_pic": user.profile_picture,
                "created_at": user.created_at.isoformat()
            },
            "status": 1
        }, 200

    @token_required
    def put(self, user_id, role, target_user_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        user = User.query.get(target_user_id)
        if not user:
            return {"code": 404, "message": "User not found", "status": 0}, 404

        data = parse_request_data()
        profile_pic = request.files.get("profile_pic")

        user.full_name = data.get("full_name", user.full_name)
        user.email = data.get("email", user.email)
        user.phone = data.get("phone", user.phone)

        if profile_pic:
            user.profile_picture = save_profile_pic(profile_pic, user.id, "user")

        try:
            db.session.commit()

            return {
                "code": 200,
                "data": {
                    "id": user.id,
                    "full_name": user.full_name,
                    "email": user.email,
                    "phone": user.phone,
                    "profile_pic": user.profile_picture,
                    "created_at": user.created_at.isoformat()
                },
                "message": "User updated successfully",
                "status": 1
            }, 200

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to update user: {str(e)}", "status": 0}, 500

    @token_required
    def delete(self, user_id, role, target_user_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        user = User.query.get(target_user_id)
        if not user:
            return {"code": 404, "message": "User not found", "status": 0}, 404

        try:
            db.session.delete(user)
            db.session.commit()

            return {
                "code": 200,
                "message": "User deleted successfully",
                "status": 1
            }, 200

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to delete user: {str(e)}", "status": 0}, 500
