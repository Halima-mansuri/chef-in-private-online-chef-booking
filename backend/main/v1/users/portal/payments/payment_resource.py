import datetime
import stripe
from flask import request
from flask_restful import Resource
from main.extension import db
from main.database.models import User, Chef, Proposal, Payment, RoleEnum
from main.common.jwt_utils import token_required
from dotenv import load_dotenv
import os

load_dotenv()
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

class UserPaymentResource(Resource):
    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"status": "error", "message": "Unauthorized access."}, 403

        if request.content_type.startswith('multipart/form-data'):
            data = request.form
        else:
            data = request.get_json() or {}

        required_fields = ["proposal_id", "amount"]
        if not all(data.get(field) for field in required_fields):
            return {"status": "error", "message": "Missing required fields."}, 400

        proposal = Proposal.query.get(data["proposal_id"])
        if not proposal:
            return {"status": "error", "message": "Proposal not found."}, 404

        if proposal.status != "Accepted":
            return {"status": "error", "message": "Proposal must be accepted before payment."}, 400

        chef = proposal.chef
        if not chef.stripe_account_id:
            return {"status": "error", "message": "Chef is not onboarded for payments."}, 400

        amount = int(data["amount"])  # In cents
        platform_fee = int(amount * 0.20)
        chef_amount = amount - platform_fee

        try:
            # Create Stripe Checkout Session for payment
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                mode='payment',
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'unit_amount': amount,
                        'product_data': {
                            'name': f"Payment for Proposal #{proposal.id}",
                        },
                    },
                    'quantity': 1,
                }],
                metadata={
                    'user_id': user_id,
                    'proposal_id': proposal.id
                },
                payment_intent_data={
                    'application_fee_amount': platform_fee,
                    'transfer_data': {
                        'destination': chef.stripe_account_id
                    }
                },
                success_url='https://yourdomain.com/success?session_id={CHECKOUT_SESSION_ID}',
                cancel_url='https://yourdomain.com/cancel'
            )

            # Log the session details
            print("Stripe Checkout Session ID:", session.id)
            print("Stripe Checkout Payment Intent:", session.payment_intent)

            # Optionally, fetch the session again to make sure payment_intent is available
            fetched_session = stripe.checkout.Session.retrieve(session.id)
            print("Fetched Payment Intent:", fetched_session.payment_intent)
            
            # Save payment record in DB
            new_payment = Payment(
                user_id=user_id,
                proposal_id=proposal.id,
                amount=amount / 100.0,
                payment_status="Pending",
                payment_method="Stripe Checkout",
                transaction_id=fetched_session.payment_intent, 
                paid_at=datetime.datetime.utcnow(),
                platform_fee=platform_fee / 100.0,
                chef_amount=chef_amount / 100.0
            )

            db.session.add(new_payment)
            db.session.commit()

            return {
                "status": "success",
                "message": "Payment link generated successfully.",
                "payment_link": session.url,
                "payment_id": new_payment.id
            }, 201


        except stripe.error.StripeError as e:
            return {"status": "error", "message": str(e)}, 500

    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"status": "error", "message": "Unauthorized access."}, 403

        payments = Payment.query.filter_by(user_id=user_id).all()
        if not payments:
            return {"status": "error", "message": "No payments found."}, 404

        payment_data = [
            {
                "payment_id": p.id,
                "proposal_id": p.proposal_id,
                "amount": p.amount,
                "payment_method": p.payment_method,
                "payment_status": p.payment_status,
                "transaction_id": p.transaction_id,
                "platform_fee": p.platform_fee,
                "chef_amount": p.chef_amount,
                "paid_at": p.paid_at.isoformat()
            }
            for p in payments
        ]

        return {
            "status": "success",
            "message": "Payments retrieved successfully.",
            "data": payment_data
        }, 200
