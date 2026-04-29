import datetime 
from main.extension import db, bcrypt
from enum import Enum

class RoleEnum(Enum):
    ADMIN = "1"
    USER = "2"
    CHEF = "3"

# User Model
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.Enum(RoleEnum), nullable=False, default=RoleEnum.USER)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    profile_picture = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    booking_requests = db.relationship("BookingRequest", back_populates="user")
    payments = db.relationship("Payment", back_populates="user")
    reviews = db.relationship("Review", back_populates="user")
    sent_messages = db.relationship("ChatMessage", back_populates="sender")

    def set_password(self, password):
        self.password = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password, password)


# Chef Model
class Chef(db.Model):
    __tablename__ = "chefs"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    experience_years = db.Column(db.Integer, nullable=False)
    cuisine_specialty = db.Column(db.String(200), nullable=False)
    rating = db.Column(db.Float, default=0.0)  
    profile_picture = db.Column(db.String(255), nullable=True) 
    stripe_account_id = db.Column(db.String(100), unique=True, nullable=True) 
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    proposals = db.relationship("Proposal", back_populates="chef")
    reviews = db.relationship("Review", back_populates="chef")

    def set_password(self, password):
        self.password = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password, password)


# Booking Request Model 
class BookingRequest(db.Model):
    __tablename__ = "booking_requests"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey("users.id", ondelete="CASCADE"),nullable=False)    
    event_type = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(255), nullable=False)
    event_date = db.Column(db.DateTime, nullable=False)
    guests = db.Column(db.Integer, nullable=False)
    cuisine_preferences = db.Column(db.String(255), nullable=False)
    additional_notes = db.Column(db.Text)
    status = db.Column(db.String(50), default="Pending")  # Pending, Approved, Rejected
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    user = db.relationship("User", back_populates="booking_requests", passive_deletes=True)
    proposals = db.relationship("Proposal", back_populates="booking_request", cascade="all, delete-orphan", passive_deletes=True)


# Proposal Model
class Proposal(db.Model):
    __tablename__ = "proposals"

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey("booking_requests.id", ondelete="CASCADE"),nullable=False)
    chef_id = db.Column(db.Integer, db.ForeignKey("chefs.id", ondelete="CASCADE"), nullable=False )
    total_price = db.Column(db.Float, nullable=False)
    details = db.Column(db.Text, nullable=False)
    sent_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    status = db.Column(db.String(50), default="Pending")  # Pending, Accepted, Rejected


    booking_request = db.relationship("BookingRequest", back_populates="proposals", passive_deletes=True)
    chef = db.relationship("Chef", back_populates="proposals", passive_deletes=True)
    payments = db.relationship("Payment", back_populates="proposal", cascade="all, delete-orphan", passive_deletes=True)


# Payment Model
class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey("users.id", ondelete="CASCADE"),nullable=False)
    proposal_id = db.Column(db.Integer,db.ForeignKey("proposals.id", ondelete="CASCADE"),nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_status = db.Column(db.String(50), default="Pending")  # Pending, Completed, Failed
    payment_method = db.Column(db.String(50), nullable=False)
    transaction_id = db.Column(db.String(100), unique=True, nullable=False)
    paid_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    platform_fee = db.Column(db.Float, nullable=False)  
    chef_amount = db.Column(db.Float, nullable=False)   
    transfer_id = db.Column(db.String(100))  

    user = db.relationship("User", back_populates="payments", passive_deletes=True)
    proposal = db.relationship("Proposal", back_populates="payments", passive_deletes=True)


# Review & Ratings Model
class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    chef_id = db.Column(db.Integer, db.ForeignKey("chefs.id"), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    review_text = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    admin_response = db.Column(db.Text, nullable=True)
    chef_response = db.Column(db.Text, nullable=True)  

    user = db.relationship("User", back_populates="reviews")
    chef = db.relationship("Chef", back_populates="reviews")


# Notification Model
class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    recipient_id = db.Column(db.Integer, nullable=True)  
    recipient_role = db.Column(db.String(50), nullable=True) 
    message = db.Column(db.Text, nullable=False)
    sent_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)


# Admin Model
class Admin(db.Model):
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    profile_picture = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    received_messages = db.relationship("ChatMessage", back_populates="receiver")

    def set_password(self, password):
        self.password = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password, password)


# Chat Model (For Concierge Chat)
class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey("admins.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    sent_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    sender = db.relationship("User", back_populates="sent_messages")
    receiver = db.relationship("Admin", back_populates="received_messages")

# Password Reset OTP Model
class PasswordResetOTP(db.Model):
    __tablename__ = "password_reset_otp"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), nullable=False)
    otp = db.Column(db.String(6), nullable=False)  # Store plain or hashed (if needed)
    role = db.Column(db.String(10), nullable=False)  # 'user', 'chef', or 'admin'
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    verified = db.Column(db.Boolean, default=False)

    def is_expired(self):
        return datetime.datetime.utcnow() > self.expires_at


