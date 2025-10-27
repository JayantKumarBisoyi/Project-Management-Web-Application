import pytest
import json
from app import create_app, db 
from app.models.user import User 
from app.models.project import Project
from app.models.task import Task
from werkzeug.security import generate_password_hash 

# --- FIXTURE SETUP (Includes the mock_login_as function now) ---
@pytest.fixture
def client():
    # Helper function is now defined here, ensuring proper scope for tests
    def mock_login_as(role, user_id):
        """Mocks the get_current_user logic for testing a specific role."""
        return {'id': user_id, 'role': role}
    
    # 1. Setup App and Database
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all() 
            
            # --- Setup: Create Test Users (IDs 1, 2, 3) ---
            admin = User(id=1, name='Jane Admin', email='admin@test.com', password=generate_password_hash('pass'), role='Admin')
            manager = User(id=2, name='Mark Manager', email='manager@test.com', password=generate_password_hash('pass'), role='Manager')
            developer = User(id=3, name='David Dev', email='dev@test.com', password=generate_password_hash('pass'), role='Developer')
            
            db.session.add_all([admin, manager, developer])
            db.session.commit()

            # --- Setup: Create Test Project and Tasks ---
            proj = Project(id=10, name='Alpha Project', deadline='2026-01-01')
            db.session.add(proj)
            db.session.commit()
            
            # Task 101: Owned by Developer 3 (David Dev)
            db.session.add(Task(id=101, title='My Task', assigned_to=3, project_id=10, status='To Do'))
            # Task 102: Owned by Manager 2 (Mark Manager)
            db.session.add(Task(id=102, title='Other Task', assigned_to=2, project_id=10, status='In Progress'))
            db.session.commit()
            
            yield client
            
            db.drop_all()

# -------------------------------------------------------------
# --- TEST SUITE 1: ROLE-BASED ACCESS CONTROL (RBAC) ---
# -------------------------------------------------------------

def test_manager_can_create_project(client):
    """Tests Step 1: Manager can execute required action."""
    # Mock Manager Login (ID=2)
    # The lambda now correctly uses the function defined in the fixture's scope
    client.application.config['GET_CURRENT_USER'] = lambda: client.application.config['GET_CURRENT_USER'].__globals__['mock_login_as']('Manager', 2) 
    
    response = client.post('/api/projects', 
                           json={"name": "New Project", "deadline": "2026-12-31"})
    assert response.status_code == 201 

def test_developer_cannot_access_user_management(client):
    """Tests Step 5 denial: Developer cannot view Admin resources."""
    # Mock Developer Login (ID=3)
    client.application.config['GET_CURRENT_USER'] = lambda: client.application.config['GET_CURRENT_USER'].__globals__['mock_login_as']('Developer', 3) 
    
    response = client.get('/api/users')
    # Expect 403 Forbidden
    assert response.status_code == 403 

def test_admin_can_delete_task(client):
    """Tests Step 5: Admin can delete any resource (Task 102)."""
    # Mock Admin Login (ID=1)
    client.application.config['GET_CURRENT_USER'] = lambda: client.application.config['GET_CURRENT_USER'].__globals__['mock_login_as']('Admin', 1) 
    
    response = client.delete('/api/tasks/102')
    assert response.status_code == 200
    
# -------------------------------------------------------------
# --- TEST SUITE 2: TASK OWNERSHIP (Developer Logic) ---
# -------------------------------------------------------------

def test_developer_can_view_only_assigned_tasks(client):
    """Tests Step 3 View: Developer only sees tasks assigned to them."""
    # Mock Developer Login (ID=3)
    client.application.config['GET_CURRENT_USER'] = lambda: client.application.config['GET_CURRENT_USER'].__globals__['mock_login_as']('Developer', 3)
    
    response = client.get('/api/tasks')
    data = response.get_json()
    
    assert response.status_code == 200
    # Should only see 1 task (Task 101, assigned_to=3)
    assert len(data) == 1 
    assert data[0]['id'] == 101

def test_developer_can_update_status_on_owned_task(client):
    """Tests Step 3 Update: Developer can update their own task status."""
    # Mock Developer Login (ID=3)
    client.application.config['GET_CURRENT_USER'] = lambda: client.application.config['GET_CURRENT_USER'].__globals__['mock_login_as']('Developer', 3)
    
    # Update Task 101 (owned by ID=3)
    response = client.put('/api/tasks/101/status', json={"status": "Done"})
    assert response.status_code == 200

def test_developer_cannot_update_status_on_unowned_task(client):
    """Tests Step 3 Denial: Developer cannot update unassigned task."""
    # Mock Developer Login (ID=3)
    client.application.config['GET_CURRENT_USER'] = lambda: client.application.config['GET_CURRENT_USER'].__globals__['mock_login_as']('Developer', 3)
    
    # Try updating Task 102 (owned by ID=2)
    response = client.put('/api/tasks/102/status', json={"status": "Done"})
    # Expect 403 Forbidden due to ownership check
    assert response.status_code == 403
