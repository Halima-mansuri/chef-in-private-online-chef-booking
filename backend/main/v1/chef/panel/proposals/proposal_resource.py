from flask_restful import Resource
from flask import request
from main.extension import db
from main.database.models import Proposal, BookingRequest, Chef
from main.common.jwt_utils import token_required
from datetime import datetime
from main.database.models import RoleEnum

class ChefProposalsResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        proposals = Proposal.query.filter_by(chef_id=user_id).all()
        data = []
        for proposal in proposals:
            booking = proposal.booking_request
            data.append({
                "proposal_id": proposal.id,
                "request_id": proposal.request_id,
                "total_price": proposal.total_price,
                "details": proposal.details,
                "status": proposal.status,
                "sent_at": proposal.sent_at.isoformat(),
                "event": {
                    "event_type": booking.event_type,
                    "location": booking.location,
                    "event_date": booking.event_date.isoformat(),
                    "guests": booking.guests,
                    "cuisine_preferences": booking.cuisine_preferences,
                    "additional_notes": booking.additional_notes,
                    "user_id": booking.user_id,
                }
            })

        return {
            "code": 200,
            "data": data,
            "message": "Proposals fetched successfully",
            "status": 1
        }, 200

    @token_required
    def put(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        if request.content_type.startswith('multipart/form-data'):
            data = request.form
        else:
            data = request.get_json() or {}

        proposal_id = data.get("proposal_id")
        new_status = data.get("status")
        input_message = data.get("details")

        if not proposal_id or new_status not in ["Accepted", "Rejected"]:
            return {"code": 400, "message": "Missing or invalid data", "status": 0}, 400

        proposal = Proposal.query.filter_by(id=proposal_id, chef_id=user_id).first()
        if not proposal:
            return {"code": 404, "message": "Proposal not found", "status": 0}, 404

        proposal.status = new_status
        if input_message:
            proposal.details = input_message
        db.session.commit()

        return {
            "code": 200,
            "message": f"Proposal {new_status.lower()} successfully",
            "status": 1
        }, 200
