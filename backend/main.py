from flask import Flask, request
from applications.models import db, User
from flask_restful import Api
from flask_jwt_extended import JWTManager
from applications.api import WelcomeApi, LoginApi, SignUpApi
import os  

base_dir = os.path.abspath(os.path.dirname(__file__))


# Set up basic application in Flask
app = Flask(__name__) 
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///healthcare.db"
app.config["SECRET_KEY"] = "H-M-S"
app.config["JWT_SECRET_KEY"] = "healthcare-secret"


# registering the db instance with the flask app
db.init_app(app)
api = Api(app)
jwt = JWTManager(app)
app.app_context().push()

# Add admin to the database
def add_admin() : 
    admin = User.query.filter_by(role = "admin").first()
    if not admin :
        admin = User(name = "nitin", email = "nitin@gmail.com", password = "2025", created_at = None, role = "admin")
        db.session.add(admin)
        db.session.commit()
        return "Admin added."

"""
Steps to add admin to the database : 
1) prepare a record : prepare a object of that table
2) add that object to the current db session
3) save the changes 
"""


# Adding the resources to the api
api.add_resource(WelcomeApi, "/api/welcome")
api.add_resource(LoginApi, "/api/login")
api.add_resource(SignUpApi, "/api/signup")



if __name__ == "__main__" : 
    # Create database tables
    db.create_all() 
    add_admin()
    app.run(debug = True)




'''
Technologies Used : 
flask
flask_restful
redis
celery
flask_cors
flask_caching
flask_jwt_extended
flask_sqlalchemy
'''