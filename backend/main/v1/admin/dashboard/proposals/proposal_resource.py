import os
import stripe
from flask import request, jsonify
from flask_restful import Resource
from datetime import datetime
from main.database.models import Proposal, BookingRequest, Chef, db, RoleEnum
from main.common.jwt_utils import token_required
from main.extension.mail import send_email
from dotenv import load_dotenv

load_dotenv()
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

FRONTEND_BASE_URL = os.getenv("FRONTEND_BASE_URL", "https://chef-in-private.com")


def parse_request_data():
    content_type = request.content_type or ""
    if content_type.startswith('multipart/form-data'):
        return request.form
    return request.get_json() or {}


class AdminProposalResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        proposals = Proposal.query.all()
        data = [
            {
                "id": proposal.id,
                "request_id": proposal.request_id,
                "chef_id": proposal.chef_id,
                "chef_name": proposal.chef.full_name,
                "event_type": proposal.booking_request.event_type,
                "location": proposal.booking_request.location,
                "event_date": proposal.booking_request.event_date.isoformat() if proposal.booking_request.event_date else None,
                "guests": proposal.booking_request.guests,
                "cuisine_preferences": proposal.booking_request.cuisine_preferences,
                "total_price": proposal.total_price,
                "details": proposal.details,
                "status": proposal.status,
                "sent_at": proposal.sent_at.isoformat() if proposal.sent_at else None
            }
            for proposal in proposals
        ]
        return {"code": 200, "data": data, "status": 1}, 200

    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        data = parse_request_data()
        required_fields = ["request_id", "chef_id", "total_price", "details"]
        for field in required_fields:
            if not data.get(field):
                return {"code": 400, "message": f"{field} is required", "status": 0}, 400

        booking_request = BookingRequest.query.get(data.get("request_id"))
        if not booking_request:
            return {"code": 404, "message": "Booking request not found", "status": 0}, 404

        chef = Chef.query.get(data.get("chef_id"))
        if not chef:
            return {"code": 404, "message": "Chef not found", "status": 0}, 404

        existing_proposal = Proposal.query.filter(
            Proposal.chef_id == chef.id
        ).join(BookingRequest).filter(
            BookingRequest.event_date == booking_request.event_date
        ).first()

        if existing_proposal:
            return {"code": 400, "message": "Chef is already booked on this date", "status": 0}, 400

        try:
            new_proposal = Proposal(
                request_id=booking_request.id,
                chef_id=chef.id,
                total_price=float(data.get("total_price")),
                details=data.get("details"),
                status="Pending",
                sent_at=datetime.utcnow()
            )
            db.session.add(new_proposal)
            db.session.commit()

            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                mode='payment',
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': f"Private Chef Booking - {booking_request.event_type} on {booking_request.event_date}"
                        },
                        'unit_amount': int(data.get("total_price") * 100),
                    },
                    'quantity': 1,
                }],
                payment_intent_data={
                    'application_fee_amount': int(data.get("total_price") * 100 * 0.20),  # 20% to platform
                    'transfer_data': {
                        'destination': chef.stripe_account_id
                    }
                },
                metadata={
                        "proposal_id": str(new_proposal.id),
                        "user_id": str(booking_request.user.id),
                        "chef_id": str(chef.id),
                        "total_price": str(data.get("total_price")),
                        "platform_fee": str(int(float(data.get("total_price")) * 0.20)),
                    },      
                customer_email=booking_request.user.email,
                success_url = "https://example.com/success",
                cancel_url = "https://example.com/cancel"
            )
            stripe_url = session.url

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Stripe error: {str(e)}", "status": 0}, 500

        subject = "Your Bespoke Proposal from Chef In Private"
        recipient = "peter@yopmail.com"
        body = f"""
        Dear {booking_request.user.full_name},

        Thank you for entrusting Chef In Private with your vision. 
        We are delighted to present your bespoke proposal:

        • Event Type: {booking_request.event_type}
        • Location: {booking_request.location}
        • Date: {booking_request.event_date}
        • Number of Guests: {booking_request.guests}
        • Cuisine: {booking_request.cuisine_preferences}
        • Total Investment: ${new_proposal.total_price}

        To secure your experience, please complete the payment via the link below:
        {stripe_url}

        Our team is at your disposal for any questions or adjustments. 
        We look forward to creating an unforgettable experience for you.

        Warm regards,  
        The Chef In Private Concierge Team
        """
        send_email(subject, recipient, body)

        return {
            "code": 201,
            "message": "Proposal created and checkout session generated successfully",
            "status": 1,
            "data": {
                "id": new_proposal.id,
                "request_id": new_proposal.request_id,
                "chef_id": new_proposal.chef_id,
                "total_price": new_proposal.total_price,
                "details": new_proposal.details,
                "status": new_proposal.status,
                "sent_at": new_proposal.sent_at.isoformat(),
                "checkout_url": stripe_url
            }
        }, 201

    @token_required
    def delete(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        data = parse_request_data()
        proposal_id = data.get("proposal_id")

        if not proposal_id:
            return {"code": 400, "message": "Proposal ID is required", "status": 0}, 400

        proposal = Proposal.query.get(proposal_id)
        if not proposal:
            return {"code": 404, "message": "Proposal not found", "status": 0}, 404

        try:
            db.session.delete(proposal)
            db.session.commit()
            return {"code": 200, "message": "Proposal deleted successfully", "status": 1}, 200
        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to delete proposal: {str(e)}", "status": 0}, 500
