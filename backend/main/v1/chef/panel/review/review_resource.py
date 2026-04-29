from flask import request
from flask_restful import Resource
from main.database.models import Review, Chef, db, RoleEnum
from main.common.jwt_utils import token_required
from datetime import datetime

class ChefReviewResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        reviews = Review.query.filter_by(chef_id=user_id).order_by(Review.created_at.desc()).all()

        review_list = []
        for review in reviews:
            review_list.append({
                "id": review.id,
                "user_id": review.user_id,
                "chef_id": review.chef_id,
                "rating": review.rating,
                "review_text": review.review_text,
                "admin_response": review.admin_response,
                "chef_response": review.chef_response,  
                "created_at": review.created_at.isoformat()
            })

        return {
            "code": 200,
            "message": "Reviews retrieved successfully",
            "status": 1,
            "data": review_list
        }, 200

    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        if request.content_type.startswith("multipart/form-data"):
            data = request.form
        else:
            data = request.get_json() or {}

        review_id = data.get("review_id")
        response_text = data.get("response")

        if not review_id or not response_text:
            return {"code": 400, "message": "Review ID and response are required", "status": 0}, 400

        review = Review.query.filter_by(id=review_id, chef_id=user_id).first()
        if not review:
            return {"code": 404, "message": "Review not found", "status": 0}, 404

        review.chef_response = response_text
        db.session.commit()

        return {
            "code": 200,
            "message": "Chef response added to review successfully",
            "status": 1,
            "data": {
                "review_id": review.id,
                "chef_response": review.chef_response,
                "updated_at": datetime.utcnow().isoformat()
            }
        }, 200
