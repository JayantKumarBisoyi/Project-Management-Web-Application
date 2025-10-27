# Project Management Web Application

## Overview
A simple project management web app built using **Flask (Python)** for backend and **HTML + Bootstrap + JavaScript** for the frontend.  
It allows adding and managing projects, tasks, and comments.

---

## Features
- Add and view Projects.
- Add and view Tasks for projects.
- Add and view Comments for tasks.
- MySQL database for persistent storage.
- RESTful Flask APIs integrated with frontend forms.

---

## Tech Stack
**Backend:** Python Flask  
**Frontend:** HTML, Bootstrap 5, JavaScript (Fetch API)  
**Database:** MySQL  
**ORM:** SQLAlchemy  

---

## Run Instructions

### 1. Install dependencies
pip install flask flask-sqlalchemy flask-jwt-extended flask-cors mysql-connector-python


### 2. Configure Database
Edit `config/config.py`:
SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:<your_password>@localhost/project_management'


### 3. Run the app
python run.py


### 4. Visit in browser
- Home Page: http://127.0.0.1:5000/
- Projects: http://127.0.0.1:5000/projects/view
- Tasks: http://127.0.0.1:5000/tasks/view
- Comments: http://127.0.0.1:5000/comments/view

---

## API Endpoints

| Endpoint | Method | Description |
|-----------|---------|-------------|
| `/api/projects` | GET | List all projects |
| `/api/projects` | POST | Add new project |
| `/api/tasks` | GET | List all tasks |
| `/api/tasks` | POST | Add new task |
| `/api/comments` | GET | List all comments |
| `/api/comments` | POST | Add new comment |

---

## Sample Payloads

### Project
{
"name": "Website Redesign",
"description": "Modern UI update",
"deadline": "2025-12-15"
}

### Task
{
"title": "Create Homepage",
"description": "Design and develop homepage layout",
"due_date": "2025-10-31",
"project_id": 1,
"assigned_to": 1
}


### Comment
{
"message": "Homepage draft ready for review",
"task_id": 4,
"user_id": 1
}

---

## Expected Output
- Fully responsive UI to view and add Projects, Tasks, and Comments.
- All data saved in MySQL database and visible immediately after submission.

---


### improvement possible in this project we can make role based dashboard 
 Include Role in JWT After Login
Make sure your login route attaches the user role to the JWT token:
Create Role-Based Decorator for Flask Routes
## 
from flask_jwt_extended import jwt_required, get_jwt
from functools import wraps
from flask import jsonify

def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            if claims.get('role') not in roles:
                return jsonify({"msg": "You don't have permission"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
##

## Protect Routes Based on Role
###
@project_bp.route('/projects/admin')
@role_required('Admin')
def admin_projects():
    # code to return projects for admins only
    pass

@task_bp.route('/tasks/manager')
@role_required('Admin', 'Manager')
def manager_tasks():
    # accessible to admin and managers
    pass

@task_bp.route('/tasks/developer')
@role_required('Developer')
def developer_tasks():
    # developers see only their assigned tasks
    pass
##
## Frontend Role-Based Page Rendering
   ## After user logs in and receives JWT token, decode it in frontend to get user role:
##
const token = localStorage.getItem('access_token');
const payload = JSON.parse(atob(token.split('.')[1]));
const role = payload.role;

// Show/hide UI elements based on role
if (role !== 'Admin') {
  document.querySelectorAll('.admin-only').forEach(el => el.style.display = 'none');
}
if (role !== 'Manager') {
  document.querySelectorAll('.manager-only').forEach(el => el.style.display = 'none');
}
##


## Author
Developed by Jayant Kumar Bisoyi  
contact mob--7381837921
email--jayantkumarbisoyi8@gmail.com
For  Assignment Submission