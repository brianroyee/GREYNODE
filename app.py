import os
import json
import uuid
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'default_dev_key')
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'password')

SESSION_FILE = '/tmp/sessions.json' if os.environ.get('VERCEL', False) else 'sessions.json'

def load_sessions():
    try:
        with open(SESSION_FILE, 'r') as f:
            return json.load(f)
    except:
        return []

def save_sessions(sessions):
    try:
        with open(SESSION_FILE, 'w') as f:
            json.dump(sessions, f, indent=2)
    except Exception as e:
        print(f"Failed to save sessions: {e}")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/mission')
def mission():
    return render_template('mission.html')

@app.route('/education')
def education():
    sessions = load_sessions()
    return render_template('education.html', sessions=sessions)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form.get('username') == ADMIN_USERNAME and request.form.get('password') == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        return render_template('login.html', error=True)
    return render_template('login.html', error=False)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

@app.route('/admin')
def admin():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    sessions = load_sessions()
    return render_template('admin.html', sessions=sessions)

@app.route('/admin/add', methods=['POST'])
def admin_add():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    sessions = load_sessions()
    new_session = {
        'id': str(uuid.uuid4()),
        'title': request.form['title'],
        'date': request.form['date'],
        'format': request.form['format'],
        'status': request.form['status'],
        'color': request.form['color'],
        'description': request.form['description']
    }
    sessions.append(new_session)
    save_sessions(sessions)
    return redirect(url_for('admin'))

@app.route('/admin/delete/<session_id>', methods=['POST'])
def admin_delete(session_id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    sessions = load_sessions()
    sessions = [s for s in sessions if s['id'] != session_id]
    save_sessions(sessions)
    return redirect(url_for('admin'))

@app.route('/donate')
def donate():
    return render_template('donate.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
