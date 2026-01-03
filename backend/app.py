from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import os
import jwt
from datetime import datetime, timedelta
from collections import defaultdict

from database import add_user, get_user_by_email, verify_user, add_verification_code, get_verification_code, add_task, get_tasks_by_user, complete_task, delete_task
from utils import hash_password, verify_password, generate_code, send_verification_email, verify_token, validate_email, validate_password, sanitize_input, validate_name, validate_age, validate_dob

load_dotenv()

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default_secret_key_change_this')

# Rate limiting
login_attempts = defaultdict(list)
RATE_LIMIT = 5
RATE_WINDOW = timedelta(minutes=1)

def check_rate_limit(ip):
    now = datetime.now()
    attempts = [t for t in login_attempts[ip] if now - t < RATE_WINDOW]
    login_attempts[ip] = attempts
    if len(attempts) >= RATE_LIMIT:
        return False
    login_attempts[ip].append(now)
    return True

# ==================== API ROUTES ====================

@app.route('/api/')
def home():
    return jsonify({"message": "Welcome to To-Do App Backend"})

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    age = data.get('age')
    dob = data.get('dob')
    
    if not all([email, password, name, age, dob]):
        return jsonify({"error": "All fields required"}), 400
    
    email = sanitize_input(email, 100)
    name = sanitize_input(name, 100)
    dob = sanitize_input(dob, 10)
    
    if not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400
    
    if not validate_password(password):
        return jsonify({"error": "Password must be at least 8 characters with letters and numbers"}), 400
    
    if not validate_name(name):
        return jsonify({"error": "Invalid name (letters and spaces only, min 2 chars)"}), 400
    
    if not validate_age(age):
        return jsonify({"error": "Invalid age (1-120)"}), 400
    
    if not validate_dob(dob):
        return jsonify({"error": "Invalid DOB (YYYY-MM-DD, past date)"}), 400
    
    hashed = hash_password(password)
    user_id = add_user(email, hashed, name, int(age), dob)
    if not user_id:
        return jsonify({"error": "Email already exists"}), 409
    
    code = generate_code()
    add_verification_code(email, code)
    if send_verification_email(email, code):
        return jsonify({"message": "Signup successful. Check email for verification code."}), 201
    else:
        return jsonify({"error": "Failed to send email"}), 500

@app.route('/api/verify', methods=['POST'])
def verify():
    data = request.json
    email = data.get('email')
    code = data.get('code')
    
    if not email or not code:
        return jsonify({"error": "Email and code required"}), 400
    
    email = sanitize_input(email, 100)
    code = sanitize_input(code, 6)
    if not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400
    
    code_row = get_verification_code(email)
    if not code_row or code_row['code'] != code:
        return jsonify({"error": "Invalid code"}), 401
    
    if datetime.now() > datetime.fromisoformat(code_row['expiry']):
        return jsonify({"error": "Code expired"}), 401
    
    verify_user(email)
    return jsonify({"message": "Email verified. You can now login."}), 200

@app.route('/api/login', methods=['POST'])
def login():
    ip = request.remote_addr
    if not check_rate_limit(ip):
        return jsonify({"error": "Too many login attempts. Try again later."}), 429
    
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400
    
    email = sanitize_input(email, 100)
    if not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400
    
    user = get_user_by_email(email)
    if not user or not verify_password(user['password'], password):
        return jsonify({"error": "Invalid credentials"}), 401
    
    if not user['verified']:
        return jsonify({"error": "Email not verified"}), 401
    
    token = jwt.encode({
        'user_id': user['id'],
        'exp': datetime.utcnow() + timedelta(hours=1)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({"token": token}), 200

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "Token required"}), 401
    
    user_id = verify_token(token, app.config['SECRET_KEY'])
    if not user_id:
        return jsonify({"error": "Invalid or expired token"}), 401
    
    tasks = get_tasks_by_user(user_id)
    return jsonify({"tasks": tasks}), 200

@app.route('/api/tasks', methods=['POST'])
def add_new_task():
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "Token required"}), 401
    
    user_id = verify_token(token, app.config['SECRET_KEY'])
    if not user_id:
        return jsonify({"error": "Invalid or expired token"}), 401
    
    data = request.json
    description = data.get('description')
    priority = data.get('priority')
    task_type = data.get('type')
    
    if not description or not priority or not task_type:
        return jsonify({"error": "Description, priority, and type required"}), 400
    
    description = sanitize_input(description, 200)
    if not description:
        return jsonify({"error": "Invalid description"}), 400
    
    if priority not in ['High', 'Medium', 'Low']:
        return jsonify({"error": "Invalid priority"}), 400
    
    if task_type not in ['Shopping', 'Education', 'Sports', 'Personal']:
        return jsonify({"error": "Invalid type"}), 400
    
    task_id = add_task(user_id, description, priority, task_type)
    return jsonify({"message": "Task added", "task_id": task_id}), 201

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def complete(task_id):
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "Token required"}), 401
    
    user_id = verify_token(token, app.config['SECRET_KEY'])
    if not user_id:
        return jsonify({"error": "Invalid or expired token"}), 401
    
    updated = complete_task(task_id, user_id)
    if not updated:
        return jsonify({"error": "Task not found or not yours"}), 404
    
    return jsonify({"message": "Task completed"}), 200

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete(task_id):
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "Token required"}), 401
    
    user_id = verify_token(token, app.config['SECRET_KEY'])
    if not user_id:
        return jsonify({"error": "Invalid or expired token"}), 401
    
    deleted = delete_task(task_id, user_id)
    if not deleted:
        return jsonify({"error": "Task not found or not yours"}), 404
    
    return jsonify({"message": "Task deleted"}), 200

# ==================== SERVE FRONTEND ====================

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
    if path != "" and os.path.exists(os.path.join(frontend_dir, path)):
        return send_from_directory(frontend_dir, path)
    else:
        return send_from_directory(frontend_dir, 'index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)