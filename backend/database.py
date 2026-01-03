import sqlite3
import os
from datetime import datetime, timedelta

# Database file path
DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'todo.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # To return dict-like rows
    return conn

def init_db():
    # Create database and tables if they don't exist
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Users table: id, email, password (hashed), verified, name, age, dob
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            verified BOOLEAN DEFAULT FALSE,
            name TEXT,
            age INTEGER,
            dob DATE
        )
    ''')
    
    # Verification codes: temporary for email verification
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS verification_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            code TEXT NOT NULL,
            expiry DATETIME NOT NULL
        )
    ''')
    
    # Tasks table: id, user_id, description, priority, type, completed
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            description TEXT NOT NULL,
            priority TEXT CHECK(priority IN ('High', 'Medium', 'Low')) NOT NULL,
            type TEXT CHECK(type IN ('Shopping', 'Education', 'Sports', 'Personal')) NOT NULL,
            completed BOOLEAN DEFAULT FALSE,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Add user with additional fields
def add_user(email, hashed_password, name, age, dob):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO users (email, password, verified, name, age, dob) VALUES (?, ?, ?, ?, ?, ?)',
                       (email, hashed_password, False, name, age, dob))
        conn.commit()
        return cursor.lastrowid  # Return user ID
    except sqlite3.IntegrityError:
        return None  # Email already exists
    finally:
        conn.close()

# Get user by email
def get_user_by_email(email):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    return user

# Update user verified
def verify_user(email):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET verified = ? WHERE email = ?', (True, email))
    conn.commit()
    conn.close()

# Add verification code with expiry (10 minutes)
def add_verification_code(email, code):
    expiry = datetime.now() + timedelta(minutes=10)
    conn = get_db_connection()
    cursor = conn.cursor()
    # Delete old codes for this email
    cursor.execute('DELETE FROM verification_codes WHERE email = ?', (email,))
    cursor.execute('INSERT INTO verification_codes (email, code, expiry) VALUES (?, ?, ?)', (email, code, expiry))
    conn.commit()
    conn.close()

# Get verification code
def get_verification_code(email):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM verification_codes WHERE email = ?', (email,))
    code_row = cursor.fetchone()
    conn.close()
    return code_row

# Add task
def add_task(user_id, description, priority, task_type):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO tasks (user_id, description, priority, type, completed) VALUES (?, ?, ?, ?, ?)',
                   (user_id, description, priority, task_type, False))
    conn.commit()
    task_id = cursor.lastrowid
    conn.close()
    return task_id

# Get tasks by user
def get_tasks_by_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE user_id = ?', (user_id,))
    tasks = cursor.fetchall()
    conn.close()
    return [dict(task) for task in tasks]  # Convert to list of dicts

# Complete task
def complete_task(task_id, user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET completed = ? WHERE id = ? AND user_id = ?', (True, task_id, user_id))
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated

# Delete task
def delete_task(task_id, user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks WHERE id = ? AND user_id = ?', (task_id, user_id))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted

# Call this to initialize DB when app starts
if not os.path.exists(os.path.dirname(DB_PATH)):
    os.makedirs(os.path.dirname(DB_PATH))
init_db()