from flask_restful import Resource
from flask_jwt_extended import jwt_required
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from .models import db, User, Department, Doctor, Patient, Appointment, Treatment
from .api import cache 

from .task import data_export
from flask_caching import Cache


class ExportDataApi(Resource) : 
    @jwt_required()
    @cache.cached(timeout=60, query_string=True)
    def get(self) : 
        current_user = get_jwt_identity()
        if current_user.get('role') != 'Patient' : 
            return {'message' : 'Access Denied. Only patients can export treatment history.'}, 401
        
        patient = Patient.query.filter_by(user_id=current_user.get('user_id')).first()
        if not patient:
            return {'message': 'Patient profile not found'}, 404
            
        # Get patient's email from User table
        user = User.query.get(patient.user_id)
        if not user:
            return {'message': 'User not found'}, 404
        
        # Check if patient has any appointments to export
        appointments_count = Appointment.query.filter_by(patient_id=patient.id).count()
        if appointments_count == 0:
            return {'message': 'No treatment history found to export'}, 404
            
        # Trigger async data export task
        task = data_export.delay(patient.user_id, user.email)
        
        return {
            'message': f'Your treatment history export has been initiated. You will receive an email at {user.email} once the export is complete.',
            'task_id': task.id,
            'status': 'processing',
            'appointments_to_export': appointments_count
        }, 202      
    
    