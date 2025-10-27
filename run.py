from app import create_app, db

# Import ALL model classes by touching them via submodule import
from app.models.user import User
from app.models.project import Project
from app.models.task import Task
from app.models.comment import Comment

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        print("Dropping all existing database tables...")
        db.drop_all()
        print("Creating all new database tables...")
        db.create_all()
        print("Database initialization complete.")

    print("Starting Flask server...")
    app.run(debug=True)
