import datetime
from flask import request
from flask_restful import Resource
from main.database.models import Proposal, BookingRequest, db, RoleEnum
from main.common.jwt_utils import token_required

class UserProposalResource(Resource):
    @token_required
    def get(self, user_id, role):
        """ View proposals sent to the user for their booking requests. """
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        proposal_id = request.args.get("proposal_id")

        if proposal_id:
            proposal = (
                Proposal.query.join(BookingRequest)
                .filter(Proposal.id == proposal_id, BookingRequest.user_id == user_id)
                .first()
            )

            if not proposal:
                return {"code": 404, "message": "Proposal not found", "status": 0}, 404

            proposal_data = {
                "proposal_id": proposal.id,
                "request_id": proposal.request_id,
                "chef_id": proposal.chef_id,
                "total_price": proposal.total_price,
                "details": proposal.details,
                "sent_at": proposal.sent_at.isoformat(),
                "status": proposal.status
            }
            return {"code": 200, "message": "Proposal retrieved successfully", "status": 1, "data": proposal_data}, 200

        proposals = (
            Proposal.query.join(BookingRequest)
            .filter(BookingRequest.user_id == user_id)
            .all()
        )

        if not proposals:
            return {"code": 404, "message": "No proposals found", "status": 0}, 404

        proposal_data = [
            {
                "proposal_id": p.id,
                "request_id": p.request_id,
                "chef_id": p.chef_id,
                "total_price": p.total_price,
                "details": p.details,
                "sent_at": p.sent_at.isoformat(),
                "status": p.status
            }
            for p in proposals
        ]

        return {
            "code": 200,
            "message": "Proposals retrieved successfully",
            "status": 1,
            "data": proposal_data
        }, 200

    @token_required
    def post(self, user_id, role):
        """ Accept or reject a proposal. """
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        data = request.get_json() or request.form
        proposal_id = data.get("proposal_id")
        action = data.get("action")  # Accept or Reject

        if not proposal_id or action not in ["Accept", "Reject"]:
            return {"code": 400, "message": "Invalid request data", "status": 0}, 400

        proposal = (
            Proposal.query.join(BookingRequest)
            .filter(Proposal.id == proposal_id, BookingRequest.user_id == user_id)
            .first()
        )

        if not proposal:
            return {"code": 404, "message": "Proposal not found", "status": 0}, 404

        proposal.status = "Accepted" if action == "Accept" else "Rejected"
        db.session.commit()

        return {
            "code": 200,
            "message": f"Proposal {action.lower()}ed successfully",
            "status": 1,
            "data": {
                "proposal_id": proposal.id,
                "status": proposal.status
            }
        }, 200
