from flask import request, current_app as app
from flask_restful import Resource
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from flask_caching import Cache
from .models import db, User, Department, Doctor, Patient, Appointment, Treatment 
from datetime import datetime

cache = Cache()

class WelcomeApi(Resource) : 
    @jwt_required()
    def get(self) : 
        print(get_jwt_identity())
        print(get_jwt_identity().get("role"))
        print(get_jwt_identity().get("user_id"))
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
        if not user :
            return {"message" : "User not found."}, 404
         
        if user.password != data.get("password") : 
                return {"message" : "Incorrect Credentials"}, 400
        
        token = create_access_token({'role' : user.role, 'user_id' : user.id})
        return {
                "message" : "User logged in successfully.", 
                "token" : token,
                "user_name" : user.name, 
                "user_role" : user.role
                }, 200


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
        # Check the role is valid (only Patient can register directly)
        if data.get("role") not in ["Patient"]:
            return {"message" : "Invalid role. Only 'Patient' role is allowed for direct registration. Doctors can only be created by administrators."}, 400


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
        db.session.flush()  # This assigns an ID to new_user without committing

        # If registering as Patient, also create Patient profile automatically
        if new_user.role == "Patient":
            new_patient = Patient(
                name=new_user.name,
                user_id=new_user.id
            )
            db.session.add(new_patient)

            db.session.commit()

        return {"message" : "User signup successfully."}, 201
    

""" Admin Endpoints """ 

class AdminDashboardApi(Resource) : 
    @jwt_required()
    @cache.cached(timeout = 120)
    def get(self) : 
        current_user = get_jwt_identity()
        if current_user.get("role") != "admin" : 
            return {"message" : "Access forbidden: Admins only."}, 403

        # Example data for admin dashboard
        total_users = User.query.count()
        total_departments = Department.query.count()
        total_doctors = Doctor.query.count()
        total_patients = Patient.query.count()
        total_appointments = Appointment.query.count()
        total_treatments = Treatment.query.count()

        dashboard_data = {
            "total_users" : total_users,
            "total_departments" : total_departments,
            "total_doctors" : total_doctors,
            "total_patients" : total_patients,
            "total_appointments" : total_appointments,
            "total_treatments" : total_treatments
        }

        return {"dashboard_data" : dashboard_data}, 200
    


class AdminDepartmentApi(Resource):
    @jwt_required()
    @cache.cached(timeout=120)
    def get(self, department_id=None):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        if department_id:
            department = Department.query.get_or_404(department_id)
            return {
                "id": department.id,
                "name": department.name,
                "description": department.descripton,
                "doctor_count": len(department.doctors)
            }
        
        departments = Department.query.all()
        return {
            "departments": [{
                "id": d.id,
                "name": d.name,
                "description": d.descripton,
                "doctor_count": len(d.doctors)
            } for d in departments]
        }

    @jwt_required()
    def post(self):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        data = request.get_json()
        if not data.get("name"):
            return {"message": "Department name is required."}, 400
            
        if Department.query.filter_by(name=data["name"]).first():
            return {"message": "Department already exists."}, 400
            
        department = Department(
            name=data["name"],
            descripton=data.get("description", "")
        )
        db.session.add(department)
        db.session.commit()
        return {"message": "Department created successfully.", "id": department.id}, 201

    @jwt_required()
    def put(self, department_id):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        department = Department.query.get_or_404(department_id)
        data = request.get_json()
        
        if "name" in data:
            if Department.query.filter(Department.id != department_id, Department.name == data["name"]).first():
                return {"message": "Department name already exists."}, 400
            department.name = data["name"]
        if "description" in data:
            department.descripton = data["description"]
            
        db.session.commit()
        return {"message": "Department updated successfully."}

    @jwt_required()
    def delete(self, department_id):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        department = Department.query.get_or_404(department_id)
        if department.doctors:
            return {"message": "Cannot delete department with assigned doctors."}, 400
            
        db.session.delete(department)
        db.session.commit()
        return {"message": "Department deleted successfully."}


class AdminDoctorApi(Resource) : 
    @jwt_required()
    @cache.cached(timeout=120)
    def get(self, doctor_id=None):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        # If doctor_id is provided, return single doctor
        if doctor_id:
            doctor = Doctor.query.get_or_404(doctor_id)
            dept_name = doctor.department.name if getattr(doctor, "department", None) else None
            user_email = doctor.user.email if getattr(doctor, "user", None) else None
            
            return {
                "doctor": {
                    "id": doctor.id,
                    "user_id": doctor.user_id,
                    "email": user_email,
                    "fullname": doctor.name,
                    "department_id": doctor.department_id,
                    "department_name": dept_name,
                    "experience": doctor.experience,
                    "availability_status": getattr(doctor, "availability_status", None),
                }
            }, 200

        # Otherwise, return all doctors
        doctors = Doctor.query.all()
        doctor_json = []
        for d in doctors:
            dept_name = d.department.name if getattr(d, "department", None) else None
            user_email = d.user.email if getattr(d, "user", None) else None
            doctor_json.append({
                "id": d.id,
                "user_id": d.user_id,
                "user_email": user_email,
                "name": d.name,
                "department_id": d.department_id,
                "department_name": dept_name,
                "availability_status": getattr(d, "availability_status", None),
            })
        return {"doctors": doctor_json}, 200

    @jwt_required()
    def post(self):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        data = request.get_json() or {}
        fullname = data.get("fullname")
        email = data.get("email")
        password = data.get("password")
        department_id = data.get("department_id")
        experience = data.get("experience")
        availability_status = data.get("availability_status", "Available")
        
        # Validate required fields
        if not all([fullname, email, password, department_id, experience]):
            return {"message": "Fields 'fullname', 'email', 'password', 'department_id', and 'experience' are required."}, 400

        # Validate field lengths and formats
        if len(fullname.strip()) > 50 or len(fullname.strip()) < 4:
            return {"message": "Length of Name should be between 4-50 characters."}, 400
        if len(email.strip()) > 120 or "@" not in email:
            return {"message": "Length of email should be less than 121 char and should contain '@'."}, 400
        if len(password.strip()) > 20 or len(password.strip()) < 8:
            return {"message": "Length of Password should be between 8-20 characters."}, 400

        # Validate department exists
        dept = Department.query.get(department_id)
        if not dept:
            return {"message": "Department not found."}, 404

        # Check if user with this email already exists
        existing_user = User.query.filter_by(email=email.strip()).first()
        if existing_user:
            return {"message": "User with this email already exists."}, 400

        try:
            # Create User account first
            new_user = User(
                name=fullname.strip(),
                email=email.strip(),
                password=password.strip(),
                role="Doctor"
            )
            db.session.add(new_user)
            db.session.flush()  # This assigns an ID to new_user without committing

            # Create Doctor profile
            doctor = Doctor(
                name=fullname.strip(),
                user_id=new_user.id,
                department_id=department_id,
                experience=experience,
                availability_status=availability_status
            )
            db.session.add(doctor)
            db.session.commit()
            
            return {
                "message": "Doctor account and profile created successfully. Doctor can now login with their credentials.",
                "doctor_id": doctor.id,
                "user_id": new_user.id,
                "email": new_user.email
            }, 201
            
        except Exception as e:
            db.session.rollback()
            return {"message": f"Error creating doctor: {str(e)}"}, 500

    @jwt_required()
    def put(self, doctor_id):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        doctor = Doctor.query.get_or_404(doctor_id)
        user = doctor.user
        data = request.get_json() or {}
        
        try:
            # Update doctor profile fields
            if "name" in data:
                doctor.name = data.get("name")
                # Also update the user's name to keep them in sync
                user.name = data.get("name")
            if "department_id" in data:
                dept = Department.query.get(data.get("department_id"))
                if not dept:
                    return {"message": "Department not found."}, 404
                doctor.department_id = data.get("department_id")
            if "availability_status" in data:
                doctor.availability_status = data.get("availability_status")
            if "experience" in data:
                doctor.experience = data.get("experience")
            
            # Update user account fields
            if "email" in data:
                # Check if email is already taken by another user
                existing_user = User.query.filter(User.id != user.id, User.email == data.get("email")).first()
                if existing_user:
                    return {"message": "Email already exists for another user."}, 400
                user.email = data.get("email")
            if "password" in data:
                if len(data.get("password").strip()) < 8 or len(data.get("password").strip()) > 20:
                    return {"message": "Password length should be between 8-20 characters."}, 400
                user.password = data.get("password").strip()
            
            db.session.commit()
            return {"message": "Doctor details updated successfully"}, 200
            
        except Exception as e:
            db.session.rollback()
            return {"message": f"Error updating doctor: {str(e)}"}, 500

    @jwt_required()
    def delete(self, doctor_id):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        doctor = Doctor.query.get_or_404(doctor_id)
        user = doctor.user
        
        try:
            # Check if doctor has any appointments
            if doctor.appointments:
                return {"message": "Cannot delete doctor with existing appointments. Cancel appointments first."}, 400
            
            # Delete doctor profile first (due to foreign key constraints)
            db.session.delete(doctor)
            # Then delete the associated user account
            db.session.delete(user)
            db.session.commit()
            return {"message": "Doctor and associated user account deleted successfully"}, 200
            
        except Exception as e:
            db.session.rollback()
            return {"message": f"Error deleting doctor: {str(e)}"}, 500


class DoctorProfileApi(Resource):
    @jwt_required()
    def get(self):
        """Get current logged-in doctor's profile"""
        current_user = get_jwt_identity()
        
        # Only doctors can access this endpoint
        if current_user.get("role") != "Doctor":
            return {"message": "Access forbidden: Doctors only."}, 403
        
        # Find doctor by user_id
        doctor = Doctor.query.filter_by(user_id=current_user.get("user_id")).first()
        
        if not doctor:
            return {"message": "Doctor profile not found."}, 404
        
        # Get department name
        dept_name = doctor.department.name if doctor.department else None
        
        return {
            "id": doctor.id,
            "name": doctor.name,
            "user_id": doctor.user_id,
            "email": doctor.user.email if doctor.user else None,
            "department_id": doctor.department_id,
            "department_name": dept_name,
            "experience": doctor.experience,
            "availability_status": doctor.availability_status
        }, 200


class PatientApi(Resource):
    @jwt_required()
    @cache.cached(timeout=120)
    def get(self, patient_id=None):
        current_user = get_jwt_identity()
        
        if patient_id:
            # Single patient details
            patient = Patient.query.get_or_404(patient_id)
            
            # Only admin, the patient themselves, or their assigned doctor can view details
            if (current_user.get("role") != "admin" and 
                current_user.get("user_id") != patient.user_id and 
                current_user.get("role") != "Doctor"):
                return {"message": "Access forbidden"}, 403
                
            return {
                "id": patient.id,
                "name": patient.name,
                "user_id": patient.user_id,
                "email": patient.user.email
            }
        
        # List all patients (admin only)
        if current_user.get("role") != "admin":
            return {"message": "Access forbidden"}, 403
            
        patients = Patient.query.all()
        return {
            "patients": [{
                "id": p.id,
                "name": p.name,
                "user_id": p.user_id,
                "email": p.user.email
            } for p in patients]
        }

    @jwt_required()
    def post(self):
        current_user = get_jwt_identity()
        data = request.get_json()
        
        # Validate input data exists
        if not data:
            return {"message": "No data provided."}, 400
        
        # Validate required fields
        if not data.get("name"):
            return {"message": "Name is required."}, 400
        
        # Get user_id from current user or from request data
        user_id = data.get("user_id")
        if not user_id:
            # If no user_id provided, use the current logged-in user's ID
            user_id = current_user.get("user_id")
        
        if not user_id:
            return {"message": "User ID is required."}, 400
            
        # Validate that user_id exists and refers to a valid user
        user = User.query.get(user_id)
        if not user:
            return {"message": "User not found."}, 404
            
        # Validate that the user has the Patient role
        if user.role != "Patient":
            return {"message": "User must have 'Patient' role to create a patient profile."}, 400
        
        # Check if patient profile already exists for this user
        existing_patient = Patient.query.filter_by(user_id=user_id).first()
        if existing_patient:
            return {"message": "Patient profile already exists for this user."}, 400
        
        # Validate name length
        name = data.get("name", "").strip()
        if len(name) < 2 or len(name) > 50:
            return {"message": "Name must be between 2 and 50 characters."}, 400
        
        # Create new patient
        patient = Patient(
            name=name,
            user_id=user_id
        )
        db.session.add(patient)
        db.session.commit()
            
        return {"message": "Patient profile created successfully.", "id": patient.id}, 201
            
    @jwt_required()
    def put(self, patient_id):
        current_user = get_jwt_identity()
        print(f"PUT request for patient_id: {patient_id}")
        print(f"Current user: {current_user}")
        
        patient = Patient.query.get_or_404(patient_id)
        print(f"Patient found: {patient.name}")
        
        # Only admin or the patient themselves can update
        if (current_user.get("role") != "admin" and 
            current_user.get("user_id") != patient.user_id):
            return {"message": "Access forbidden"}, 403
            
        data = request.get_json()
        print(f"Received data: {data}")
        
        if "name" in data:
            old_name = patient.name
            patient.name = data["name"]
            # Also update the User table to keep them in sync
            user = User.query.get(patient.user_id)
            if user:
                user.name = data["name"]
                print(f"Updating name in both Patient and User tables from '{old_name}' to '{patient.name}'")
            
        db.session.commit()
        print("Database commit successful")
        return {"message": "Patient profile updated successfully."}

    @jwt_required()
    def delete(self, patient_id):
        current_user = get_jwt_identity()
        
        # Only admin can delete patient profiles
        if current_user.get("role") != "admin":
            return {"message": "Access forbidden"}, 403
            
        patient = Patient.query.get_or_404(patient_id)
        db.session.delete(patient)
        db.session.commit()
        return {"message": "Patient profile deleted successfully."}


class AppointmentApi(Resource):
    @jwt_required()
    def get(self, appointment_id=None):
        current_user = get_jwt_identity()
        
        if appointment_id:
            # Get single appointment
            appointment = Appointment.query.get_or_404(appointment_id)
            
            # Access control
            if (current_user.get("role") != "admin" and 
                current_user.get("user_id") not in [appointment.doctor.user_id, appointment.patient.user_id]):
                return {"message": "Access forbidden"}, 403
                
            return {
                "id": appointment.id,
                "doctor_id": appointment.doctor_id,
                "doctor_name": appointment.doctor.name,
                "patient_id": appointment.patient_id,
                "patient_name": appointment.patient.name,
                "datetime": appointment.appointment_datetime.isoformat(),
                "status": appointment.status,
                "department": appointment.doctor.department.name if appointment.doctor.department else None
            }
        
        # List appointments based on role
        if current_user.get("role") == "admin":
            appointments = Appointment.query.all()
        elif current_user.get("role") == "Doctor":
            doctor = Doctor.query.filter_by(user_id=current_user.get("user_id")).first()
            if not doctor:
                return {"message": "Doctor profile not found"}, 404
            appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
        else:
            patient = Patient.query.filter_by(user_id=current_user.get("user_id")).first()
            if not patient:
                return {"message": "Patient profile not found"}, 404
            appointments = Appointment.query.filter_by(patient_id=patient.id).all()
        
        return {
            "appointments": [{
                "id": a.id,
                "doctor_id": a.doctor_id,
                "doctor_name": a.doctor.name,
                "patient_id": a.patient_id,
                "patient_name": a.patient.name,
                "datetime": a.appointment_datetime.isoformat(),
                "status": a.status,
                "department": a.doctor.department.name if a.doctor.department else None
            } for a in appointments]
        }

    @jwt_required()
    def post(self):
        current_user = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        if not all([data.get("doctor_id"), data.get("appointment_datetime")]):
            return {"message": "Doctor ID and appointment datetime are required."}, 400
        
        # Get patient_id - either from request or lookup by user_id
        patient_id = data.get("patient_id")
        if not patient_id:
            # Look up patient by current user's user_id
            patient = Patient.query.filter_by(user_id=current_user.get("user_id")).first()
            if not patient:
                # Create patient profile if it doesn't exist
                user = User.query.get(current_user.get("user_id"))
                if not user:
                    return {"message": "User not found."}, 404
                
                # Create new patient profile
                patient = Patient(
                    name=user.name,
                    user_id=user.id
                )
                db.session.add(patient)
                db.session.flush()  # Get the patient ID
            
            patient_id = patient.id
        
        # Convert datetime string to datetime object
        try:
            appointment_datetime = datetime.fromisoformat(data["appointment_datetime"].replace('Z', '+00:00'))
        except ValueError:
            return {"message": "Invalid datetime format. Use ISO format (e.g., 2025-11-04T10:00:00)"}, 400
        
        # Check if doctor exists
        doctor = Doctor.query.get_or_404(data["doctor_id"])
        
        # Check if doctor already has an appointment at this time (not cancelled)
        existing_doctor_appointment = Appointment.query.filter(
            Appointment.doctor_id == data["doctor_id"],
            Appointment.appointment_datetime == appointment_datetime,
            Appointment.status != "CANCELLED"
        ).first()
        
        if existing_doctor_appointment:
            return {"message": "Doctor already has an appointment at this time. Please choose a different time."}, 409
        
        # Check if patient already has an appointment at this time (not cancelled)
        existing_patient_appointment = Appointment.query.filter(
            Appointment.patient_id == patient_id,
            Appointment.appointment_datetime == appointment_datetime,
            Appointment.status != "CANCELLED"
        ).first()
        
        if existing_patient_appointment:
            return {"message": "You already have an appointment at this time. Please choose a different time."}, 409
        
        # Create appointment
        appointment = Appointment(
            doctor_id=data["doctor_id"],
            patient_id=patient_id,
            appointment_datetime=appointment_datetime,
            status=data.get("status", "SCHEDULED")
        )
        db.session.add(appointment)
        db.session.commit()
        
        # Clear cache to ensure fresh data on next GET
        cache.clear()
        
        return {"message": "Appointment scheduled successfully.", "id": appointment.id}, 201

    @jwt_required()
    def put(self, appointment_id):
        current_user = get_jwt_identity()
        appointment = Appointment.query.get_or_404(appointment_id)
        
        # Access control
        if (current_user.get("role") != "admin" and 
            current_user.get("user_id") not in [appointment.doctor.user_id, appointment.patient.user_id]):
            return {"message": "Access forbidden"}, 403
        
        data = request.get_json()
        
        if "appointment_datetime" in data:
            try:
                appointment.appointment_datetime = datetime.fromisoformat(
                    data["appointment_datetime"].replace('Z', '+00:00')
                )
            except ValueError:
                return {"message": "Invalid datetime format. Use ISO format (e.g., 2025-11-04T10:00:00)"}, 400
        
        if "status" in data:
            valid_statuses = ["SCHEDULED", "COMPLETED", "CANCELLED", "NO_SHOW"]
            if data["status"] not in valid_statuses:
                return {"message": f"Invalid status. Must be one of: {', '.join(valid_statuses)}"}, 400
            appointment.status = data["status"]
        
        db.session.commit()
        return {"message": "Appointment updated successfully."}

    @jwt_required()
    def delete(self, appointment_id):
        current_user = get_jwt_identity()
        appointment = Appointment.query.get_or_404(appointment_id)
        
        # Only admin or the doctor can delete appointments
        if (current_user.get("role") != "admin" and 
            current_user.get("user_id") != appointment.doctor.user_id):
            return {"message": "Access forbidden"}, 403
        
        db.session.delete(appointment)
        db.session.commit()
        return {"message": "Appointment deleted successfully."}


class TreatmentApi(Resource):
    @jwt_required()
    @cache.cached(timeout=120)
    def get(self, treatment_id=None):
        current_user = get_jwt_identity()
        
        if treatment_id:
            # Get single treatment
            treatment = Treatment.query.get_or_404(treatment_id)
            
            # Access control
            if (current_user.get("role") != "admin" and 
                current_user.get("user_id") not in [
                    treatment.appointment.doctor.user_id,
                    treatment.appointment.patient.user_id
                ]):
                return {"message": "Access forbidden"}, 403
                
            return {
                "id": treatment.id,
                "appointment_id": treatment.appointment_id,
                "diagnosis": treatment.diagnosis,
                "prescription": treatment.prescription,
                "notes": treatment.notes,
                "doctor_name": treatment.appointment.doctor.name,
                "patient_name": treatment.appointment.patient.name
            }
        
        # List treatments based on role
        if current_user.get("role") == "admin":
            treatments = Treatment.query.all()
        elif current_user.get("role") == "Doctor":
            doctor = Doctor.query.filter_by(user_id=current_user.get("user_id")).first()
            if not doctor:
                return {"message": "Doctor profile not found"}, 404
            treatments = Treatment.query.join(Appointment).filter(Appointment.doctor_id == doctor.id).all()
        else:
            patient = Patient.query.filter_by(user_id=current_user.get("user_id")).first()
            if not patient:
                return {"message": "Patient profile not found"}, 404
            treatments = Treatment.query.join(Appointment).filter(Appointment.patient_id == patient.id).all()
        
        return {
            "treatments": [{
                "id": t.id,
                "appointment_id": t.appointment_id,
                "diagnosis": t.diagnosis,
                "prescription": t.prescription,
                "notes": t.notes,
                "doctor_name": t.appointment.doctor.name,
                "patient_name": t.appointment.patient.name
            } for t in treatments]
        }

    @jwt_required()
    def post(self):
        current_user = get_jwt_identity()
        
        # Only doctors can create treatments
        if current_user.get("role") != "Doctor":
            return {"message": "Access forbidden: Only doctors can create treatments"}, 403
        
        data = request.get_json()
        
        # Validate required fields
        if not all([data.get("appointment_id"), data.get("diagnosis")]):
            return {"message": "Appointment ID and diagnosis are required."}, 400
        
        # Verify appointment exists and belongs to the doctor
        appointment = Appointment.query.get_or_404(data["appointment_id"])
        doctor = Doctor.query.filter_by(user_id=current_user.get("user_id")).first()
        
        if appointment.doctor_id != doctor.id:
            return {"message": "Access forbidden: Appointment doesn't belong to you"}, 403
        
        # Check if treatment already exists for this appointment
        if Treatment.query.filter_by(appointment_id=data["appointment_id"]).first():
            return {"message": "Treatment already exists for this appointment"}, 400
        
        # Create treatment
        treatment = Treatment(
            appointment_id=data["appointment_id"],
            diagnosis=data["diagnosis"],
            prescription=data.get("prescription"),
            notes=data.get("notes")
        )
        
        # Update appointment status
        appointment.status = "COMPLETED"
        
        db.session.add(treatment)
        db.session.commit()
        
        return {"message": "Treatment record created successfully.", "id": treatment.id}, 201

    @jwt_required()
    def put(self, treatment_id):
        current_user = get_jwt_identity()
        treatment = Treatment.query.get_or_404(treatment_id)
        
        # Only the treating doctor can update the treatment
        if (current_user.get("role") != "Doctor" or 
            current_user.get("user_id") != treatment.appointment.doctor.user_id):
            return {"message": "Access forbidden"}, 403
        
        data = request.get_json()
        
        if "diagnosis" in data:
            treatment.diagnosis = data["diagnosis"]
        if "prescription" in data:
            treatment.prescription = data["prescription"]
        if "notes" in data:
            treatment.notes = data["notes"]
        
        db.session.commit()
        return {"message": "Treatment record updated successfully."}

    @jwt_required()
    def delete(self, treatment_id):
        current_user = get_jwt_identity()
        
        # Only admin can delete treatment records
        if current_user.get("role") != "admin":
            return {"message": "Access forbidden: Only admin can delete treatment records"}, 403
            
        treatment = Treatment.query.get_or_404(treatment_id)
        db.session.delete(treatment)
        db.session.commit()
        return {"message": "Treatment record deleted successfully."}
    

class AdminPatientApi(Resource) : 
    @jwt_required()
    @cache.cached(timeout=120)
    def get(self):
        current_user = get_jwt_identity()
        if not current_user or current_user.get("role") != "admin":
            return {"message": "Access forbidden: Admins only."}, 403

        patients = Patient.query.all()
        patient_json = []
        for p in patients:
            user_email = p.user.email if getattr(p, "user", None) else None
            patient_json.append({
                "id": p.id,
                "user_id": p.user_id,
                "user_email": user_email,
                "name": p.name,
                "age": getattr(p, "age", None)
            })
        return {"patients": patient_json}, 200  


class PatientHistoryApi(Resource):
    @jwt_required()
    def get(self, patient_id):
        current_user = get_jwt_identity()
        
        # Check access rights
        patient = Patient.query.get_or_404(patient_id)
        
        # Only admin or the patient themselves can view history
        if (current_user.get("role") != "admin" and 
            current_user.get("user_id") != patient.user_id):
            return {"message": "Access forbidden"}, 403
        
        # Get all appointments for this patient with their treatments
        appointments = Appointment.query.filter_by(patient_id=patient_id).order_by(Appointment.appointment_datetime.desc()).all()
        
        visits = []
        for idx, appointment in enumerate(appointments, 1):
            treatment = Treatment.query.filter_by(appointment_id=appointment.id).first()
            
            visit = {
                "visitNo": idx,
                "visitType": appointment.status,
                "appointmentDate": appointment.appointment_datetime.strftime("%Y-%m-%d %H:%M"),
                "testsDone": treatment.notes if treatment else "N/A",
                "diagnosis": treatment.diagnosis if treatment else "N/A",
                "prescription": treatment.prescription if treatment else "N/A",
                "medicines": treatment.prescription if treatment else "N/A",
                "notes": treatment.notes if treatment else "N/A",
                "doctorName": appointment.doctor.name if appointment.doctor else "N/A",
                "department": appointment.doctor.department.name if appointment.doctor and appointment.doctor.department else "N/A"
            }
            visits.append(visit)
        
        # Get the most recent doctor and department
        latest_appointment = appointments[0] if appointments else None
        doctor_name = latest_appointment.doctor.name if latest_appointment and latest_appointment.doctor else "N/A"
        department = latest_appointment.doctor.department.name if latest_appointment and latest_appointment.doctor and latest_appointment.doctor.department else "N/A"
        
        return {
            "patientName": patient.name,
            "doctorName": doctor_name,
            "department": department,
            "visits": visits
        }, 200
