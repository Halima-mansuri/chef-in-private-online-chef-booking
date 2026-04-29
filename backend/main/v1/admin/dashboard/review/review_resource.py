from flask import request
from flask_restful import Resource
from main.database.models import Review, db, RoleEnum
from main.common.jwt_utils import token_required

class AdminReviewResource(Resource):
    @token_required
    def get(self, user_id, role):
        """Admin can view all user reviews."""
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        reviews = Review.query.all()
        review_list = [{
            "id": review.id,
            "user_id": review.user_id,
            "chef_id": review.chef_id,
            "rating": review.rating,
            "review_text": review.review_text,
            "created_at": review.created_at.isoformat()
        } for review in reviews]
        
        return {"code": 200, "data": review_list, "status": 1}, 200

    @token_required
    def post(self, user_id, role):
        """Admin can respond to a review."""
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403
        
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        review_id = data.get("review_id")
        response_text = data.get("response_text")
        
        if not review_id or not response_text:
            return {"code": 400, "message": "Review ID and response text are required", "status": 0}, 400
        
        review = Review.query.get(review_id)
        if not review:
            return {"code": 404, "message": "Review not found", "status": 0}, 404
        
        review.admin_response = response_text
        db.session.commit()
        
        return {"code": 200, "message": "Response added successfully", "status": 1}, 200

    @token_required
    def delete(self, user_id, role):
        """Admin can delete inappropriate reviews."""
        if role != RoleEnum.ADMIN.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403
        
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        review_id = data.get("review_id")
        
        if not review_id:
            return {"code": 400, "message": "Review ID is required", "status": 0}, 400
        
        review = Review.query.get(review_id)
        if not review:
            return {"code": 404, "message": "Review not found", "status": 0}, 404
        
        db.session.delete(review)
        db.session.commit()
        
        return {"code": 200, "message": "Review deleted successfully", "status": 1}, 200
