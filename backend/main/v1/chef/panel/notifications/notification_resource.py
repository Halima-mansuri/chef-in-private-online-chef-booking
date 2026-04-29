from flask_restful import Resource
from flask import request
from main.database.models import Notification, Proposal, Payment, BookingRequest, db, RoleEnum
from main.common.jwt_utils import token_required
from datetime import datetime

class ChefNotificationsResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        notifications_list = []

        general_notifications = Notification.query.filter(
            (Notification.recipient_role == 'chef') | (Notification.recipient_id == None)
        ).order_by(Notification.sent_at.desc()).all()

        for notif in general_notifications:
            notifications_list.append({
                "type": "general",
                "message": notif.message,
                "sent_at": notif.sent_at.isoformat()
            })

        proposals = Proposal.query.filter_by(chef_id=user_id).order_by(Proposal.sent_at.desc()).all()
        for prop in proposals:
            notifications_list.append({
                "type": "proposal",
                "message": f"New proposal status: {prop.status} for event on {prop.booking_request.event_date.strftime('%Y-%m-%d')}",
                "sent_at": prop.sent_at.isoformat()
            })

        for prop in proposals:
            for payment in prop.payments:
                notifications_list.append({
                    "type": "payment",
                    "message": f"Payment of ₹{payment.amount:.2f} received. Status: {payment.payment_status}",
                    "sent_at": payment.paid_at.isoformat()
                })

        for prop in proposals:
            booking = prop.booking_request
            notifications_list.append({
                "type": "event_update",
                "message": f"Event update for booking #{booking.id} - Status: {booking.status}",
                "sent_at": booking.created_at.isoformat()
            })

        notifications_list.sort(key=lambda x: x["sent_at"], reverse=True)

        return {
            "code": 200,
            "data": notifications_list,
            "message": "Chef notifications retrieved",
            "status": 1
        }, 200
