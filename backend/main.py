from flask import Flask, request
from applications.models import db
import os  

base_dir = os.path.abspath(os.path.dirname(__file__))


# Set up basic application in Flask
app = Flask(__name__) 
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///healthcare.db"


# registering the db instance with the flask app
db.init_app(app)
app.app_context().push()

if __name__ == "__main__" : 
    # Create database tables
    db.create_all() 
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