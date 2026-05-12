from . import db
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False) # Added Name
    email = db.Column(db.String(150), unique=True, nullable=False) # Added Email
    password_hash = db.Column(db.String(150), nullable=False)
    
    # OTP Fields for Password Reset
    otp_secret = db.Column(db.String(6), nullable=True)
    
    expenses = db.relationship('Expense', backref='author', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    # Store date as pure date object for easier filtering
    date_posted = db.Column(db.Date, default=datetime.utcnow) 
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)