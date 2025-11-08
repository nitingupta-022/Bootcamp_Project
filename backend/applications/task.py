from .worker import celery
from celery.schedules import crontab

@celery.on_after_configure.connect 
def setup_periodic_tasks(sender, **kwargs) : 
    # Calls test('hello') every 10 seconds
    sender.add_periodic_task(10.0, test.s('hello'), name = 'add every 10')

    # Calls test('world') every 30 seconds
    # It uses the same signature of previous task, an explicit name is defined to avoid this task replacing the previous one defined.
    sender.add_periodic_task(30.0, test.s('world'), name = 'add every 30 seconds')

    # Executes every Monday morning at 7:30 a.m.
    sender.add_periodic_task(
        crontab(hour = 3, minute = 40), 
        test.s('Happy Mondays!')
    )

@celery.task 
def test(arg) : 
    print(arg) 

