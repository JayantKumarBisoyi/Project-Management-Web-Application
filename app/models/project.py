from app import db
# Note: Ensure the User model is imported or defined in your app/models/__init__.py 
# for SQLAlchemy to find it via backref.

# --- 1. Define the Many-to-Many Junction Table ---
# This links users and projects.
project_members = db.Table('project_members',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('project_id', db.Integer, db.ForeignKey('projects.id'), primary_key=True)
)

class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    deadline = db.Column(db.Date)
    status = db.Column(db.String(20), default='Active')

    # Relationship: One project has many tasks
    tasks = db.relationship('Task', backref='project', lazy=True)
    
    # --- 2. NEW: Define the Team Members Relationship ---
    # This uses the junction table defined above.
    # We assume your User model's table name is 'users'.
    team_members = db.relationship('User', secondary=project_members,
                                   lazy='subquery',
                                   backref=db.backref('projects', lazy=True))

    def __repr__(self):
        return f"<Project {self.name}>"
