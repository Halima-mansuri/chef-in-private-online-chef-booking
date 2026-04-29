from flask_mail import Mail, Message
import os

mail = Mail()

def init_mail(app):
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True') == 'True'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')

    # Optional: Debug print to ensure correct values loaded
    print("[MAIL CONFIG] Username:", app.config['MAIL_USERNAME'])
    print("[MAIL CONFIG] Sender:", app.config['MAIL_DEFAULT_SENDER'])
    print("[DEBUG] Mail Password:", repr(app.config['MAIL_PASSWORD']))


    mail.init_app(app)

def send_email(subject, recipient, body):
    try:
        msg = Message(subject=subject, recipients=[recipient], body=body)
        mail.send(msg)
        print(f"Email sent successfully to {recipient}")
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
