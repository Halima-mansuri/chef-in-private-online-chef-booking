from flask import request, jsonify
from flask_restful import Resource
from datetime import datetime, timedelta
from sqlalchemy import func, extract
from main.database.models import User, Chef, BookingRequest, Proposal, Payment
from main.common.jwt_utils import token_required
from main.database.models import RoleEnum
from main.extension import db

class AdminDashboardResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        # Total Counts
        total_users = User.query.count()
        total_chefs = Chef.query.count()
        total_events = BookingRequest.query.count()
        total_bookings = Proposal.query.filter_by(status="Accepted").count()

        # Revenue and Payments
        total_revenue = db.session.query(func.coalesce(func.sum(Payment.amount), 0)).filter_by(payment_status="Completed").scalar()
        total_successful_payments = Payment.query.filter_by(payment_status="Completed").count()
        total_failed_payments = Payment.query.filter_by(payment_status="Failed").count()

        # Proposal Stats
        total_proposals = Proposal.query.count()
        pending_proposals = Proposal.query.filter_by(status="Pending").count()
        completed_proposals = Proposal.query.filter(Proposal.status.in_(["Accepted", "Rejected"])).count()

        # Monthly Trends (Last 6 months)
        now = datetime.utcnow()
        monthly_data = []
        for i in range(6):
            month = now.month - i
            year = now.year
            if month <= 0:
                month += 12
                year -= 1
            month_requests = BookingRequest.query.filter(
                extract('month', BookingRequest.created_at) == month,
                extract('year', BookingRequest.created_at) == year
            ).count()
            month_proposals = Proposal.query.filter(
                extract('month', Proposal.sent_at) == month,
                extract('year', Proposal.sent_at) == year
            ).count()
            monthly_data.append({
                "month": f"{year}-{month:02}",
                "requests": month_requests,
                "proposals": month_proposals
            })

        # Weekly Trends (Last 4 weeks)
        weekly_data = []
        for i in range(4):
            start = now - timedelta(days=(i+1)*7)
            end = now - timedelta(days=i*7)
            week_requests = BookingRequest.query.filter(
                BookingRequest.created_at >= start,
                BookingRequest.created_at < end
            ).count()
            week_proposals = Proposal.query.filter(
                Proposal.sent_at >= start,
                Proposal.sent_at < end
            ).count()
            weekly_data.append({
                "week": f"{start.date()} to {end.date()}",
                "requests": week_requests,
                "proposals": week_proposals
            })

        dashboard_data = {
            "total_users": total_users,
            "total_chefs": total_chefs,
            "total_events": total_events,
            "total_revenue": total_revenue,
            "total_bookings": total_bookings,
            "successful_payments": total_successful_payments,
            "failed_payments": total_failed_payments,
            "pending_proposals": pending_proposals,
            "completed_proposals": completed_proposals,
            "monthly_trends": list(reversed(monthly_data)),
            "weekly_trends": list(reversed(weekly_data))
        }

        return {"code": 200, "data": dashboard_data, "status": 1}, 200
