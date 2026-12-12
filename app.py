from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Task
from scheduler import schedule_task
from datetime import datetime
import os
from flask_wtf.csrf import CSRFProtect
from flask_talisman import Talisman

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///reminders.db'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
if not app.config['SECRET_KEY']:
    raise ValueError("Переменная окружения SECRET_KEY не установлена")
db.init_app(app)
csrf = CSRFProtect(app)
csp = {
    'default-src': '\'self\'',
    'frame-ancestors': '\'self\'',
    'form-action': '\'self\'',
    'base-uri': '\'self\''
}
Talisman(app, force_https=False, content_security_policy=csp)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    tasks = Task.query.order_by(Task.due_time).all()
    return render_template('index.html', tasks=tasks)

@app.route('/create', methods=['GET', 'POST'])
def create_task():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description', '')
        due_str = request.form.get('due_time')
        email = request.form.get('email')
        if not title or not due_str or not email:
            flash('Заполните все обязательные поля', 'error')
            return redirect(url_for('create_task'))
        try:
            due_time = datetime.strptime(due_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Неверный формат даты и времени', 'error')
            return redirect(url_for('create_task'))
        task = Task(title=title, description=description, due_time=due_time, email=email)
        db.session.add(task)
        db.session.commit()
        schedule_task(task, app)
        return redirect(url_for('index'))
    return render_template('create_task.html')

@app.route('/search')
def search_tasks():
    query = request.args.get('q', '')
    if query:
        tasks = Task.query.filter(Task.title.contains(query)).all()
    else:
        tasks = []
    return render_template('search.html', tasks=tasks, query=query)

@app.after_request
def add_security_headers(response):
    response.headers['Content-Security-Policy'] = (
    "default-src 'self'; "
    "frame-ancestors 'self'; "
    "form-action 'self'; "
    "base-uri 'self'"
    )
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Server'] = 'WebServer'
    return response

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return "Внутренняя ошибка сервера, попробуйте позже", 500

@app.errorhandler(404)
def not_found(e):
    return "Страница не найдена", 404

if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', '0') == '1'
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    app.run(debug=debug_mode, host=host)