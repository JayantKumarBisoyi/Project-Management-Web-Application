# app/routes/project_routes.py

from flask import Blueprint, request, jsonify
from app import db
from app.models.project import Project
from app.models.user import User # <-- Ensure User model is imported
from app.services.auth_utils import requires_role, MANAGER, ADMIN 

project_bp = Blueprint('project_bp', __name__)

# Route 1: Create Project (Manager/Admin Only - Step 1 of Demo)

@project_bp.route("/projects", methods=["POST"])
@requires_role([MANAGER, ADMIN])
def create_project(current_user): 
    try:
        data = request.get_json()
        print("Received data:", data)  # This will show the incoming JSON

        if not data.get("name") or not data.get("deadline"):
            return jsonify({"error": "Name and Deadline are required"}), 400

        new_project = Project(
            name=data.get("name"),
            description=data.get("description"),
            deadline=data.get("deadline"),
            status=data.get("status", "Active")
        )

        member_ids = data.get("team_member_ids", [])
        if member_ids:
            members = User.query.filter(User.id.in_(member_ids)).all()
            new_project.team_members.extend(members)

        db.session.add(new_project)
        db.session.commit()
        return jsonify({"message": "Project created successfully"}), 201
    except Exception as e:
        print("ERROR!", str(e))  # This will show the real error in your terminal
        return jsonify({"error": str(e)}), 500


@project_bp.route("/projects", methods=["GET"])
# NOTE: Restrict this to logged-in users if needed, e.g., @requires_role([ADMIN, MANAGER, DEVELOPER])
def get_projects():
    projects = Project.query.all()
    project_list = [{
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "deadline": str(p.deadline),
        "status": p.status,
        # NEW: Include team members in the response
        "team_members": [{"id": u.id, "name": u.name} for u in p.team_members] 
    } for p in projects]
    return jsonify(project_list)

# Route 3: Update Project (Manager/Admin Only - Step 5 of Demo)
@project_bp.route("/projects/<int:id>", methods=["PUT"])
@requires_role([MANAGER, ADMIN])
def update_project(id, current_user):
    project = Project.query.get(id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
        
    data = request.get_json()
    
    # Update core fields
    project.name = data.get("name", project.name)
    project.description = data.get("description", project.description)
    project.deadline = data.get("deadline", project.deadline)
    project.status = data.get("status", project.status)
    
    # NEW LOGIC: Update team members
    member_ids = data.get("team_member_ids")
    if member_ids is not None:
        # Clear existing members first
        project.team_members = [] 
        
        if member_ids: # If the list is not empty, fetch and add new members
            members = User.query.filter(User.id.in_(member_ids)).all()
            project.team_members.extend(members)

    db.session.commit()
    return jsonify({"message": "Project updated successfully"}), 200

# Route 4: Delete Project (Admin Only - Step 5 of Demo)
@project_bp.route("/projects/<int:id>", methods=["DELETE"])
@requires_role([ADMIN])
def delete_project(id, current_user):
    project = Project.query.get(id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
        
    # NOTE: Your database needs to handle cascading deletes if you delete a project 
    # that still has tasks! If not, this might fail with a Foreign Key error.
    db.session.delete(project)
    db.session.commit()
    return jsonify({"message": "Project deleted successfully (Admin action)"}), 200