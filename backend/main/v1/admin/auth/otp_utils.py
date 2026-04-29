import random
import datetime
from flask import request
from main.extension import db
from main.database.models import PasswordResetOTP
from main.extension.mail import send_email


def generate_otp():
    """Generate a 6-digit OTP."""
    return str(random.randint(100000, 999999))


def save_otp(email, role, otp, expiry_minutes=10):
    """Save OTP to the database for a given email and role."""
    expires_at = datetime.datetime.utcnow() + datetime.timedelta(minutes=expiry_minutes)

    # Delete previous unverified OTPs for same email and role
    PasswordResetOTP.query.filter_by(email=email, role=role, verified=False).delete()

    new_otp = PasswordResetOTP(
        email=email,
        otp=otp,
        role=role,
        expires_at=expires_at
    )
    db.session.add(new_otp)
    db.session.commit()
    return new_otp

def send_otp(email, role):
    """Generate and send OTP to the user's email."""
    otp = generate_otp()
    save_otp(email=email, role=role, otp=otp)

    subject = "Chef in Private - Your OTP for Password Reset"
    body = (
        f"Hello,\n\n"
        f"Your OTP for password reset is: {otp}\n"
        f"It is valid for 10 minutes.\n\n"
        f"If you did not request this, please ignore this email.\n\n"
        f"— Chef in Private Team"
    )

    send_email(subject=subject, recipient=email, body=body)
    return True  # Just return status or message (not the OTP itself)


def verify_otp(email, role, input_otp):
    """Verify the OTP for given email and role."""
    record = PasswordResetOTP.query.filter_by(
        email=email,
        role=role,
        verified=False
    ).order_by(PasswordResetOTP.created_at.desc()).first()

    if not record:
        return False, "No OTP found or already verified."

    if record.is_expired():
        return False, "OTP has expired."

    if record.otp != input_otp:
        return False, "Invalid OTP."

    # Mark OTP as verified
    record.verified = True
    db.session.commit()
    return True, "OTP verified successfully."


def get_request_data():
    """Get request data from JSON or form."""
    if request.content_type and request.content_type.startswith('multipart/form-data'):
        return request.form
    return request.get_json() or {}
