from flask import Flask, request
from applications.models import db, User
from flask_restful import Api
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from applications.api import cache
from applications.api import WelcomeApi, LoginApi, SignUpApi
from applications.api import AdminDashboardApi, AdminDoctorApi, AdminDepartmentApi
from applications.api import PatientApi, AppointmentApi, TreatmentApi, PatientHistoryApi
from applications.api import DoctorProfileApi
from applications.DoctorAvailabilityApi import DoctorAvailabilityApi
from applications.PublicDoctorApi import PublicDoctorApi
from applications.PublicDepartmentApi import PublicDepartmentApi
from applications.worker import celery
from applications.task import *
import os  
from datetime import timedelta
import time
from applications.ExportDataApi import ExportDataApi

base_dir = os.path.abspath(os.path.dirname(__file__))


# Set up basic application in Flask
app = Flask(__name__)

# Enable CORS for all routes with all methods
CORS(app, 
     origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
     allow_headers=["Content-Type", "Authorization"],
     supports_credentials=True)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///healthcare.db"
app.config["SECRET_KEY"] = "H-M-S"
app.config["JWT_SECRET_KEY"] = "healthcare-secret"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours = 12)

app.config["CACHE_TYPE"] = 'redis'
app.config["CACHE_REDIS_HOST"] = 'localhost'
app.config["CACHE_REDIS_PORT"] = 6379
app.config["CACHE_REDIS_DB"] = 0
app.config["CACHE_REDIS_URL"] = "redis://localhost:6379"
app.config["CACHE_DEFAULT_TIMEOUT"] = 300

celery.conf.update(
    broker_url = 'redis://localhost:6379/0',
    result_backend = 'redis://localhost:6379/0',
    timezone = 'Asia/Kolkata'
)

# registering the db instance with the flask app
db.init_app(app)
cache.init_app(app)
api = Api(app)
jwt = JWTManager(app)
# celery.init_app(app)
app.app_context().push()

# Add admin to the database
def add_admin() : 
    admin = User.query.filter_by(role = "admin").first()
    if not admin :
        admin = User(name = "nitin", email = "nitin@gmail.com", password = "2025", role = "admin")
        db.session.add(admin)
        db.session.commit()
        return "Admin added."

@app.route("/test_cache")
@cache.cached(timeout=10)
def test_cache():
    time.sleep(5)
    return f"Testing is working {time.localtime()}"

# Add initial departments
def add_departments():
    from applications.models import Department
    departments = [
        {"name": "Cardiology", "description": "Heart and cardiovascular system"},
        {"name": "Neurology", "description": "Nervous system and brain"},
        {"name": "Orthopedics", "description": "Bones, joints, and muscles"},
        {"name": "Pediatrics", "description": "Medical care for children"},
        {"name": "General Medicine", "description": "General healthcare and diagnosis"}
    ]
    
    for dept_data in departments:
        if not Department.query.filter_by(name=dept_data["name"]).first():
            dept = Department(name=dept_data["name"], descripton=dept_data["description"])
            db.session.add(dept)
    
    db.session.commit()

"""
Steps to add admin to the database : 
1) prepare a record : prepare a object of that table
2) add that object to the current db session
3) save the changes 
"""


# Adding the resources to the api
api.add_resource(WelcomeApi, "/api/welcome")

# 1. Auth
api.add_resource(LoginApi, "/api/login")
api.add_resource(SignUpApi, "/api/signup")

# 2. Admin
api.add_resource(AdminDashboardApi, "/api/admin/dashboard")
api.add_resource(AdminDoctorApi, "/api/admin/doctor", "/api/admin/doctor/<int:doctor_id>")
api.add_resource(AdminDepartmentApi, "/api/admin/department", "/api/admin/department/<int:department_id>")

# 2.5 Doctor Profile
api.add_resource(DoctorProfileApi, "/api/doctor/profile")

# 3. Patient Management
api.add_resource(PatientApi, "/api/patient", "/api/patient/<int:patient_id>")
api.add_resource(PatientHistoryApi, "/api/patient/<int:patient_id>/history")

# 4. Appointments
api.add_resource(AppointmentApi, "/api/appointment", "/api/appointment/<int:appointment_id>")

# 5. Treatments
api.add_resource(TreatmentApi, "/api/treatment", "/api/treatment/<int:treatment_id>")

# 6. Doctor Availability
api.add_resource(DoctorAvailabilityApi, "/api/doctor/availability")

# 7. Public Doctor Listing (for patients)
api.add_resource(PublicDoctorApi, "/api/doctors", "/api/doctors/<int:doctor_id>")

# 8. Public Department Listing (for patients)
api.add_resource(PublicDepartmentApi, "/api/departments", "/api/departments/<int:department_id>")

# 9. Data Export
api.add_resource(ExportDataApi, "/api/patient/export")


if __name__ == "__main__" : 
    # Create database tables
    db.create_all() 
    add_admin()
    add_departments()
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