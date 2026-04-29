from flask import request, jsonify
from flask_restful import Resource
from main.database.models import BookingRequest, db, RoleEnum
from main.common.jwt_utils import token_required
from datetime import datetime

def parse_request_data():
    if request.content_type.startswith('multipart/form-data'):
        data = request.form
    else:
        data = request.get_json() or {}
    return data

class AdminBookingRequestResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        requests = BookingRequest.query.all()
        data = [
            {
                "id": req.id,
                "user_id": req.user_id,
                "event_type": req.event_type,
                "location": req.location,
                "event_date": req.event_date.isoformat() if req.event_date else None,
                "guests": req.guests,
                "cuisine_preferences": req.cuisine_preferences,
                "status": req.status,
                "additional_notes": req.additional_notes,
                "created_at": req.created_at.isoformat() if req.created_at else None
            } for req in requests
        ]
        return {"code": 200, "data": data, "status": 1}, 200

    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        data = parse_request_data()

        required_fields = [
            "user_id", "event_type", "location", "event_date",
            "guests", "cuisine_preferences", "additional_notes"
        ]
        for field in required_fields:
            if not data.get(field):
                return {"code": 400, "message": f"{field} is required", "status": 0}, 400

        try:
            event_date = data.get('event_date').strip()
            new_request = BookingRequest(
                user_id=int(data['user_id']),
                event_type=data['event_type'],
                location=data['location'],
                event_date=datetime.strptime(event_date, "%Y-%m-%dT%H:%M:%S"),
                guests=int(data['guests']),
                cuisine_preferences=data['cuisine_preferences'],
                additional_notes=data['additional_notes'],
                status="Pending"
            )
            db.session.add(new_request)
            db.session.commit()

            return {
                "code": 201,
                "message": "Booking request created successfully",
                "status": 1,
                "data": {
                    "id": new_request.id,
                    "user_id": new_request.user_id,
                    "event_type": new_request.event_type,
                    "location": new_request.location,
                    "event_date": new_request.event_date.isoformat(),
                    "guests": new_request.guests,
                    "cuisine_preferences": new_request.cuisine_preferences,
                    "status": new_request.status,
                    "additional_notes": new_request.additional_notes,
                    "created_at": new_request.created_at.isoformat()
                }
            }, 201

        except Exception as e:
            db.session.rollback()
            return {"code": 500, "message": f"Failed to create booking request: {str(e)}", "status": 0}, 500

class AdminBookingRequestDetailResource(Resource):
    @token_required
    def get(self, user_id, role, request_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        request_obj = BookingRequest.query.get(request_id)
        if not request_obj:
            return {"code": 404, "message": "Booking request not found", "status": 0}, 404

        data = {
            "id": request_obj.id,
            "user_id": request_obj.user_id,
            "event_type": request_obj.event_type,
            "location": request_obj.location,
            "event_date": request_obj.event_date.isoformat() if request_obj.event_date else None,
            "guests": request_obj.guests,
            "cuisine_preferences": request_obj.cuisine_preferences,
            "status": request_obj.status,
            "additional_notes": request_obj.additional_notes,
            "created_at": request_obj.created_at.isoformat() if request_obj.created_at else None
        }
        return {"code": 200, "data": data, "status": 1}, 200
    
    @token_required
    def put(self, user_id, role, request_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        request_obj = BookingRequest.query.get(request_id)
        if not request_obj:
            return {"code": 404, "message": "Booking request not found", "status": 0}, 404

        data = parse_request_data()
        status = data.get('status')

        if status not in ["Pending", "Approved", "Rejected"]:
            return {"code": 400, "message": "Invalid status", "status": 0}, 400

        request_obj.status = status
        db.session.commit()

        return {"code": 200, "message": "Request updated successfully", "status": 1}, 200

    @token_required
    def delete(self, user_id, role, request_id):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        request_obj = BookingRequest.query.get(request_id)
        if not request_obj:
            return {"code": 404, "message": "Booking request not found", "status": 0}, 404

        db.session.delete(request_obj)
        db.session.commit()

        return {"code": 200, "message": "Request deleted successfully", "status": 1}, 200
