import os
from flask import request, jsonify, current_app
from flask_restful import Resource
from werkzeug.utils import secure_filename
from main.database.models import Chef, db, RoleEnum
from main.common.jwt_utils import token_required
from datetime import datetime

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

class AdminChefResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        chefs = Chef.query.all()
        data = [
            {
                "id": chef.id,
                "full_name": chef.full_name,
                "email": chef.email,
                "phone": chef.phone,
                "experience_years": chef.experience_years,
                "cuisine_specialty": chef.cuisine_specialty,
                "rating": chef.rating,
                "profile_picture": chef.profile_picture,
                "created_at": chef.created_at.isoformat()
            }
            for chef in chefs
        ]

        return {"code": 200, "data": data, "status": 1}, 200

    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        data = parse_request_data()

        required_fields = ["full_name", "email", "phone", "experience_years", "cuisine_specialty", "password"]
        for field in required_fields:
            if not data.get(field):
                return {"code": 400, "message": f"{field} is required", "status": 0}, 400

        if Chef.query.filter_by(email=data["email"]).first():
            return {"code": 400, "message": "Email already registered", "status": 0}, 400

        try:
            new_chef = Chef(
                full_name=data["full_name"],
                email=data["email"],
                phone=data["phone"],
                experience_years=int(data["experience_years"]),
                cuisine_specialty=data["cuisine_specialty"],
                profile_picture=None
            )
            new_chef.set_password(data["password"])

            db.session.add(new_chef)
            db.session.commit()

            profile_picture = request.files.get("profile_picture")
            if profile_picture:
                new_chef.profile_picture = save_profile_pic(profile_picture, new_chef.id, "chef")
                db.session.commit()

            return {
                "code": 201,
                "message": "Chef added successfully",
                "status": 1,
                "data": {
                    "id": new_chef.id,
                    "full_name": new_chef.full_name,
                    "email": new_chef.email,
                    "phone": new_chef.phone,
                    "experience_years": new_chef.experience_years,
                    "cuisine_specialty": new_chef.cuisine_specialty,
                    "rating": new_chef.rating,
                    "profile_picture": new_chef.profile_picture,
                    "created_at": new_chef.created_at.isoformat()
                }
            }, 201

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to add chef: {str(e)}", "status": 0}, 500

class AdminChefDetailResource(Resource):
    @token_required
    def get(self, user_id, role, chef_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        chef = Chef.query.get(chef_id)
        if not chef:
            return {"code": 404, "message": "Chef not found", "status": 0}, 404

        data = {
            "id": chef.id,
            "full_name": chef.full_name,
            "email": chef.email,
            "phone": chef.phone,
            "experience_years": chef.experience_years,
            "cuisine_specialty": chef.cuisine_specialty,
            "rating": chef.rating,
            "profile_picture": chef.profile_picture,
            "created_at": chef.created_at.isoformat()
        }
        return {"code": 200, "data": data, "status": 1}, 200

    @token_required
    def put(self, user_id, role, chef_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        chef = Chef.query.get(chef_id)
        if not chef:
            return {"code": 404, "message": "Chef not found", "status": 0}, 404

        data = parse_request_data()

        chef.full_name = data.get("full_name", chef.full_name)
        chef.email = data.get("email", chef.email)
        chef.phone = data.get("phone", chef.phone)
        chef.experience_years = int(data.get("experience_years", chef.experience_years))
        chef.cuisine_specialty = data.get("cuisine_specialty", chef.cuisine_specialty)

        profile_picture = request.files.get("profile_picture")
        if profile_picture:
            chef.profile_picture = save_profile_pic(profile_picture, chef.id, "chef")

        try:
            db.session.commit()

            return {
                "code": 200,
                "message": "Chef updated successfully",
                "status": 1,
                "data": {
                    "id": chef.id,
                    "full_name": chef.full_name,
                    "email": chef.email,
                    "phone": chef.phone,
                    "experience_years": chef.experience_years,
                    "cuisine_specialty": chef.cuisine_specialty,
                    "rating": chef.rating,
                    "profile_picture": chef.profile_picture,
                    "created_at": chef.created_at.isoformat()
                }
            }, 200

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to update chef: {str(e)}", "status": 0}, 500

    @token_required
    def delete(self, user_id, role, chef_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        chef = Chef.query.get(chef_id)
        if not chef:
            return {"code": 404, "message": "Chef not found", "status": 0}, 404

        if chef.proposals:  # Assuming a relationship is defined
            return {
                "code": 400,
                "message": "Cannot delete chef: active proposals exist",
                "status": 0
            }, 400

        try:
            db.session.delete(chef)
            db.session.commit()
            return {"code": 200, "message": "Chef deleted successfully", "status": 1}, 200

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to delete chef: {str(e)}", "status": 0}, 500

