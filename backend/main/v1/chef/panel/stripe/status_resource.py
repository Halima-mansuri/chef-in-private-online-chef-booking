from flask_restful import Resource
from main.database.models import Chef, RoleEnum
from main.common.jwt_utils import token_required
from main.extension import db
import stripe
import os
from dotenv import load_dotenv
load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

class StripeOnboardStatusResource(Resource):
    @token_required
    def get(self, user_id, role):
        if role != RoleEnum.CHEF.value:
            return {"status": False, "message": "Unauthorized access"}, 403

        chef = Chef.query.get(user_id)
        if not chef or not chef.stripe_account_id:
            return {"status": False, "message": "Chef or Stripe account not found."}, 404

        try:
            account = stripe.Account.retrieve(chef.stripe_account_id)

            # Status checks
            is_enabled = account["charges_enabled"] and account["details_submitted"]
            return {
                "status": True,
                "message": "Stripe onboarding status retrieved.",
                "onboarding_complete": is_enabled,
                "charges_enabled": account["charges_enabled"],
                "payouts_enabled": account["payouts_enabled"],
                "details_submitted": account["details_submitted"]
            }, 200

        except stripe.error.StripeError as e:
            return {"status": False, "message": str(e.user_message or str(e))}, 500
        except Exception as e:
            return {"status": False, "message": str(e)}, 500
