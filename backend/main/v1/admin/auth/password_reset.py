from flask_restful import Resource
from main.v1.admin.auth.otp_utils import send_otp, verify_otp, get_request_data
from main.database.models import Admin, RoleEnum, PasswordResetOTP
from main.extension import db

class AdminSendOTP(Resource):
    def post(self):
        data = get_request_data()
        email = data.get("email")

        if not email:
            return {"code": 400, "message": "Email is required", "status": 0}, 400

        admin = Admin.query.filter_by(email=email).first()
        if not admin:
            return {"code": 404, "message": "Admin not found", "status": 0}, 404

        otp = send_otp(email=email, role=RoleEnum.ADMIN.value)
        # In real applications, you would email the OTP instead of returning it
        return {"code": 200, "message": "OTP sent to your email", "status": 1}, 200

class AdminVerifyOTP(Resource):
    def post(self):
        data = get_request_data()
        email = data.get("email")
        otp = data.get("otp")

        if not email or not otp:
            return {"code": 400, "message": "Email and OTP are required", "status": 0}, 400

        is_verified, message = verify_otp(email=email, role=RoleEnum.ADMIN.value, input_otp=otp)
        status_code = 200 if is_verified else 400
        return {"code": status_code, "message": message, "status": int(is_verified)}, status_code


class AdminResetPassword(Resource):
    def post(self):
        data = get_request_data()
        email = data.get("email")
        new_password = data.get("new_password")
        confirm_password = data.get("confirm_password")

        if not all([email, new_password, confirm_password]):
            return {"code": 400, "message": "All fields are required", "status": 0}, 400

        if new_password != confirm_password:
            return {"code": 400, "message": "Passwords do not match", "status": 0}, 400

        admin = Admin.query.filter_by(email=email).first()
        if not admin:
            return {"code": 404, "message": "Admin not found", "status": 0}, 404

        # Ensure OTP was verified before resetting password
        latest_otp = PasswordResetOTP.query.filter_by(
            email=email,
            role=RoleEnum.ADMIN.value,
            verified=True
        ).order_by(PasswordResetOTP.created_at.desc()).first()

        if not latest_otp:
            return {"code": 403, "message": "OTP verification required", "status": 0}, 403

        # Set new password
        admin.set_password(new_password)
        db.session.commit()

        return {"code": 200, "message": "Password reset successfully", "status": 1}, 200
