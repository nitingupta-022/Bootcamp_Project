from .worker import celery
from .models import User, Appointment
from celery.schedules import crontab

@celery.on_after_configure.connect 
def setup_periodic_tasks(sender, **kwargs) : 
    # Calls test('hello') every 10 seconds
    sender.add_periodic_task(10.0, test.s('hello'), name = 'add every 10')

    # Calls test('world') every 30 seconds
    # It uses the same signature of previous task, an explicit name is defined to avoid this task replacing the previous one defined.
    sender.add_periodic_task(10.0, daily_reminder.s(), name = 'daily_reminder at every 30 seconds')



    # Executes every day at 6:30 p.m.
    sender.add_periodic_task(
        crontab(hour = 18, minute = 30), 
        daily_reminder.s(),
    )

@celery.task 
def test(arg) : 
    print(arg) 

# @celery.task
# def daily_reminder() : 
#     patients = User.query.filter_by(role = "Patient").all()
#     for patient in patients: 
#         print(f"Sending daily reminder to patient : {patient.name} and {patient.email}")

@celery.task
def daily_reminder() : 
    patients = User.query.filter_by(role = "Patient").all()
    for patient in patients : 
        appointments = Appointment.query.filter_by(patient_id = patient.id, status = "SCHEDULED").all()
        for appointment in appointments : 
            print(f"Sending daily reminder to patient : {patient.name} for appointment on {appointment.appointment_datetime}")