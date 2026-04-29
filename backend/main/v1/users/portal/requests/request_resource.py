import datetime
from flask import request
from flask_restful import Resource
from main.database.models import BookingRequest, db, RoleEnum
from main.common.jwt_utils import token_required

class UserBookingRequestResource(Resource):
    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        if request.content_type.startswith('multipart/form-data'):
            data = request.form
        else:
            data = request.get_json() or {}

        required_fields = ["event_type", "location", "event_date", "guests", "cuisine_preferences"]
        if not all(data.get(field) for field in required_fields):
            return {"code": 400, "message": "Missing required fields", "status": 0}, 400

        try:
            event_date = datetime.datetime.fromisoformat(data["event_date"])
        except ValueError:
            return {"code": 400, "message": "Invalid date format, use ISO format (YYYY-MM-DDTHH:MM:SS)", "status": 0}, 400

        new_request = BookingRequest(
            user_id=user_id,
            event_type=data["event_type"],
            location=data["location"],
            event_date=event_date,
            guests=int(data["guests"]),
            cuisine_preferences=data["cuisine_preferences"],
            additional_notes=data.get("additional_notes"),
            status="Pending"
        )

        db.session.add(new_request)
        db.session.commit()

        return {
            "code": 201,
            "message": "Booking request submitted successfully",
            "status": 1,
            "data": {
                "request_id": new_request.id,
                "event_type": new_request.event_type,
                "location": new_request.location,
                "event_date": new_request.event_date.isoformat(),
                "guests": new_request.guests,
                "cuisine_preferences": new_request.cuisine_preferences,
                "additional_notes": new_request.additional_notes,
                "status": new_request.status
            }
        }, 201

    @token_required
    def get(self, user_id, role, request_id=None):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        if request_id:
            booking = BookingRequest.query.filter_by(id=request_id, user_id=user_id).first()
            if not booking:
                return {"code": 404, "message": "Booking request not found", "status": 0}, 404

            return {
                "code": 200,
                "message": "Booking request retrieved successfully",
                "status": 1,
                "data": {
                    "request_id": booking.id,
                    "event_type": booking.event_type,
                    "location": booking.location,
                    "event_date": booking.event_date.isoformat(),
                    "guests": booking.guests,
                    "cuisine_preferences": booking.cuisine_preferences,
                    "additional_notes": booking.additional_notes,
                    "status": booking.status
                }
            }, 200
        else:
            user_requests = BookingRequest.query.filter_by(user_id=user_id).all()

            if not user_requests:
                return {"code": 404, "message": "No booking requests found", "status": 0}, 404

            bookings_data = [{
                "request_id": req.id,
                "event_type": req.event_type,
                "location": req.location,
                "event_date": req.event_date.isoformat(),
                "guests": req.guests,
                "cuisine_preferences": req.cuisine_preferences,
                "additional_notes": req.additional_notes,
                "status": req.status
            } for req in user_requests]

            return {
                "code": 200,
                "message": "User booking requests retrieved successfully",
                "status": 1,
                "data": bookings_data
            }, 200

    @token_required
    def put(self, user_id, role, request_id):
        """Update booking details before approval (status = 'Pending')."""
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        booking = BookingRequest.query.filter_by(id=request_id, user_id=user_id).first()

        if not booking:
            return {"code": 404, "message": "Booking request not found", "status": 0}, 404

        if booking.status != "Pending":
            return {"code": 400, "message": "Cannot modify an approved request", "status": 0}, 400

        if request.content_type.startswith('multipart/form-data'):
            data = request.form
        else:
            data = request.get_json() or {}

        booking.event_type = data.get("event_type", booking.event_type)
        booking.location = data.get("location", booking.location)

        if "event_date" in data:
            try:
                booking.event_date = datetime.datetime.fromisoformat(data["event_date"])
            except ValueError:
                return {"code": 400, "message": "Invalid date format, use ISO format (YYYY-MM-DDTHH:MM:SS)", "status": 0}, 400

        if "guests" in data:
            booking.guests = int(data["guests"])

        booking.cuisine_preferences = data.get("cuisine_preferences", booking.cuisine_preferences)
        booking.additional_notes = data.get("additional_notes", booking.additional_notes)

        db.session.commit()

        return {
            "code": 200,
            "message": "Booking request updated successfully",
            "status": 1,
            "data": {
                "request_id": booking.id,
                "event_type": booking.event_type,
                "location": booking.location,
                "event_date": booking.event_date.isoformat(),
                "guests": booking.guests,
                "cuisine_preferences": booking.cuisine_preferences,
                "additional_notes": booking.additional_notes,
                "status": booking.status
            }
        }, 200
