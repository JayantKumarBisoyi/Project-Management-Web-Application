from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config.config import Config
from flask import Flask, render_template


db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)
    jwt.init_app(app)

    # Import models after initializing db
    from app.models import user, project, task, comment

    # Import and register blueprints
    from app.routes.project_routes import project_bp
    app.register_blueprint(project_bp, url_prefix='/api')

    from app.routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    
    from app.routes.task_routes import task_bp
    app.register_blueprint(task_bp, url_prefix='/api')
     
    from app.routes.comment_routes import comment_bp
    app.register_blueprint(comment_bp, url_prefix='/api')
    
    from app.routes.user_routes import user_bp
    app.register_blueprint(user_bp)
    
    from app.routes.dashboard_routes import dashboard_bp
    app.register_blueprint(dashboard_bp)


    
    @app.route('/')
    def index():
     return render_template('index.html')

    @app.route('/projects/view')
    def view_projects():
     return render_template('projects.html')

    @app.route('/tasks/view')
    def view_tasks():
     return render_template('tasks.html')

    @app.route('/comments/view')
    def view_comments():
     return render_template('comments.html')
 
    @app.route('/users/view')
    def view_users():
     return render_template('user.html')
    
    @app.route('/dashboard')
    def dashboard_page():
     return render_template('dashboard.html')



    return app
