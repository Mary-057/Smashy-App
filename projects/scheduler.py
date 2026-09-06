from importlib import import_module
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

def check_task_deadlines():
    from .models import Task
    
    now = timezone.now()
    
    # Range for 24h checks (between 23:55 and 24:05 from now)
    start_24h = now + timedelta(hours=23, minutes=55)
    end_24h = now + timedelta(hours=24, minutes=5)
    
    # Tasks due in exactly 24 hours that haven't been completed or reminded
    tasks_24h = Task.objects.filter(
        status='Pending',
        due_date__gte=start_24h,
        due_date__lte=end_24h,
        reminder_sent_24h=False
    )
    
    for task in tasks_24h:
        owner = task.project.workspace.owner.email
        send_mail(
            subject=f"Reminder: Task '{task.title}' is due in 24 Hours",
            message=f"Hello,\n\nThis is an automated reminder that the task '{task.title}' in project '{task.project.name}' is due on {task.due_date.strftime('%Y-%m-%d %H:%M')}.\n\nPlease ensure it gets completed on time!",
            from_email='noreply@smashyproject.com',
            recipient_list=[owner],
            fail_silently=False,
        )
        task.reminder_sent_24h = True
        task.save()
        logger.info(f"Sent 24h reminder for task {task.id}")
        
    # Range for 1h checks (between 55m and 65m from now)
    start_1h = now + timedelta(minutes=55)
    end_1h = now + timedelta(minutes=65)
    
    tasks_1h = Task.objects.filter(
        status='Pending',
        due_date__gte=start_1h,
        due_date__lte=end_1h,
        reminder_sent_1h=False
    )
    
    for task in tasks_1h:
        owner = task.project.workspace.owner.email
        send_mail(
            subject=f"URGENT: Task '{task.title}' is due in 1 Hour!",
            message=f"Hello,\n\nThis is an urgent automated reminder that the task '{task.title}' in project '{task.project.name}' is due VERY SOON on {task.due_date.strftime('%Y-%m-%d %H:%M')}.\n\nTime is running out!",
            from_email='noreply@smashyproject.com',
            recipient_list=[owner],
            fail_silently=False,
        )
        task.reminder_sent_1h = True
        task.save()
        logger.info(f"Sent 1h reminder for task {task.id}")

def start():
    try:
        BackgroundScheduler = import_module(
            'apscheduler.schedulers.background'
        ).BackgroundScheduler
    except ImportError as exc:
        raise RuntimeError(
            'APScheduler is required to start the task scheduler. '
            'Install it with: pip install APScheduler'
        ) from exc

    scheduler = BackgroundScheduler()
    # Run every 5 minutes to catch tasks falling into the 10-minute windows
    scheduler.add_job(check_task_deadlines, 'interval', minutes=5)
    scheduler.start()
    logger.info("APScheduler started successfully")
