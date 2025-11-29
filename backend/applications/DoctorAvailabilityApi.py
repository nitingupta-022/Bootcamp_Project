from flask import request
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import db, Doctor
import json


class DoctorAvailabilityApi(Resource):
    @jwt_required()
    def post(self):
        """Save doctor's availability schedule"""
        current_user = get_jwt_identity()
        
        # Only doctors can set their availability
        if current_user.get("role") != "Doctor":
            return {"message": "Access forbidden: Doctors only"}, 403
        
        # Get the doctor record
        doctor = Doctor.query.filter_by(user_id=current_user.get("user_id")).first()
        if not doctor:
            return {"message": "Doctor record not found"}, 404
        
        data = request.get_json()
        availability_data = data.get("availability", [])
        
        if not availability_data:
            return {"message": "No availability data provided"}, 400
        
        # Validate the data structure
        for schedule in availability_data:
            if not schedule.get("date"):
                return {"message": "Each schedule entry must have a date"}, 400
            if not (schedule.get("morning") or schedule.get("evening")):
                return {"message": "Each schedule entry must have at least one time slot"}, 400
        
        # Store availability as JSON in availability_status field
        doctor.availability_status = json.dumps(availability_data)
        db.session.commit()
        
        return {"message": "Availability saved successfully", "availability": availability_data}, 200
    
    @jwt_required()
    def get(self):
        """Get doctor's availability schedule"""
        current_user = get_jwt_identity()
        
        # Only doctors can view their availability
        if current_user.get("role") != "Doctor":
            return {"message": "Access forbidden: Doctors only"}, 403
        
        # Get the doctor record
        doctor = Doctor.query.filter_by(user_id=current_user.get("user_id")).first()
        if not doctor:
            return {"message": "Doctor record not found"}, 404
        
        # Parse availability from JSON
        try:
            availability = json.loads(doctor.availability_status) if doctor.availability_status else []
        except (json.JSONDecodeError, TypeError):
            # If it's not JSON (old "Available"/"Not Available" string), return empty
            availability = []
        
        return {"availability": availability}, 200