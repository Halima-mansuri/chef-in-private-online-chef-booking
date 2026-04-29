from flask_restful import Api
from main.v1.admin.auth.auth_resource import AdminRegistrationResource, AdminLoginResource, AdminProfileResource, AdminLogoutResource
from main.v1.chef.auth.auth_resource import ChefRegistrationResource, ChefLoginResource, ChefProfileResource, ChefLogoutResource
from main.v1.users.auth.auth_resource import UserRegistrationResource, UserLoginResource, UserProfileResource, UserLogoutResource
from main.v1.admin.dashboard.requests.request_resource import AdminBookingRequestResource, AdminBookingRequestDetailResource
from main.v1.admin.dashboard.proposals.proposal_resource import AdminProposalResource
from main.v1.admin.dashboard.chefs.chef_resource import AdminChefResource, AdminChefDetailResource
from main.v1.admin.dashboard.payments.payment_resource import AdminPaymentResource
from main.v1.admin.dashboard.users.user_resource import AdminUserListResource, AdminUserResource
from main.v1.admin.dashboard.review.review_resource import AdminReviewResource
from main.v1.admin.dashboard.notifications.notification_resource import AdminNotificationResource
from main.v1.users.portal.requests.request_resource import UserBookingRequestResource
from main.v1.users.portal.proposals.proposal_resource import UserProposalResource
from main.v1.users.portal.payments.payment_resource import UserPaymentResource
from main.v1.users.portal.review.review_resource import UserReviewResource
from main.v1.users.portal.notifications.notification_resource import UserNotificationResource
from main.v1.chef.panel.proposals.proposal_resource import ChefProposalsResource
from main.v1.chef.panel.requests.request_resource import ChefBookingsResource
from main.v1.chef.panel.payments.payment_resource import ChefPaymentResource
from main.v1.chef.panel.review.review_resource import ChefReviewResource
from main.v1.chef.panel.notifications.notification_resource import ChefNotificationsResource
from main.v1.chef.panel.stripe.status_resource import StripeOnboardStatusResource
from main.v1.admin.dashboard.dashboard_resource import AdminDashboardResource
from main.common.stripe.webhook_resource import StripeWebhookResource
from main.v1.users.portal.chats.chat_resource import ConciergeChatResource
from main.v1.admin.auth.password_reset import AdminSendOTP, AdminVerifyOTP, AdminResetPassword
from main.v1.chef.auth.password_reset import ChefSendOTP, ChefVerifyOTP, ChefResetPassword
from main.v1.users.auth.password_reset import UserSendOTP, UserVerifyOTP, UserResetPassword

def register_routes(app):

    api = Api(app)

    # **Webhooks for events status**
    api.add_resource(StripeWebhookResource, '/stripe/webhook')

    # **Admin Authentication Routes**
    api.add_resource(AdminRegistrationResource, '/admin/auth/register')
    api.add_resource(AdminLoginResource, '/admin/auth/login')
    api.add_resource(AdminProfileResource, '/admin/auth/profile')
    api.add_resource(AdminLogoutResource, '/admin/auth/logout')

    # Admin Forgot password Routes
    api.add_resource(AdminSendOTP, '/admin/auth/send-otp')
    api.add_resource(AdminVerifyOTP, '/admin/auth/verify-otp')
    api.add_resource(AdminResetPassword, '/admin/auth/reset-password')

    # Admin Dashboard Routes
    api.add_resource(AdminDashboardResource, '/admin/dashboard')

    # Admin Requests Routes
    api.add_resource(AdminBookingRequestResource, '/admin/dashboard/requests')
    api.add_resource(AdminBookingRequestDetailResource, '/admin/dashboard/requests/<int:request_id>')

    # Admin Proposal routes
    api.add_resource(AdminProposalResource, '/admin/dashboard/proposals')

    # Admin Chef Routes
    api.add_resource(AdminChefResource, '/admin/dashboard/chefs')
    api.add_resource(AdminChefDetailResource, '/admin/dashboard/chefs/<int:chef_id>')

    # Admin Users Routes
    api.add_resource(AdminUserListResource, '/admin/dashboard/users')
    api.add_resource(AdminUserResource, '/admin/dashboard/users/<int:target_user_id>')

    # Admin Payment Routes
    api.add_resource(AdminPaymentResource, '/admin/dashboard/payments')
    # api.add_resource(AdminPaymentDetailResource, '/admin/dashboard/payments/<int:payment_id>')

    # Review routes for admin
    api.add_resource(AdminReviewResource, '/admin/dashboard/reviews', '/admin/dashboard/reviews/<int:review_id>')

    # Notification routes for admin
    api.add_resource(AdminNotificationResource, '/admin/dashboard/notifications')

    # **Chef Authentication Routes**
    api.add_resource(ChefRegistrationResource, '/chef/auth/register')
    api.add_resource(ChefLoginResource, '/chef/auth/login')
    api.add_resource(ChefProfileResource, '/chef/auth/profile')
    api.add_resource(ChefLogoutResource, '/chef/auth/logout')

    # Chef Forgot password Routes
    api.add_resource(ChefSendOTP, '/chef/auth/send-otp')
    api.add_resource(ChefVerifyOTP, '/chef/auth/verify-otp')
    api.add_resource(ChefResetPassword, '/chef/auth/reset-password')

    # Chef Proposal Routes
    api.add_resource(ChefProposalsResource, '/chef/panel/proposals')

    # Chef Request Routes
    api.add_resource(ChefBookingsResource, '/chef/panel/requests')

    # Chef Payment Routes
    api.add_resource(ChefPaymentResource, '/chef/panel/payments', '/chef/payments/<int:payment_id>')

    # Chef Review Routes
    api.add_resource(ChefReviewResource, '/chef/panel/reviews')

    # Chef Notification Routes
    api.add_resource(ChefNotificationsResource, '/chef/panel/notifications')
    
    # Chef Onboard Route 
    api.add_resource(StripeOnboardStatusResource, '/chef/panel/stripe/status')


    # **User Authentication Routes**
    api.add_resource(UserRegistrationResource, '/user/auth/register')
    api.add_resource(UserLoginResource, '/user/auth/login')
    api.add_resource(UserProfileResource, '/user/auth/profile')
    api.add_resource(UserLogoutResource, '/user/auth/logout')

    # User Forgot password Routes
    api.add_resource(UserSendOTP, '/user/auth/send-otp')
    api.add_resource(UserVerifyOTP, '/user/auth/verify-otp')
    api.add_resource(UserResetPassword, '/user/auth/reset-password')

    # User Booking Requests
    api.add_resource(UserBookingRequestResource, '/user/portal/requests', '/user/portal/requests/<int:request_id>')

    # User proposal Resource
    api.add_resource(UserProposalResource, '/user/portal/proposals', '/user/portal/proposals/<int:proposal_id>')

    # User payment Resource
    api.add_resource(UserPaymentResource, '/user/portal/payments', '/user/portal/payments/<int:payment_id>')

    # User Review Resource
    api.add_resource(UserReviewResource, '/user/portal/reviews', '/user/portal/reviews/<int:review_id>')
    
    # User Notification Resource
    api.add_resource(UserNotificationResource, '/user/portal/notifications')
   
    # User Notification Resource
    api.add_resource(ConciergeChatResource, '/user/portal/chats')
