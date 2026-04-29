import datetime
import stripe
import os
from flask import request
from flask_restful import Resource
from main.database.models import Payment, Proposal, db, RoleEnum, Chef
from main.common.jwt_utils import token_required
from dotenv import load_dotenv

load_dotenv()
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

class ChefPaymentResource(Resource):
    @token_required
    def get(self, user_id=None, role=None, payment_id=None):
        """Retrieve payment history for chef with complete details including transfers"""
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        try:
            chef = Chef.query.get(user_id)  
            if not chef:
                return {"code": 404, "message": "Chef not found", "status": 0}, 404
                
            if not chef.stripe_account_id:
                return {"code": 400, "message": "Chef payment account not setup", "status": 0}, 400

            if payment_id:
                payment = Payment.query.filter_by(
                    proposal_id=Proposal.query.filter_by(chef_id=user_id).subquery(),  
                    id=payment_id
                ).first()
                
                if not payment:
                    return {"code": 404, "message": "Payment not found", "status": 0}, 404

                stripe_data = {}
                transfer_data = {}
                if payment.transaction_id and payment.payment_method.lower() == 'stripe':
                    try:
                        pi = stripe.PaymentIntent.retrieve(
                            payment.transaction_id,
                            expand=['latest_charge']
                        )
                        
                        charge = None
                        if pi.latest_charge:
                            charge = stripe.Charge.retrieve(pi.latest_charge)
                        
                        stripe_data = {
                            'status': pi.status,
                            'receipt_url': charge.receipt_url if charge else None,
                            'payment_method': pi.payment_method_types[0] if pi.payment_method_types else None,
                            'amount_received': pi.amount_received / 100 if pi.amount_received else None
                        }
                        
                        if payment.transfer_id:
                            try:
                                transfer = stripe.Transfer.retrieve(payment.transfer_id)
                                transfer_data = {
                                    'transfer_status': transfer.status,
                                    'amount': transfer.amount / 100,
                                    'arrival_date': datetime.datetime.fromtimestamp(transfer.arrival_date).isoformat() if transfer.arrival_date else None,
                                    'balance_transaction': transfer.balance_transaction
                                }
                            except stripe.error.StripeError as e:
                                transfer_data = {'error': str(e)}
                                
                    except stripe.error.StripeError as e:
                        stripe_data = {'error': str(e)}
                        transfer_data = {'error': str(e)}

                return {
                    "code": 200,
                    "message": "Payment details retrieved successfully",
                    "status": 1,
                    "data": {
                        "payment_id": payment.id,
                        "proposal_id": payment.proposal_id,
                        "user_id": payment.user_id,
                        "amount": payment.amount,
                        "payment_status": payment.payment_status,
                        "payment_method": payment.payment_method,
                        "transaction_id": payment.transaction_id,
                        "paid_at": payment.paid_at.isoformat() if payment.paid_at else None,
                        "chef_amount": payment.chef_amount,
                        "platform_fee": payment.platform_fee,
                        "transfer_id": payment.transfer_id,
                        "stripe_data": stripe_data,
                        "transfer_data": transfer_data,
                        "earnings_summary": {
                            "total_amount": payment.amount,
                            "chef_earnings": payment.chef_amount,
                            "platform_fee": payment.platform_fee,
                            "net_percentage": 80
                        }
                    }
                }, 200

            else:
                payments = db.session.query(Payment).join(
                    Proposal, 
                    Proposal.id == Payment.proposal_id
                ).filter(
                    Proposal.chef_id == user_id  
                ).order_by(
                    Payment.paid_at.desc()
                ).all()
                
                payment_data = []
                total_earnings = 0
                total_fees = 0
                
                for payment in payments:
                    stripe_info = None
                    if payment.transaction_id and payment.payment_method.lower() == 'stripe':
                        try:
                            pi = stripe.PaymentIntent.retrieve(
                                payment.transaction_id,
                                expand=['latest_charge']
                            )
                            charge = pi.latest_charge
                            stripe_info = {
                                'status': pi.status,
                                'receipt_available': bool(charge.receipt_url if charge else False),
                                'amount_received': pi.amount_received / 100 if pi.amount_received else None
                            }
                        except stripe.error.StripeError:
                            pass

                    payment_data.append({
                        "payment_id": payment.id,
                        "proposal_id": payment.proposal_id,
                        "user_id": payment.user_id,
                        "amount": payment.amount,
                        "payment_status": payment.payment_status,
                        "paid_at": payment.paid_at.isoformat() if payment.paid_at else None,
                        "chef_amount": payment.chef_amount,
                        "platform_fee": payment.platform_fee,
                        "transfer_id": payment.transfer_id,
                        "stripe_info": stripe_info
                    })
                    
                    if payment.payment_status == 'Completed':
                        total_earnings += payment.chef_amount
                        total_fees += payment.platform_fee

                return {
                    "code": 200,
                    "message": "Payment history retrieved successfully",
                    "status": 1,
                    "data": {
                        "payments": payment_data,
                        "earnings_summary": {
                            "total_payments": len(payments),
                            "total_earnings": total_earnings,
                            "total_fees": total_fees,
                            "available_for_withdrawal": total_earnings,
                            "currency": "USD"
                        }
                    }
                }, 200

        except Exception as e:
            return {"code": 500, "message": f"Error fetching payments: {str(e)}", "status": 0}, 500