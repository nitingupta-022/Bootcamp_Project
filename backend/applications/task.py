from .worker import celery
from .models import db, User, Appointment, Doctor, Patient, Treatment
from celery.schedules import crontab
from jinja2 import Template
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from collections import Counter


def send_mail(email, subject, email_content) : 
    # Define email server and credentials
    smtp_server_host = "localhost"
    smtp_port = 1025
    sender_email = "hospital@test.com"

    # Create the email message
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = email
    msg["Subject"] = subject

    # Attach HTML content to the email
    msg.attach(MIMEText(email_content, "html"))

    # MailHog doesn't require authentication
    with smtplib.SMTP(host=smtp_server_host, port=smtp_port) as server:
        server.send_message(msg)
        
    print(f"✅ Mail sent successfully to {email}")
    return True

 
def get_html_report(username, data):
    template_path = os.path.join(os.path.dirname(__file__), "daily_reminder.html")
    with open(template_path, "r") as file:
        jinja_template = Template(file.read())
        html_report = jinja_template.render(username=username, data=data)
        return html_report


@celery.on_after_configure.connect 
def setup_periodic_tasks(sender, **kwargs) : 
    sender.add_periodic_task(10.0, month_report.s(), name = 'month_report every 10 seconds for testing')

    sender.add_periodic_task(10.0, daily_reminder.s(), name = 'daily_reminder at every 10 seconds for testing')

    # Executes every Monday morning at 6:30 p.m.
    sender.add_periodic_task(
        crontab(hour = 18, minute = 30), 
        daily_reminder.s()
    )


@celery.task 
def test(arg) : 
    print(arg) 


@celery.task
def daily_reminder():
    today = datetime.now().date()
    print(f"📅 Running daily reminder for {today}")
    
    # Get all patients from Patient table
    patients = Patient.query.all()
    
    reminder_count = 0
    for patient in patients:
        # Get today's appointments for this patient
        appointments = Appointment.query.filter(
            Appointment.patient_id == patient.id,
            db.func.date(Appointment.appointment_datetime) == today
        ).all()
        
        if not appointments:
            continue
        
        # Get patient's email from User table
        patient_user = patient.user
        
        for appointment in appointments:
            doctor = appointment.doctor
            
            data = {
                "patient_name": patient.name,
                "doctor_name": doctor.name,
                "appointment_datetime": appointment.appointment_datetime,
                "appointment_date": appointment.appointment_datetime.date().strftime("%B %d, %Y"),
                "appointment_time": appointment.appointment_datetime.time().strftime("%I:%M %p"),
                "status": appointment.status,
                "department": doctor.department.name if doctor.department else "General"
            }

            html_report = get_html_report(patient.name, data)
            
            send_mail(patient_user.email, "🏥 Daily Appointment Reminder", html_report)
            reminder_count += 1
    
    print(f"✅ Daily reminder completed. Sent {reminder_count} reminders for {today}")
    return reminder_count

@celery.task() 
def month_report():
    today = datetime.now().date()
    last_month = today - timedelta(days=30)
    print(f"📊 Generating monthly doctor reports for period: {last_month} to {today}")
    
    doctors = Doctor.query.all()
    report_count = 0
    
    for doctor in doctors:
        appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_datetime >= last_month,
            Appointment.appointment_datetime <= today
        ).all()
        
        if len(appointments) == 0:
            print(f"No appointments for Dr. {doctor.name} in the last month")
            continue
            
        appointment_ids = [apt.id for apt in appointments]
        treatments = []
        if len(appointment_ids) > 0:
            treatments = Treatment.query.filter(
                Treatment.appointment_id.in_(appointment_ids)
            ).all()
        
        completed_appointments = [apt for apt in appointments if apt.status == 'COMPLETED']
        unique_patients = len(set([apt.patient_id for apt in appointments]))
        
        diagnoses = []
        for treatment in treatments:
            if treatment.diagnosis:
                diagnoses.append(treatment.diagnosis)
        
        diagnosis_counts = Counter(diagnoses)
        top_diagnoses = diagnosis_counts.most_common(5)
        
        report_data = {
            'doctor_name': doctor.name,
            'department_name': doctor.department.name if doctor.department else 'General Medicine',
            'report_period': f"{last_month.strftime('%B %d')} - {today.strftime('%B %d, %Y')}",
            'generation_date': today.strftime('%B %d, %Y'),
            'total_appointments': len(appointments),
            'completed_appointments': len(completed_appointments),
            'unique_patients': unique_patients,
            'total_treatments': len(treatments),
            'appointments': appointments[-10:],
            'treatments': treatments[-10:],
            'top_diagnoses': top_diagnoses
        }
        
        html_report = get_doctor_html_report(doctor.name, report_data)
        
        doctor_user = doctor.user
        subject = f"📊 Monthly Performance Report - Dr. {doctor.name}"
        send_mail(doctor_user.email, subject, html_report)
        report_count += 1
        print(f"✅ Report sent to Dr. {doctor.name}")
    
    print(f"✅ Monthly doctor reports completed. Sent {report_count} reports")


def get_doctor_html_report(doctor_name, data):
    template_path = os.path.join(os.path.dirname(__file__), "month_report.html")
    with open(template_path, "r") as file:
        jinja_template = Template(file.read())
        html_report = jinja_template.render(data=data)
        return html_report