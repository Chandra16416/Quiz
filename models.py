from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class QuizSet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic_name = db.Column(db.String(100), nullable=False)
    source = db.Column(db.String(50)) # 'search', 'image', or 'text'
    questions = db.relationship('Question', backref='quiz_set', lazy=True)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz_set.id'), nullable=False)
    text = db.Column(db.String(500), nullable=False)
    op1 = db.Column(db.String(200), nullable=False)
    op2 = db.Column(db.String(200), nullable=False)
    op3 = db.Column(db.String(200), nullable=False)
    correct = db.Column(db.Integer, nullable=False) # 0, 1, or 2

class UserScore(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_name = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    topic = db.Column(db.String(100))