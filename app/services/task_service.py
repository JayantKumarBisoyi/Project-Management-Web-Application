# app/services/task_service.py

from app import db
from app.models.task import Task # Ensure this model is defined
from app.services.auth_utils import ADMIN, MANAGER, DEVELOPER

# --- Task Retrieval Logic ---
def get_tasks_for_user(current_user):
    """Retrieves tasks based on the user's role (Step 3)."""
    
    # 1. Admins and Managers see ALL tasks
    if current_user['role'] in [ADMIN, MANAGER]:
        return db.session.query(Task).all()
        
    # 2. Developers only see tasks assigned to them
    if current_user['role'] == DEVELOPER:
        return db.session.query(Task).filter(Task.assigned_to == current_user['id']).all()
        
    return []

# --- Task Status Update Logic ---
def update_task_status(task_id, new_status, current_user):
    """Handles status update with ownership check (Step 3)."""
    
    task = db.session.query(Task).get(task_id)

    if not task:
        return False, "Task not found"
        
    # 1. Admin/Manager can update ANY task
    if current_user['role'] in [ADMIN, MANAGER]:
        task.status = new_status
        db.session.commit()
        return True, "Status updated successfully"

    # 2. Developer check: MUST be the assigned user
    if current_user['role'] == DEVELOPER:
        if task.assigned_to == current_user['id']:
            task.status = new_status
            db.session.commit()
            return True, "Status updated successfully"
        else:
            # 403 Forbidden scenario for the backend
            return False, "Permission Denied: You can only update your assigned tasks"
            
    return False, "Unauthorized role"