from .worker import celery
from .models import db, User, Appointment, Doctor, Patient, Treatment
from celery.schedules import crontab
from jinja2 import Template
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase 
from email import encoders
import csv
from datetime import datetime, timedelta
from collections import Counter


def send_mail(email, subject, email_content, attachment=None) : 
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

    # Attach file if provided
    if attachment : 
        with open(attachment, "rb") as attachment_file:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment_file.read())
            encoders.encode_base64(part)
        print(os.path.basename(attachment))
        part.add_header(
            'Content-Disposition',
            f'attachment; filename= {os.path.basename(attachment)}',
        )
        msg.attach(part)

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

    # Executes every Monday evening at 6:30 p.m.
    sender.add_periodic_task(
        crontab(hour = 18, minute = 30), 
        daily_reminder.s(),
        name = 'daily_reminder at 6:30 PM'
    )

    # Executes on the 1st day of every month.   
    sender.add_periodic_task(
        crontab(day_of_month='1', month_of_year='*'),
        month_report.s(),
        name = 'month_report at 1st of every month'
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
    

"""Export Data Task"""
@celery.task
def data_export(user_id, email) : 
    # Fix: Get patient by user_id, not by patient.id
    patient = Patient.query.filter_by(user_id=user_id).first()
    if not patient : 
        print(f"Patient with user_id {user_id} not found.")
        return
    
    appointments = Appointment.query.filter_by(patient_id=patient.id).all()
    treatments = []
    appointment_ids = [apt.id for apt in appointments]
    if len(appointment_ids) > 0 :
        treatments = Treatment.query.filter(Treatment.appointment_id.in_(appointment_ids)).all()
    
    # Prepare CSV data with patient treatment history
    csv_data = []
    csv_data.append(['Appointment ID', 'Doctor Name', 'Department', 'Appointment DateTime', 'Status', 'Diagnosis', 'Prescription', 'Notes'])
    
    for appointment in appointments :
        doctor = appointment.doctor
        treatment = next((t for t in treatments if t.appointment_id == appointment.id), None)
        
        diagnosis = treatment.diagnosis if treatment else 'Not Available'
        prescription = treatment.prescription if treatment else 'Not Available'
        notes = treatment.notes if treatment else 'Not Available'
        
        csv_data.append([
            appointment.id,
            doctor.name if doctor else 'Unknown',
            doctor.department.name if doctor and doctor.department else 'General',
            appointment.appointment_datetime.strftime("%Y-%m-%d %H:%M:%S"),
            appointment.status,
            diagnosis,
            prescription,
            notes
        ])
    
    # Create CSV file with timestamp to avoid conflicts
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"patient_{patient.id}_treatment_history_{timestamp}.csv"
    
    try:
        # Write CSV data to file
        with open(csv_filename, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerows(csv_data)
        
        total_appointments = len(appointments)
        completed_appointments = len([apt for apt in appointments if apt.status == 'COMPLETED'])
        
        email_content = f"""
        <html>
        <body>
            <h2>🏥 Your Treatment History Export</h2>
            <p>Dear {patient.name},</p>
            <p>Your treatment history export has been successfully generated and is attached to this email.</p>
            
            <h3>📊 Summary:</h3>
            <ul>
                <li><strong>Total Appointments:</strong> {total_appointments}</li>
                <li><strong>Completed Appointments:</strong> {completed_appointments}</li>
                <li><strong>Export Generated:</strong> {datetime.now().strftime("%B %d, %Y at %I:%M %p")}</li>
            </ul>
            
            <p>The CSV file contains all your appointment details, diagnoses, prescriptions, and treatment notes.</p>
            
            <p>If you have any questions about your treatment history, please contact our support team.</p>
            
            <p>Best regards,<br/>
            <strong>Hospital Management Team</strong></p>
        </body>
        </html>
        """
        
        # Send email with CSV attachment
        send_mail(email, "🏥 Your Treatment History Export is Ready", email_content, csv_filename)
        
        # Clean up: Remove the temporary CSV file
        os.remove(csv_filename)
        
        print(f"✅ Data export completed successfully for patient {patient.name} ({patient.id}) and emailed to {email}")
        return f"Data export completed successfully. {total_appointments} appointments exported."
        
    except Exception as e:
        print(f"Error during data export for patient {patient.id}: {str(e)}")
        # Clean up file if it exists
        if os.path.exists(csv_filename):
            os.remove(csv_filename)
        return f"Data export failed: {str(e)}"
