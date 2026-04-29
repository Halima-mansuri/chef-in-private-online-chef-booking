import datetime
from flask import request
from flask_restful import Resource
from main.database.models import db, User, Chef, Notification
from main.common.jwt_utils import token_required
from main.database.models import RoleEnum

class AdminNotificationResource(Resource):
    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.ADMIN.value: 
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        if request.content_type.startswith('multipart/form-data'):
            data = request.form
        else:
            data = request.get_json() or {}

        message = data.get("message")
        recipient_role = data.get("recipient_role") 

        if not message:
            return {"code": 400, "message": "Notification message is required", "status": 0}, 400

        recipients = []
        if recipient_role == "user":
            recipients = User.query.all()
        elif recipient_role == "chef":
            recipients = Chef.query.all()
        else:
            recipients = User.query.all() + Chef.query.all()

        try:
            for recipient in recipients:
                notification = Notification(
                    recipient_id=recipient.id,
                    recipient_role=recipient_role,
                    message=message,
                    sent_at=datetime.datetime.utcnow().isoformat()
                )
                db.session.add(notification)
            db.session.commit()

            return {"code": 201, "message": "Notification sent successfully", "status": 1}, 201
        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to send notification: {str(e)}", "status": 0}, 500

    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.ADMIN.value:  
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        notifications = Notification.query.order_by(Notification.sent_at.desc()).all()
        data = [{
            "id": n.id,
            "recipient_id": n.recipient_id,
            "recipient_role": n.recipient_role,
            "message": n.message,
            "sent_at": n.sent_at.isoformat()
        } for n in notifications]

        return {"code": 200, "data": data, "status": 1}, 200
