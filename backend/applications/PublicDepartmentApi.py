from flask_restful import Resource
from flask_jwt_extended import jwt_required
from .models import Department

class PublicDepartmentApi(Resource):
    """Public endpoint for patients to view available departments"""
    @jwt_required()
    def get(self, department_id=None):
        # If department_id is provided, return single department
        if department_id:
            department = Department.query.get_or_404(department_id)
            
            return {
                "id": department.id,
                "name": department.name,
                "description": department.descripton,
                "doctor_count": len(department.doctors)
            }, 200

        # Return all departments for patients
        departments = Department.query.all()
        department_json = []
        for d in departments:
            department_json.append({
                "id": d.id,
                "name": d.name,
                "description": d.descripton,
                "doctor_count": len(d.doctors)
            })
        return {"departments": department_json}, 200
