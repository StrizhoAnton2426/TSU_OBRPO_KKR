import smtplib
from email.mime.text import MIMEText
from apscheduler.schedulers.background import BackgroundScheduler
from models import db, Task
from datetime import datetime
scheduler = BackgroundScheduler()
scheduler.start()
def send_reminder(task_id, app):
    with app.app_context():
        task = Task.query.get(task_id)
        if not task or task.notified:
            return
        try:
            msg = MIMEText(f"Напоминание: {task.title}\n{task.description or ''}")
            msg['Subject'] = f"Срок задачи: {task.title}"
            msg['From'] = 'noreply@example.com'
            msg['To'] = task.email
            with smtplib.SMTP('localhost', 1025) as server:
                server.send_message(msg)
            task.notified = True
            db.session.commit()
        except Exception as e:
            print(f"Ошибка отправки: {e}")
def schedule_task(task, app):
    scheduler.add_job(
        id=f'task_{task.id}',
        func=send_reminder,
        trigger='date',
        run_date=task.due_time,
        args=[task.id, app],
        replace_existing=True
    )