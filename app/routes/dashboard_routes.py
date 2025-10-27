# app/routes/dashboard_routes.py

from flask import Blueprint, jsonify
from app.models.project import Project
from app.models.task import Task
from datetime import datetime
from sqlalchemy import func, and_ # <-- IMPORTANT: Ensure and_ is imported

# Assuming these are imported from app.utils.auth_utils
from app.services.auth_utils import requires_role, get_current_user, ADMIN, MANAGER, DEVELOPER 

dashboard_bp = Blueprint('dashboard_bp', __name__)

@dashboard_bp.route('/api/dashboard', methods=['GET'])
@requires_role([ADMIN, MANAGER, DEVELOPER])
def get_dashboard_metrics(current_user):
    # --- 1. Determine the Base Filter (Task Ownership) ---
    if current_user['role'] == DEVELOPER:
        # Developer filter: only show tasks assigned to them
        task_filter_condition = (Task.assigned_to == current_user['id'])
    else:
        # Admin/Manager filter: use a simple True condition (no filter needed)
        task_filter_condition = True 

    # --- 2. Metrics Calculation using Conditional Filtering ---
    
    # Projects count remains global for all users (total projects in the system)
    total_projects = Project.query.count()

    # Total Tasks: Handle the boolean vs. SQLAlchemy expression cleanly
    if task_filter_condition is True:
        # Query all tasks for Admin/Manager
        total_tasks = Task.query.count()
    else:
        # Query only assigned tasks for Developer
        total_tasks = Task.query.filter(task_filter_condition).count()
    
    # Status Counts: Use and_() to combine the dynamic filter with the status check
    # and_() handles the 'True' condition gracefully.
    tasks_todo = Task.query.filter(and_(task_filter_condition, Task.status == 'To Do')).count()
    tasks_inprogress = Task.query.filter(and_(task_filter_condition, Task.status == 'In Progress')).count()
    tasks_done = Task.query.filter(and_(task_filter_condition, Task.status == 'Done')).count()

    # Overdue Tasks: Apply the filter to overdue checks
    overdue_tasks = Task.query.filter(
        and_(
            task_filter_condition, 
            Task.due_date < datetime.utcnow(), 
            Task.status != 'Done'
        )
    ).count()

    return jsonify({
        "total_projects": total_projects,
        "total_tasks": total_tasks,
        "tasks_todo": tasks_todo,
        "tasks_in_progress": tasks_inprogress,
        "tasks_done": tasks_done,
        "overdue_tasks": overdue_tasks
    }), 200

@dashboard_bp.route('/api/projects/progress', methods=['GET'])
@requires_role([ADMIN, MANAGER, DEVELOPER])
def project_progress(current_user):
    # This remains mostly unchanged as progress is usually calculated globally per project
    projects = Project.query.all()
    progress_data = []

    for proj in projects:
        total = Task.query.filter_by(project_id=proj.id).count()
        done = Task.query.filter_by(project_id=proj.id, status='Done').count()
        
        # Calculate completion percentage safely
        percent_complete = (done / total * 100) if total > 0 else 0
        
        progress_data.append({
            'project_id': proj.id,
            'project_name': proj.name,
            'completion_percent': round(percent_complete, 2)
        })
    return jsonify(progress_data), 200