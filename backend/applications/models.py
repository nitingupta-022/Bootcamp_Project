from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

db = SQLAlchemy()


class User(db.Model) : 
    """
    Central user model for all users in the healthcare system.
    A user can be a Patient, Doctor or Admin.
    """
    __tablename__ = "users"
    id = Column(Integer, primary_key = True)
    email = Column(String(120), unique = True, nullable = False, default = "example@gmail.com")
    password = Column(String(20), nullable = False)
    name = Column(String(50), nullable = False)
    role = Column(String(20), nullable = False, default = "Patient")  # Roles: Patient, Doctor, Admin
    created_at = Column(DateTime, default = datetime.utcnow, nullable = False)

    # Relationships (One-to-One)
    doctor_profile = db.relationship('Doctor', backref = 'user', cascade = "all, delete-orphan", lazy = True, uselist = False)
    patient_profile = db.relationship('Patient', backref = 'user', cascade = "all, delete-orphan", lazy = True, uselist = False)


class Department(db.Model) : 
    """
    Model for medical departments (e.g., Cardiology, Orthopedics, Neurology).
    """
    __tablename__ = "departments" 
    id = Column(Integer, primary_key = True)
    name = Column(String(50), nullable = False, unique = True)
    descripton = Column(String(200), nullable = True)

    # Relationships (One-to-Many)
    doctors = db.relationship('Doctor', backref = 'department', cascade = "all, delete-orphan") 


class Doctor(db.Model) : 
    """
    Profile Model for uses with the 'Doctor' role. 
    Contains doctor-specific information
    """
    __tablename__ = "doctors"
    id = Column(Integer, primary_key = True) 
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable = False)
    department_id = Column(Integer, db.ForeignKey('departments.id'), nullable = False)
    name = Column(String(50), nullable = False)
    experience = Column(Integer, nullable = False)  # Experience in years
    availability_status = Column(String(20), nullable = False, default = "Available")

    # Relationships (One-to-Many)
    appointments = db.relationship('Appointment', backref = 'doctor', cascade = "all, delete-orphan")


class Patient(db.Model) : 
    """
    Profile model for users with the 'Patient' role.
    Contains patient-specific information.
    """
    __tablename__ = "patients" 
    id = Column(Integer, primary_key = True)
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable = False)
    name = Column(String(50), nullable = False)
    phone = Column(String(10), nullable = True)
    address = Column(String(200), nullable = True)

    # Relationships 
    appointments = db.relationship('Appointment', backref = 'patient', cascade = "all, delete-orphan", lazy = True)


class Appointment(db.Model) : 
    """
    Links a Doctor and a Patient for specific date and time.
    This table creates many-to-many relationship b/w doctors & patients.
    """
    __tablename__ = 'appointments'
    id = Column(Integer, primary_key = True)
    doctor_id = Column(Integer, db.ForeignKey('doctors.id'), nullable = False)
    patient_id = Column(Integer, db.ForeignKey('patients.id'), nullable = False)
    appointment_datetime = Column(DateTime, nullable = False)
    status = Column(String(20), nullable = False, default = "SCHEDULED")

    # Relationships (One-to-Many)
    treatments = db.relationship('Treatment', backref = 'appointment', cascade = "all, delete-orphan", uselist = False, lazy = True)


class Treatment(db.Model) : 
    """
    Stores details of a treatment corresponding to a single appointment.
    """
    __tablename__ = 'treatments' 
    id = Column(Integer, primary_key = True) 
    appointment_id = Column(Integer, db.ForeignKey('appointments.id'), nullable = False)
    diagnosis = Column(String(200), nullable = False)
    prescription = Column(String, nullable = True)
    notes = Column(String, nullable = True)
