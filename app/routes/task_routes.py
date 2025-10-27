from flask import Blueprint, request, jsonify
from app import db
from app.models.task import Task
from app.models.project import Project
from app.models.user import User
from app.services import task_service
from app.services.auth_utils import requires_role, get_current_user, ADMIN, MANAGER, DEVELOPER

task_bp = Blueprint('task_bp', __name__)

# --- POST Create Task (Manager/Admin Only) ---
@task_bp.route("/tasks", methods=["POST"])
@requires_role([MANAGER, ADMIN])
def create_task(current_user):
    data = request.get_json()
    required_fields = ["title", "project_id", "assigned_to", "due_date"]
    if not all(k in data for k in required_fields):
        return jsonify({"error": "Missing one or more required task fields"}), 400

    # Validation: Project and user must exist!
    if not Project.query.get(data['project_id']):
        return jsonify({"error": "Project does not exist"}), 400
    if not User.query.get(data['assigned_to']):
        return jsonify({"error": "Assigned user does not exist"}), 400

    new_task = Task(
        title=data.get("title"),
        description=data.get("description"),
        due_date=data.get("due_date"),
        status=data.get("status", "To Do"),
        project_id=data.get("project_id"),
        assigned_to=data.get("assigned_to")
    )
    db.session.add(new_task)
    db.session.commit()
    return jsonify({"message": "Task created successfully", "task_id": new_task.id}), 201

# --- GET Tasks (Filtered by Role) ---
@task_bp.route("/tasks", methods=["GET"])
@requires_role([ADMIN, MANAGER, DEVELOPER])
def get_tasks(current_user):
    tasks = task_service.get_tasks_for_user(current_user)
    task_list = [{
        "id": t.id,
        "title": t.title,
        "description": t.description,
        "due_date": str(t.due_date) if t.due_date else None,
        "status": t.status,
        "project_id": t.project_id,
        "assigned_to": t.assigned_to
    } for t in tasks]
    return jsonify(task_list), 200

# --- PUT Update Task ---
@task_bp.route("/tasks/<int:id>", methods=["PUT"])
@requires_role([ADMIN, MANAGER])
def update_task(id, current_user):
    task = Task.query.get(id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    data = request.get_json()
    task.title = data.get("title", task.title)
    task.description = data.get("description", task.description)
    task.due_date = data.get("due_date", task.due_date)
    task.assigned_to = data.get("assigned_to", task.assigned_to)
    db.session.commit()
    return jsonify({"message": "Task updated successfully (Manager/Admin action)"}), 200

# --- PUT Update Task Status ---
@task_bp.route("/tasks/<int:task_id>/status", methods=["PUT"])
@requires_role([ADMIN, MANAGER, DEVELOPER])
def change_task_status(task_id, current_user):
    new_status = request.json.get('status')
    if new_status not in ["To Do", "In Progress", "Done"]:
        return jsonify({"error": "Invalid status value"}), 400
    success, message = task_service.update_task_status(task_id, new_status, current_user)
    if success:
        return jsonify({"message": message}), 200
    else:
        return jsonify({"error": message}), 403

# --- DELETE Task ---
@task_bp.route("/tasks/<int:id>", methods=["DELETE"])
@requires_role([ADMIN])
def delete_task(id, current_user):
    task = Task.query.get(id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted successfully (Admin action)"}), 200
