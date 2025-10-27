from flask import Blueprint, request, jsonify
from app import db
from app.models.user import User
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route("/test", methods=["GET"])
def test_route():
    return jsonify({"message": "Auth route connected successfully!"})


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not all([data.get('name'), data.get('email'), data.get('password'), data.get('role')]):
        return jsonify({"error": "Missing required fields"}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"error": "Email already registered"}), 409

    hashed_password = generate_password_hash(data['password'])
    user = User(name=data['name'], email=data['email'], password=hashed_password, role=data['role'])
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "User registered successfully"}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({"error": "Invalid credentials"}), 401

    access_token = create_access_token(identity=user.id)
    return jsonify({"access_token": access_token, "user": {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    }})
