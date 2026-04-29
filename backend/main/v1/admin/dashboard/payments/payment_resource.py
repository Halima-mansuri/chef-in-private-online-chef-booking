import datetime
from flask import request
from flask_restful import Resource
from main.extension import db
from main.database.models import Payment, RoleEnum
from main.common.jwt_utils import token_required

class AdminPaymentResource(Resource):

    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"status": "error", "message": "Unauthorized access."}, 403

        status_filter = request.args.get("status")

        query = Payment.query
        if status_filter:
            query = query.filter_by(payment_status=status_filter)

        payments = query.order_by(Payment.paid_at.desc()).all()

        if not payments:
            return {"status": "error", "message": "No payments found."}, 404

        result = []
        for p in payments:
            result.append({
                "payment_id": p.id,
                "user_id": p.user_id,
                "proposal_id": p.proposal_id,
                "amount": p.amount,
                "payment_status": p.payment_status,
                "payment_method": p.payment_method,
                "transaction_id": p.transaction_id,
                "platform_fee": p.platform_fee,
                "chef_amount": p.chef_amount,
                "paid_at": p.paid_at.isoformat() if p.paid_at else None,
                "transfer_id": p.transfer_id,
            })

        return {
            "status": "success",
            "message": "Payments fetched successfully.",
            "payments": result
        }, 200

    @token_required
    def patch(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"status": "error", "message": "Unauthorized access."}, 403

        if request.content_type.startswith("multipart/form-data"):
            data = request.form
        else:
            data = request.get_json() or {}

        payment_id = data.get("payment_id")
        new_status = data.get("payment_status")

        if not payment_id or not new_status:
            return {"status": "error", "message": "Missing required fields."}, 400

        payment = Payment.query.get(payment_id)
        if not payment:
            return {"status": "error", "message": "Payment not found."}, 404

        old_status = payment.payment_status
        payment.payment_status = new_status
        db.session.commit()

        return {
            "status": "success",
            "message": f"Payment status updated from {old_status} to {new_status}.",
            "payment_id": payment.id
        }, 200

    @token_required
    def delete(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"status": "error", "message": "Unauthorized access."}, 403

        payment_id = request.args.get("payment_id")
        if not payment_id:
            return {"status": "error", "message": "Payment ID required."}, 400

        payment = Payment.query.get(payment_id)
        if not payment:
            return {"status": "error", "message": "Payment not found."}, 404

        db.session.delete(payment)
        db.session.commit()

        return {
            "status": "success",
            "message": f"Payment with ID {payment_id} deleted."
        }, 200
