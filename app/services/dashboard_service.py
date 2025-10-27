# app/services/dashboard_service.py

from app import db
from app.models.task import Task
from app.models.project import Project
from sqlalchemy import func, case, and_
from datetime import date

def get_dashboard_metrics():
    """Calculates all essential metrics for the dashboard."""
    
    # 1. Count of Tasks by Status
    status_counts = db.session.query(
        Task.status, 
        func.count(Task.id).label('count')
    ).group_by(Task.status).all()
    
    metrics = {
        'total_projects': db.session.query(Project).count(),
        'tasks_to_do': 0,
        'tasks_in_progress': 0,
        'tasks_done': 0,
        'overdue_tasks': 0,
        'project_progress': [] # List to hold progress per project
    }
    
    # Map status counts to the metrics dictionary
    for status, count in status_counts:
        if status == 'To Do':
            metrics['tasks_to_do'] = count
        elif status == 'In Progress':
            metrics['tasks_in_progress'] = count
        elif status == 'Done':
            metrics['tasks_done'] = count

    # 2. Overdue Tasks (Not Done AND Due Date is in the past)
    metrics['overdue_tasks'] = db.session.query(Task).filter(
        and_(Task.due_date < date.today(), Task.status != 'Done')
    ).count()

    # 3. Project Completion Progress (Task Count based calculation)
    projects = db.session.query(Project).all()
    for project in projects:
        total_tasks = db.session.query(Task).filter(Task.project_id == project.id).count()
        done_tasks = db.session.query(Task).filter(
            and_(Task.project_id == project.id, Task.status == 'Done')
        ).count()
        
        progress_percent = (done_tasks / total_tasks) * 100 if total_tasks else 0
        
        metrics['project_progress'].append({
            'name': project.name,
            'percent_complete': round(progress_percent, 1)
        })

    return metrics