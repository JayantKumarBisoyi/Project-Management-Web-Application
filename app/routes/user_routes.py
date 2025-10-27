# app/routes/user_routes.py

from flask import Blueprint, request, jsonify
from app import db
from app.models.user import User
from werkzeug.security import generate_password_hash
# NEW: Import the role utility
from app.services.auth_utils import requires_role, ADMIN

user_bp = Blueprint('user_bp', __name__)

# Route: Create User (Admin Only)
@user_bp.route("/api/users", methods=["POST"])
@requires_role([ADMIN]) # <--- ADMIN ROLE CHECK
def create_user(current_user): # <--- ACCEPT current_user argument
    data = request.get_json()
    if not data.get("name") or not data.get("email") or not data.get("password") or not data.get("role"):
        return jsonify({"error": "All fields required"}), 400

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already exists"}), 409

    hashed_password = generate_password_hash(data["password"])
    new_user = User(
        name=data["name"],
        email=data["email"],
        password=hashed_password,
        role=data["role"]
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User created successfully"}), 201

# Route: Get All Users (Admin Only)
@user_bp.route("/api/users", methods=["GET"])
@requires_role([ADMIN]) # <--- ADMIN ROLE CHECK
def get_users(current_user): # <--- ACCEPT current_user argument
    users = User.query.all()
    users_data = [{"id": u.id, "name": u.name, "email": u.email, "role": u.role} for u in users]
    return jsonify(users_data)