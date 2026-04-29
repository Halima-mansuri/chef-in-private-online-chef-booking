import datetime
from flask import request
from flask_restful import Resource
from main.extension import db
from main.database.models import Notification, RoleEnum
from main.common.jwt_utils import token_required


class UserNotificationResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        try:
            notifications = Notification.query.filter(
                (Notification.recipient_id == user_id) & (Notification.recipient_role == 'user')
                | (Notification.recipient_id == None)  
            ).order_by(Notification.sent_at.desc()).all()

            if not notifications:
                return {
                    "code": 404,
                    "message": "No notifications found",
                    "status": 0
                }, 404

            data = [
                {
                    "id": n.id,
                    "message": n.message,
                    "sent_at": n.sent_at.isoformat()
                }
                for n in notifications
            ]

            return {
                "code": 200,
                "message": "Notifications retrieved successfully",
                "status": 1,
                "data": data
            }, 200

        except Exception as e:
            return {
                "code": 500,
                "message": f"Failed to retrieve notifications: {str(e)}",
                "status": 0
            }, 500
