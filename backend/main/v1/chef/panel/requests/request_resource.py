from flask import request
from flask_restful import Resource
from datetime import datetime, timedelta
from main.database.models import Proposal, BookingRequest
from main.extension import db
from main.common.jwt_utils import token_required
from main.database.models import RoleEnum

class ChefBookingsResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        now = datetime.utcnow()
        last_24_hours = now - timedelta(hours=24)

        proposals = Proposal.query.filter_by(chef_id=user_id, status='Accepted').all()

        upcoming_bookings = []
        for proposal in proposals:
            booking = proposal.booking_request
            if booking.event_date >= now:
                upcoming_bookings.append({
                    "booking_id": booking.id,
                    "event_type": booking.event_type,
                    "location": booking.location,
                    "event_date": booking.event_date.isoformat(),
                    "guests": booking.guests,
                    "cuisine_preferences": booking.cuisine_preferences,
                    "additional_notes": booking.additional_notes,
                    "status": booking.status,
                    "created_at": booking.created_at.isoformat(),
                    "last_minute_change": booking.created_at >= last_24_hours
                })

        return {
            "code": 200,
            "message": "Upcoming bookings retrieved successfully",
            "status": 1,
            "data": upcoming_bookings
        }, 200
