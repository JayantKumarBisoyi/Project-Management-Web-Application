from flask import Blueprint, request, jsonify
from app import db
from app.models.comment import Comment
from app.models.task import Task
from app.models.user import User

comment_bp = Blueprint('comment_bp', __name__)

@comment_bp.route("/comments", methods=["POST"])
def create_comment():
    data = request.get_json()
    # Validation: Task and user must exist!
    if not Task.query.get(data.get("task_id")):
        return jsonify({"error": "Task does not exist"}), 400
    if not User.query.get(data.get("user_id")):
        return jsonify({"error": "User does not exist"}), 400

    new_comment = Comment(
        message=data.get("message"),
        task_id=data.get("task_id"),
        user_id=data.get("user_id")
    )
    db.session.add(new_comment)
    db.session.commit()
    return jsonify({"message": "Comment created successfully"}), 201

@comment_bp.route("/comments", methods=["GET"])
def get_comments():
    comments = Comment.query.all()
    comment_list = [{
        "id": c.id,
        "message": c.message,
        "timestamp": str(c.timestamp),
        "task_id": c.task_id,
        "user_id": c.user_id
    } for c in comments]
    return jsonify(comment_list)
