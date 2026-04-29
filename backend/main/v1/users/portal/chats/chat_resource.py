from flask import request, jsonify
from flask_restful import Resource
from datetime import datetime
from main.database.models import ChatMessage, Admin, User, db, RoleEnum
from main.common.jwt_utils import token_required

def parse_request_data():
    content_type = request.content_type or ""
    if content_type.startswith('multipart/form-data'):
        return request.form
    return request.get_json() or {}

class ConciergeChatResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Only clients can access chat history", "status": 0}, 403

        messages = ChatMessage.query.filter_by(sender_id=user_id).order_by(ChatMessage.sent_at).all()
        data = [
            {
                "id": msg.id,
                "sender_id": msg.sender_id,
                "receiver_id": msg.receiver_id,
                "message": msg.message,
                "sent_at": msg.sent_at.isoformat() if msg.sent_at else None
            }
            for msg in messages
        ]
        return {"code": 200, "data": data, "status": 1}, 200

    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Only clients can initiate chat", "status": 0}, 403

        data = parse_request_data()
        message = data.get("message")
        if not message:
            return {"code": 400, "message": "Message is required", "status": 0}, 400

        # Route to first admin (can be enhanced for load balancing or role-based routing)
        admin = Admin.query.first()
        if not admin:
            return {"code": 404, "message": "No admin available to chat", "status": 0}, 404

        try:
            chat_msg = ChatMessage(
                sender_id=user_id,
                receiver_id=admin.id,
                message=message,
                sent_at=datetime.utcnow()
            )
            db.session.add(chat_msg)
            db.session.commit()

            return {
                "code": 201,
                "message": "Message sent successfully",
                "data": {
                    "id": chat_msg.id,
                    "sender_id": chat_msg.sender_id,
                    "receiver_id": chat_msg.receiver_id,
                    "message": chat_msg.message,
                    "sent_at": chat_msg.sent_at.isoformat()
                },
                "status": 1
            }, 201
        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": "Failed to send message", "error": str(e), "status": 0}, 500
