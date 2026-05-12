import os

class Config:
    SECRET_KEY = 'your-secret-key-change-this'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///expenses.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Email Settings (For Gmail)
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    
    # FIXED: We removed 'os.environ.get' and just used the text directly
    MAIL_USERNAME = 'pandarashmirani949@gmail.com' 
    MAIL_PASSWORD = 'jmqg bkwf osmb myzu'  # Make sure there are no extra spaces at the start/end