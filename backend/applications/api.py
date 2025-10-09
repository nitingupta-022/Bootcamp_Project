from flask import request
from flask_restful import Resource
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
        user = User.query.filter_by(email = data.get('email')).first()
        if user : 
            if user.password == data.get("password") : 
                return {"message" : "User logged in successfully."}, 200
            return {"message" : "Incorrect Credentials"}, 400
        return {"message" : "User not found."}, 404


class SignUpApi(Resource) : 
    def post(self) : 
        data = request.get_json()
        user = User.query.filter_by(email = data.get("email")).first()
        if user : 
            return {"message" : "User already exists."}, 400
        
        new_user = User(
            name = data.get("name"), 
            email = data.get("email"), 
            password = data.get("password"), 
            role = data.get("role")
        )
        db.session.add(new_user)
        db.session.commit()
        return {"message" : "User signup successfully."}, 201