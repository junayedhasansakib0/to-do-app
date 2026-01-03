# Premium To-Do App (2026 Edition)

A beautiful, modern, full-stack To-Do application with email verification, built with pure Vanilla tech stack.

## Features

- Sign Up with Name, Age, DOB & Email Verification (Gmail SMTP)
- Secure Login with JWT authentication
- Add, Complete, Delete tasks
- Task categories: Priority (High/Medium/Low) & Type (Shopping/Education/Sports/Personal)
- Auto Day/Night mode based on local time
- Premium glassmorphism UI with smooth animations
- Floating current time widget
- Fully responsive (mobile-first)
- Priority-based color coding

## Tech Stack

- **Frontend**: HTML, CSS (modern glassmorphism), Vanilla JavaScript
- **Backend**: Python Flask
- **Database**: SQLite
- **Auth**: JWT + Password Hashing
- **Email**: Gmail SMTP

## Quick Start (Windows)

1. Clone or download the project
2. Make sure Python 3.8+ is installed
3. Double-click `run_app.bat`

   - It will automatically:
     - Create virtual environment
     - Install dependencies
     - Start backend server
     - Open app in browser

4. Open http://127.0.0.1:5000/

## Manual Setup

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Run server
python backend/app.py
```

Then visit: **`http://127.0.0.1:5000/`**

## Environment Variables (.env in backend/)

```
SECRET_KEY=your_strong_secret_key_here
EMAIL_SENDER=yourgmail@gmail.com
EMAIL_PASSWORD=your_app_password_here
```

## 📄 License

Free to use and modify! Built for learning and fun. 🎉

**Happy Coding! 🚀**
