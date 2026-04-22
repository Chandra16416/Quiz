from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from models import db, QuizSet, Question
import google.generativeai as genai
import json, os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quizlet.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = "pooja_secret_key"
db.init_app(app)

# Gemini Setup
api_key = os.getenv("GEMINI_API_KEY", "AIzaSyAcUNPGAni4EM5KHM-BcAQgaHFRgm0nRBc")
genai.configure(api_key=api_key)
# Ise use karo (Ye naya, fast aur free tier ke liye best hai)
model = genai.GenerativeModel('gemini-2.5-flash')
@app.route('/')
def index():
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    name = data.get('name')
    if name:
        session['user_name'] = name
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error', 'message': 'Name is required'})

@app.route('/logout')
def logout():
    session.pop('user_name', None)
    return redirect('/')

@app.route('/dashboard')
def dashboard():
    if 'user_name' not in session:
        return redirect('/')
    from models import UserScore
    top_scores = UserScore.query.order_by(UserScore.score.desc()).limit(5).all()
    user_name = session['user_name']
    user_initial = user_name[0].upper() if user_name else 'P'
    return render_template('dashboard.html', leaderboard=top_scores, user_name=user_name, user_initial=user_initial)

@app.route('/loading')
def loading():
    topic = request.args.get('topic')
    source = request.args.get('source', 'search')
    content = request.args.get('content', '')
    return render_template('loading.html', topic=topic, source=source, content=content)

@app.route('/api/submit_score', methods=['POST'])
def submit_score():
    data = request.json
    name = session.get('user_name', 'Anonymous')
    score = data.get('score', 0)
    qid = data.get('qid')
    from models import UserScore, QuizSet
    topic = "General"
    if qid:
        quiz = QuizSet.query.get(qid)
        if quiz:
            topic = quiz.topic_name
    new_score = UserScore(user_name=name, score=score, topic=topic)
    db.session.add(new_score)
    db.session.commit()
    return jsonify({"status": "success"})

@app.route('/api/generate', methods=['POST'])
def generate_quiz_api():
    data = request.json
    topic = data.get('topic')
    source = data.get('source')
    content = data.get('content', '')

    prompt = f"Create a quiz on '{topic if topic else 'this text'}'. Context: {content}. Give 10 MCQs, 3 options each. Format: JSON list of objects with 'question', 'options' (list of 3), and 'answer' (index 0-2). Return ONLY JSON."
    
    try:
        response = model.generate_content(prompt)
        # Cleaning the response text to ensure it's valid JSON
        clean_json = response.text.strip().replace('```json', '').replace('```', '')
        quiz_data = json.loads(clean_json)

        new_quiz = QuizSet(topic_name=topic if topic else "Personalized Quiz", source=source)
        db.session.add(new_quiz)
        db.session.commit()

        for item in quiz_data:
            q = Question(
                quiz_id=new_quiz.id,
                text=item['question'],
                op1=item['options'][0], op2=item['options'][1], op3=item['options'][2],
                correct=item['answer']
            )
            db.session.add(q)
        db.session.commit()

        return jsonify({"status": "success", "quiz_id": new_quiz.id})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route('/quiz/<int:qid>')
def run_quiz(qid):
    questions = Question.query.filter_by(quiz_id=qid).all()
    return render_template('quiz.html', questions=questions, qid=qid)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)