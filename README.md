# Chef in Private - Online Chef Booking Platform

A comprehensive chef booking marketplace that connects users with private chefs for events, featuring multi-role authentication, secure payments, and real-time notifications.

## Features

### For Users
- Browse and book private chefs for events
- View chef profiles with specialties and ratings
- Manage booking requests and proposals
- Secure online payments
- Review and rating system
- Concierge chat support

### For Chefs
- Create professional chef profiles
- Receive and respond to booking requests
- Submit custom proposals with pricing
- Track earnings and payments
- Manage reviews and ratings
- Stripe Connect integration for payouts

### For Admins
- Complete platform oversight
- User and chef management
- Payment monitoring
- Review moderation
- Concierge chat system
- Analytics dashboard

## Technology Stack

### Backend
- **Framework**: Flask 3.1.0 with Flask-RESTful
- **Database**: SQLAlchemy 2.0.38 with MySQL
- **Authentication**: Flask-JWT-Extended + Flask-Bcrypt
- **Migrations**: Flask-Migrate with Alembic
- **CORS**: flask-cors

### Payment & Communication
- **Payment**: Stripe SDK, PayPal SDK
- **Email**: Flask-Mail with SendGrid
- **SMS**: Twilio
- **File Upload**: Werkzeug secure file handling

### Security
- JWT token-based authentication
- Bcrypt password hashing
- OTP-based password reset
- CORS configuration
- Input validation and sanitization

## Project Structure

```
backend/
|
|-- app.py                 # Application entry point
|-- main/                  # Main application package
|   |-- __init__.py        # Flask app factory
|   |-- config/            # Configuration management
|   |   |-- config.py      # Database and app config
|   |   |-- routes.py      # API route registration
|   |-- database/          # Database models
|   |   |-- models.py      # All database models
|   |-- extension/         # Flask extensions setup
|   |   |-- __init__.py    # Extensions initialization
|   |   |-- mail.py        # Email configuration
|   |-- common/            # Shared utilities
|   |   |-- jwt_utils.py   # JWT token utilities
|   |   |-- stripe/        # Stripe webhook handlers
|   |-- v1/                # API v1 endpoints
|       |-- admin/         # Admin functionality
|       |-- chef/          # Chef functionality
|       |-- users/         # User functionality
|
|-- migrations/            # Database migration files
|-- requirements.txt       # Python dependencies
|-- .env                   # Environment variables
```

## Database Models

### Core Entities
- **User**: Customer profiles and booking management
- **Chef**: Service provider profiles and earnings
- **Admin**: Platform administration
- **BookingRequest**: Event details and requirements
- **Proposal**: Chef responses with pricing
- **Payment**: Transaction records and split payments
- **Review**: Rating system with responses
- **ChatMessage**: Concierge service communication
- **Notification**: Role-based notifications

## API Endpoints

### Authentication
- `POST /admin/auth/register` - Admin registration
- `POST /chef/auth/register` - Chef registration
- `POST /user/auth/register` - User registration
- `POST /{role}/auth/login` - Role-based login
- `POST /{role}/auth/logout` - Logout

### Booking Workflow
- `POST /user/portal/requests` - Create booking request
- `GET /chef/panel/requests` - View available requests
- `POST /chef/panel/proposals` - Submit proposal
- `GET /user/portal/proposals` - View received proposals

### Payments
- `POST /user/portal/payments` - Process payment
- `GET /chef/panel/payments` - View chef earnings
- `POST /stripe/webhook` - Stripe webhook handler

### Additional Features
- Review system endpoints
- Notification system
- Concierge chat
- Password reset with OTP

## Installation

### Prerequisites
- Python 3.8+
- MySQL 5.7+
- Stripe account (for payments)
- SendGrid account (for emails)
- Twilio account (for SMS)

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd chef_in_private_1/backend
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Environment configuration**
Create `.env` file with:
```env
SECRET_KEY=your_secret_key
DATABASE_URL=mysql://username:password@localhost/chef_private
STRIPE_SECRET_KEY=your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=your_stripe_publishable_key
SENDGRID_API_KEY=your_sendgrid_key
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
```

5. **Database setup**
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

6. **Run the application**
```bash
python app.py
```

The application will start on `http://localhost:5000`

## API Usage Examples

### User Registration
```bash
curl -X POST http://localhost:5000/user/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "full_name": "John Doe",
    "phone": "+1234567890"
  }'
```

### Create Booking Request
```bash
curl -X POST http://localhost:5000/user/portal/requests \
  -H "Authorization: Bearer <jwt_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "Birthday Party",
    "location": "New York, NY",
    "event_date": "2024-06-15T19:00:00",
    "guests": 25,
    "cuisine_preferences": "Italian, Mexican"
  }'
```

## Payment Flow

1. User accepts chef proposal
2. Payment processed through Stripe
3. Platform fee automatically deducted
4. Remaining amount transferred to chef's Stripe account
5. Webhook updates payment status in database

## Security Features

- JWT-based authentication with expiration
- Role-based access control (RBAC)
- Password hashing with Bcrypt
- OTP-based password reset
- Input validation and sanitization
- CORS protection
- Secure file upload handling

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Contact

For questions or support, please contact me.

---

**Note**: This is a backend-only API. Frontend implementation is required for a complete user interface.
