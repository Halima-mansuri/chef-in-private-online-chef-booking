import datetime
from flask import request
from flask_restful import Resource
from main.database.models import db, Review, Chef, RoleEnum
from main.common.jwt_utils import token_required


class UserReviewResource(Resource):

    @token_required
    def post(self, user_id, role):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        data = request.form if request.content_type.startswith('multipart/form-data') else request.get_json() or {}

        chef_id = data.get("chef_id")
        rating = data.get("rating")
        review_text = data.get("review_text")

        if not chef_id or not rating:
            return {"code": 400, "message": "chef_id and rating are required", "status": 0}, 400

        try:
            chef_id = int(chef_id)
            rating = float(rating)
            if not (0 <= rating <= 5):
                raise ValueError("Rating must be between 0 and 5")
        except ValueError as e:
            return {"code": 400, "message": str(e), "status": 0}, 400

        chef = Chef.query.get(chef_id)
        if not chef:
            return {"code": 404, "message": "Chef not found", "status": 0}, 404

        new_review = Review(
            user_id=user_id,
            chef_id=chef_id,
            rating=rating,
            review_text=review_text,
            created_at=datetime.datetime.utcnow()
        )

        db.session.add(new_review)
        db.session.commit()

        return {
            "code": 201,
            "message": "Review submitted successfully",
            "status": 1,
            "data": {
                "review_id": new_review.id,
                "chef_id": new_review.chef_id,
                "rating": new_review.rating,
                "review_text": new_review.review_text,
                "admin_response": new_review.admin_response,
                "created_at": new_review.created_at.isoformat()
            }
        }, 201

    @token_required
    def get(self, user_id, role, review_id=None):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        if review_id:
            review = Review.query.get(review_id)
            if not review or review.user_id != user_id:
                return {"code": 404, "message": "Review not found", "status": 0}, 404

            return {
                "code": 200,
                "message": "Review retrieved successfully",
                "status": 1,
                "data": {
                    "review_id": review.id,
                    "chef_id": review.chef_id,
                    "chef_name": review.chef.full_name if review.chef else None,
                    "rating": review.rating,
                    "review_text": review.review_text,
                    "admin_response": review.admin_response,
                    "created_at": review.created_at.isoformat()
                }
            }, 200

        user_reviews = Review.query.filter_by(user_id=user_id).order_by(Review.created_at.desc()).all()

        if not user_reviews:
            return {"code": 404, "message": "No reviews found", "status": 0}, 404

        review_data = [{
            "review_id": r.id,
            "chef_id": r.chef_id,
            "chef_name": r.chef.full_name if r.chef else None,
            "rating": r.rating,
            "review_text": r.review_text,
            "admin_response": r.admin_response,
            "created_at": r.created_at.isoformat()
        } for r in user_reviews]

        return {
            "code": 200,
            "message": "User reviews retrieved successfully",
            "status": 1,
            "data": review_data
        }, 200

    @token_required
    def put(self, user_id, role, review_id):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        review = Review.query.get(review_id)
        if not review or review.user_id != user_id:
            return {"code": 404, "message": "Review not found", "status": 0}, 404

        data = request.get_json() or {}
        rating = data.get("rating")
        review_text = data.get("review_text")

        if rating is not None:
            try:
                rating = float(rating)
                if not (0 <= rating <= 5):
                    raise ValueError("Rating must be between 0 and 5")
                review.rating = rating
            except ValueError as e:
                return {"code": 400, "message": str(e), "status": 0}, 400

        if review_text is not None:
            review.review_text = review_text

        db.session.commit()

        return {
            "code": 200,
            "message": "Review updated successfully",
            "status": 1,
            "data": {
                "review_id": review.id,
                "rating": review.rating,
                "review_text": review.review_text,
                "admin_response": review.admin_response,
                "updated_at": datetime.datetime.utcnow().isoformat()
            }
        }, 200

    @token_required
    def delete(self, user_id, role, review_id):
        if role != RoleEnum.USER.value:
            return {"code": 403, "message": "Unauthorized access", "status": 0}, 403

        review = Review.query.get(review_id)
        if not review or review.user_id != user_id:
            return {"code": 404, "message": "Review not found", "status": 0}, 404

        db.session.delete(review)
        db.session.commit()

        return {"code": 200, "message": "Review deleted successfully", "status": 1}, 200
