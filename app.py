import json
import os
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'super-secret-key'

LEADERBOARD_FILE = "leaderboard.json"

# Load leaderboard from file (or create empty list if file doesn't exist)
def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, "r") as file:
            return json.load(file)
    return []

def save_leaderboard(data):
    with open(LEADERBOARD_FILE, "w") as file:
        json.dump(data, file)

questions = [
    {"question": "Where meals are planned and secrets are stored, A painting hangs near food once adored. Colors may fade, but stories remain, Scan where the wall meets the grain. Let the time tell the answer.", "answer": "10:10"},
    {"question": "With veins of wire and a mind of code, A memory pinned where triumphs are showed. By Inker's own hand, my purpose bestowed, The first of the clones to follow this road.see through me to and name what u see", "answer": "wall-e"},
    {"question": "The bird upon the branch is just a guide, The real secret is seen only through... The key is one who is first among us eight, and who is called yesterday.", "answer": "mercury"},
    {"question": "I am the one who shows the path to both male and female, yet through a lens, a hero's true name I release.", "answer": "tony stark"},
]

@app.route('/')
def login():
    return render_template("login.html")

@app.route('/start', methods=['POST'])
def start():
    session['player_name'] = request.form['player_name']
    session['q_index'] = 0
    return redirect(url_for('question'))

@app.route('/question')
def question():
    current_index = session.get('q_index', 0)
    if current_index >= len(questions):
        return redirect(url_for('win'))  # Redirect to win if already finished
    question = questions[current_index]["question"]
    question_number = current_index + 1
    player_name = session.get("player_name", "Player")
    show_welcome = (current_index == 0)
    return render_template("question.html", question=question, question_number=question_number, name=player_name, show_welcome=show_welcome)

@app.route('/check', methods=['POST'])
def check():
    answer = request.form['answer'].strip().lower()
    current_index = session.get('q_index', 0)
    correct_answer = questions[current_index]['answer'].strip().lower()

    if answer == correct_answer:
        session['q_index'] = current_index + 1
        if session['q_index'] >= len(questions):
            return redirect(url_for('win'))
        return render_template("congrats.html", name=session.get("player_name", ""))
    else:
        message = "❌ Incorrect. Try again!"
        return render_template("question.html", 
                               question=questions[current_index]["question"],
                               message=message,
                               question_number=current_index + 1)

@app.route('/scan')
def scan():
    return render_template("scan.html")

@app.route('/win')
def win():
    player_name = session.get("player_name", "Unknown")

    # Load, update, and save leaderboard
    leaderboard = load_leaderboard()
    if player_name not in leaderboard:
        leaderboard.append(player_name)
        save_leaderboard(leaderboard)

    return render_template("win.html", name=player_name)

@app.route('/show_leaderboard')
def show_leaderboard():
    try:
        with open("leaderboard.json", "r") as f:
            leaderboard = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        leaderboard = []

    return render_template("leaderboard.html", leaderboard=leaderboard)

if __name__ == '__main__':
    app.run(debug=True)
