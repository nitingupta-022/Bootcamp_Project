from flask import request
from flask_restful import Resource
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from .models import db, User, Department, Doctor, Patient, Appointment, Treatment 

class WelcomeApi(Resource) : 
    def get(self) : 
        return {"message" : "Hello, everyone!!"}

    def post(self) : 
        data = request.get_json()
        print(request)
        print(data)
        msg = f"Hello, {data.get('name')}"
        return {"message" : msg}, 200


class LoginApi(Resource) : 
    def post(self) : 
        data = request.get_json()

        """ Data Validation """
        if not (data.get("email") and data.get("password")) : 
            return {"message" : "Both email & password fields are required."}

        user = User.query.filter_by(email = data.get('email')).first()
        if user : 
            if user.password == data.get("password") : 
                return {"message" : "User logged in successfully."}, 200
            return {"message" : "Incorrect Credentials"}, 400
        return {"message" : "User not found."}, 404


class SignUpApi(Resource) : 
    def post(self) : 
        data = request.get_json()

        """ Data Validation """
        # Check if all the fields are present
        if not (data.get("name") and data.get("email") and data.get("password") and data.get("role")) :
            return {"message" : "Bad Request! All the fields are required."}, 400
        # Check the length of name
        if len(data.get("name").strip()) > 50  or len(data.get("name").strip()) < 4: 
            return {"message" : "Length of Name should be in between 4-50 characters."}, 400
        # Check the length of email
        if len(data.get("email").strip()) > 120  or "@" not in data.get("email") : 
            return {"message" : "Length of email should be in less than 121 char and should contain '@'."}, 400
        # Check the length of password
        if len(data.get("password").strip()) > 20  or len(data.get("password").strip()) < 8: 
            return {"message" : "Length of Password should be in between 8-20 characters."}, 400
        # Check the role is valid 
        if data.get("role") not in ["Patient", "Doctor"]:
            return {"message" : "Invalid role. Role must be either 'Doctor' or 'Patient'."}, 400


        user = User.query.filter_by(email = data.get("email")).first()
        if user : 
            return {"message" : "User already exists."}, 400
        
        new_user = User(
            name = data.get("name").strip(), 
            email = data.get("email").strip(),
            password = data.get("password").strip(), 
            role = data.get("role").strip()
        )
        db.session.add(new_user)
        db.session.commit()
        return {"message" : "User signup successfully."}, 201