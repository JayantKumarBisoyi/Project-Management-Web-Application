from functools import wraps
from flask import request, jsonify

# --- User Roles Defined ---
ADMIN = 'Admin'
MANAGER = 'Manager'
DEVELOPER = 'Developer'

def requires_role(allowed_roles):
    """Decorator to check if the current user has one of the required roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            current_user = get_current_user() # You must implement this function
            if not current_user:
                return jsonify({"message": "Authentication required"}), 401
            if current_user['role'] not in allowed_roles:
                return jsonify({"message": "Permission Denied"}), 403
            # Pass current_user as the FIRST argument to the view!
            return f(current_user, *args, **kwargs)
        return decorated_function
    return decorator

def get_current_user():
    """
    Placeholder: Reads JWT token from header and extracts user info (ID, Role).
    You must implement the actual logic to get the logged-in user dictionary.
    """
    # Example: Look up user in database based on token
    # For now, return a placeholder user dictionary (use 'role' key from DB)
    return {'id': 1, 'role': ADMIN, 'email': 'admin@example.com'}
