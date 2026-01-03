import random
import smtplib
from email.mime.text import MIMEText
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import jwt
import re

# Hash password
def hash_password(password):
    return generate_password_hash(password)

# Check password
def verify_password(stored_hash, password):
    return check_password_hash(stored_hash, password)

# Generate 6-digit code
def generate_code():
    return str(random.randint(100000, 999999))

# Send email via Gmail SMTP
def send_verification_email(email, code):
    sender = os.getenv('EMAIL_SENDER')
    password = os.getenv('EMAIL_PASSWORD')
    
    msg = MIMEText(f'Your verification code is: {code}. It expires in 10 minutes.')
    msg['Subject'] = 'To-Do App Verification'
    msg['From'] = sender
    msg['To'] = email
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender, password)
        server.sendmail(sender, email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Email error: {e}")  # For debugging
        return False

# Verify JWT token and return user_id
def verify_token(token, secret_key):
    try:
        data = jwt.decode(token, secret_key, algorithms=['HS256'])
        return data['user_id']
    except jwt.ExpiredSignatureError:
        return None  # Expired
    except jwt.InvalidTokenError:
        return None  # Invalid

# Validate email format
def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

# Validate password (min 8 chars, at least one number and letter)
def validate_password(password):
    if len(password) < 8:
        return False
    if not re.search(r'[A-Za-z]', password) or not re.search(r'\d', password):
        return False
    return True

# Sanitize input (trim and limit length)
def sanitize_input(text, max_length=200):
    text = text.strip()
    return text[:max_length]

# Validate name (letters and spaces, min 2 chars)
def validate_name(name):
    if len(name) < 2:
        return False
    return re.match(r'^[A-Za-z\s]+$', name) is not None

# Validate age (integer between 1 and 120)
def validate_age(age):
    try:
        age = int(age)
        return 1 <= age <= 120
    except ValueError:
        return False

# Validate DOB (YYYY-MM-DD format, past date)
def validate_dob(dob):
    try:
        dob_date = datetime.strptime(dob, '%Y-%m-%d')
        return dob_date < datetime.now()
    except ValueError:
        return False