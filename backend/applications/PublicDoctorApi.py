from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import Doctor

class PublicDoctorApi(Resource):
    """Public endpoint for patients to view available doctors"""
    @jwt_required()
    def get(self, doctor_id=None):
        current_user = get_jwt_identity()
        
        # If doctor_id is provided, return single doctor (public profile)
        if doctor_id:
            doctor = Doctor.query.get_or_404(doctor_id)
            dept_name = doctor.department.name if getattr(doctor, "department", None) else None
            
            return {
                "id": doctor.id,
                "name": doctor.name,
                "department_id": doctor.department_id,
                "department_name": dept_name,
                "experience": doctor.experience,
                "availability_status": getattr(doctor, "availability_status", None),
            }, 200

        # Return all available doctors for patients
        doctors = Doctor.query.all()
        doctor_json = []
        for d in doctors:
            dept_name = d.department.name if getattr(d, "department", None) else None
            doctor_json.append({
                "id": d.id,
                "name": d.name,
                "department_id": d.department_id,
                "department_name": dept_name,
                "experience": getattr(d, "experience", None),
                "availability_status": getattr(d, "availability_status", None),
            })
        return {"doctors": doctor_json}, 200