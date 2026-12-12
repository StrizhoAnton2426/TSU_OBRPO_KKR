from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    due_time = db.Column(db.DateTime, nullable=False)
    email = db.Column(db.String(120), nullable=False)
    notified = db.Column(db.Boolean, default=False)
    def __repr__(self):
        return f'<Task {self.title}>'