import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-prod')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None
    PERMANENT_SESSION_LIFETIME = timedelta(hours=10)

    OTP_ENABLED = True
    OTP_EXPIRY_MINUTES = 5
    OTP_MAX_ATTEMPTS = 5

    HOTEL_NAME = 'Disha Mozhina Hotel'
    HOTEL_ADDRESS = 'Main Road, Chennai'
    HOTEL_PHONE = '8695301309'
    HOTEL_GSTIN = '33ABCDE1234F1Z5'
    TAX_PERCENT = 5.0