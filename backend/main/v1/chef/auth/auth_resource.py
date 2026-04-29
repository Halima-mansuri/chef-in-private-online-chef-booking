import os 
import stripe
from flask import request, current_app
from flask_restful import Resource
from werkzeug.utils import secure_filename
from main.database.models import Chef, db, RoleEnum
from main.extension import bcrypt
from main.common.jwt_utils import generate_token, token_required
from dotenv import load_dotenv
load_dotenv()

# Stripe API key
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

def save_profile_pic(profile_pic, user_id, user_type):
    if profile_pic:
        folder_path = os.path.join(current_app.root_path, 'static/profile_pics')
        os.makedirs(folder_path, exist_ok=True)  
        
        filename = secure_filename(f"{user_type}_{user_id}_{profile_pic.filename}")
        profile_pic_path = os.path.join(folder_path, filename)
        profile_pic.save(profile_pic_path)
        return f"profile_pics/{filename}"
    return None  

class ChefRegistrationResource(Resource):
    def post(self):
        if request.content_type.startswith('multipart/form-data'):
            data = request.form
            profile_pic = request.files.get('profile_pic')
        else:
            data = request.get_json() or {}
            profile_pic = None

        required_fields = ["email", "password", "full_name", "phone", "experience_years", "cuisine_specialty"]
        if not all(data.get(field) for field in required_fields):
            return {"code": 400, "message": "Missing required fields", "status": 0}, 400

        if Chef.query.filter_by(email=data["email"]).first():
            return {"code": 400, "message": "Email already registered", "status": 0}, 400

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

        if profile_pic:
            new_chef.profile_picture = save_profile_pic(profile_pic, new_chef.id, "chef")
            db.session.commit()

        stripe_url = None
        try:
            account = stripe.Account.create(
                type="express",
                country="US",
                email=new_chef.email,
                capabilities={
                    "card_payments": {"requested": True},
                    "transfers": {"requested": True},
                },
            )
            new_chef.stripe_account_id = account.id
            db.session.commit()

            account_link = stripe.AccountLink.create(
                account=new_chef.stripe_account_id,
                refresh_url="https://example.com/stripe/refresh",  # TODO: Replace with real frontend URL
                return_url="https://example.com/stripe/success",
                type="account_onboarding",
            )
            stripe_url = account_link.url
        except Exception as e:
            # Optional: log this error
            stripe_url = None

        access_token = generate_token(new_chef.id, RoleEnum.CHEF.value, expires_in=3600)

        return {
            "code": 201,
            "data": {
                "id": new_chef.id,
                "email": new_chef.email,
                "full_name": new_chef.full_name,
                "phone": new_chef.phone,
                "experience_years": new_chef.experience_years,
                "cuisine_specialty": new_chef.cuisine_specialty,
                "profile_pic": new_chef.profile_picture,
                "user_type": "3",
                "account_status": "2",
                "stripe_onboarding_url": stripe_url
            },
            "message": "Chef registered successfully",
            "status": 1,
            "token": access_token
        }, 201

class ChefLoginResource(Resource):
    def post(self):
        if request.content_type.startswith('multipart/form-data'):
            data = request.form
        else:
            data = request.get_json() or {}

        if not data.get("email") or not data.get("password"):
            return {"code": 400, "message": "Email and password are required", "status": 0}, 400

        chef = Chef.query.filter_by(email=data.get("email")).first()

        if not chef or not chef.check_password(data.get("password")):
            return {"code": 401, "message": "Invalid credentials", "status": 0}, 401

        access_token = generate_token(chef.id, RoleEnum.CHEF.value, expires_in=3600)

        return {
            "code": 200,
            "data": {
                "id": chef.id,
                "email": chef.email,
                "full_name": chef.full_name,
                "phone": chef.phone,
                "experience_years": chef.experience_years,
                "cuisine_specialty": chef.cuisine_specialty,
                "profile_pic": chef.profile_picture,
                "user_type": "3",
                "account_status": "2"
            },
            "message": "Login successful",
            "status": 1,
            "token": access_token
        }, 200

class ChefProfileResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        chef = Chef.query.get(user_id)
        if not chef:
            return {"code": 404, "message": "Chef not found", "status": 0}, 404

        return {
            "code": 200,
            "data": {
                "id": chef.id,
                "email": chef.email,
                "full_name": chef.full_name,
                "phone": chef.phone,
                "experience_years": chef.experience_years,
                "cuisine_specialty": chef.cuisine_specialty,
                "profile_pic": chef.profile_picture,
                "user_type": "3",
                "account_status": "2"
            },
            "status": 1
        }, 200

    @token_required
    def put(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        chef = Chef.query.get(user_id)
        if not chef:
            return {"code": 404, "message": "Chef not found", "status": 0}, 404

        if request.content_type.startswith('multipart/form-data'):
            data = request.form
            profile_pic = request.files.get('profile_pic')
        else:
            data = request.get_json() or {}
            profile_pic = None

        chef.full_name = data.get("full_name", chef.full_name)
        chef.email = data.get("email", chef.email)
        chef.phone = data.get("phone", chef.phone)
        chef.experience_years = int(data.get("experience_years", chef.experience_years))
        chef.cuisine_specialty = data.get("cuisine_specialty", chef.cuisine_specialty)

        if profile_pic:
            chef.profile_picture = save_profile_pic(profile_pic, chef.id, "chef")

        db.session.commit()

        return {
            "code": 200,
            "data": {
                "id": chef.id,
                "email": chef.email,
                "full_name": chef.full_name,
                "phone": chef.phone,
                "experience_years": chef.experience_years,
                "cuisine_specialty": chef.cuisine_specialty,
                "profile_pic": chef.profile_picture,
                "user_type": "3",
                "account_status": "2"
            },
            "message": "Profile updated successfully",
            "status": 1
        }, 200

class ChefLogoutResource(Resource):
    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        return {
            "code": 200,
            "message": "Logged out successfully",
            "status": 1
        }, 200
