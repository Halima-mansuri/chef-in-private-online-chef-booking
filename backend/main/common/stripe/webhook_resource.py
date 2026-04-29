from flask import request
from flask_restful import Resource
import stripe
import os
from main.extension import db
from main.database.models import Proposal, Payment
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

class StripeWebhookResource(Resource):
    def post(self):

        payload = request.data
        sig_header = request.headers.get('Stripe-Signature')

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, STRIPE_WEBHOOK_SECRET
            )
        except stripe.error.SignatureVerificationError:
            return {"message": "Invalid signature"}, 400
        except Exception as e:
            return {"message": f"Webhook error: {str(e)}"}, 400

        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            metadata = session.get('metadata', {})

            proposal_id = metadata.get('proposal_id')
            user_id = metadata.get('user_id')

            proposal = Proposal.query.get(proposal_id)
            if not proposal:
                return {"message": "Proposal not found"}, 404

            if proposal.status == "Paid":
                return {"message": "Already processed"}, 200

            try:
                payment_intent_id = session.get('payment_intent')

                payment_intent = stripe.PaymentIntent.retrieve(
                    payment_intent_id, expand=["charges.data.transfer"] #expand=["charges"]
                )

                charge = None
                try:
                    if payment_intent.charges and payment_intent.charges.data:
                        charge = payment_intent.charges.data[0]
                    else:
                        print(" No charges found in PaymentIntent.")
                except Exception as charge_err:
                    print(f" Exception while accessing charges: {str(charge_err)}")
                    charge = None

                transfer_id = charge.transfer if charge and charge.transfer else None

                total_amount = session['amount_total'] / 100
                platform_fee = round(total_amount * 0.20, 2)
                chef_amount = round(total_amount * 0.80, 2)

                print(f" Amounts: total={total_amount}, platform_fee={platform_fee}, chef_amount={chef_amount}")

                payment = Payment(
                    user_id=user_id,
                    proposal_id=proposal.id,
                    amount=total_amount,
                    payment_status="Completed",
                    payment_method="card",
                    transaction_id=payment_intent.id,
                    paid_at=datetime.utcnow(),
                    platform_fee=platform_fee,
                    chef_amount=chef_amount,
                    transfer_id=transfer_id
                )

                db.session.add(payment)
                proposal.status = "Paid"
                db.session.commit()

                return {"message": "Payment recorded successfully"}, 200

            except Exception as e:
                db.session.rollback()
                print("Error during payment saving:", str(e))
                return {"message": f"Payment processing failed: {str(e)}"}, 500

        return {"message": "Webhook received"}, 200
