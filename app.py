from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'studybuddy_secret_key'

# Helper function to connect to our SQLite database
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Automatically set up database tables when the app starts
def init_db():
    conn = get_db_connection()
    with open('schema.sql') as f:
        conn.executescript(f.read())
    conn.close()

# Home page / Login Page
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

# Handle User Sign Up
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if not username or not password:
            flash('All fields are required.')
            return redirect(url_for('register'))
            
        # Hash the password so it's secure
        password_hash = generate_password_hash(password)
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO Users (username, password_hash) VALUES (?, ?)', (username, password_hash))
            conn.commit()
            flash('Account created! Please log in.')
            return redirect(url_for('index'))
        except sqlite3.IntegrityError:
            flash('Username already taken.')
        finally:
            conn.close()
    return render_template('register.html')

# Handle User Login
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM Users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    # Check if user exists and password is correct
    if user and check_password_hash(user['password_hash'], password):
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        return redirect(url_for('dashboard'))
    
    flash('Invalid username or password.')
    return redirect(url_for('index'))

# Logout user
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# User Dashboard (Shows their decks)
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    decks = conn.execute('SELECT * FROM Decks WHERE user_id = ?', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('dashboard.html', decks=decks)

# Create a new flashcard deck
@app.route('/deck/create', methods=['POST'])
def create_deck():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    deck_name = request.form['deck_name']
    if deck_name:
        conn = get_db_connection()
        conn.execute('INSERT INTO Decks (user_id, deck_name) VALUES (?, ?)', (session['user_id'], deck_name))
        conn.commit()
        conn.close()
    return redirect(url_for('dashboard'))



@app.route('/deck/<int:deck_id>')
def view_deck(deck_id):
    if 'user_id' not in session:
        return redirect(url_for('index'))

    conn = get_db_connection()
    try:
        deck = conn.execute('SELECT * FROM Decks WHERE deck_id = ?', (deck_id,)).fetchone()
        cards = conn.execute('SELECT * FROM Cards WHERE deck_id = ?', (deck_id,)).fetchall()
    finally:
        conn.close()

    if deck is None:
        flash('Deck not found.')
        return redirect(url_for('dashboard'))

    return render_template('deck.html', deck=deck, cards=cards)


@app.route('/deck/<int:deck_id>/add_card', methods=['POST'])
def add_card(deck_id):
    if 'user_id' not in session:
        return redirect(url_for('index'))

    front = request.form.get('front', '').strip()
    back = request.form.get('back', '').strip()

    if front and back:
        conn = get_db_connection()
        try:
            conn.execute(
                'INSERT INTO Cards (deck_id, front_text, back_text) VALUES (?, ?, ?)',
                (deck_id, front, back)
            )
            conn.commit()
            flash('Card added!')
        finally:
            conn.close()

    return redirect(url_for('view_deck', deck_id=deck_id))

# Quiz Mode (Test yourself on cards)
@app.route('/deck/<int:deck_id>/quiz', methods=['GET', 'POST'])
def quiz(deck_id):
    if 'user_id' not in session:
        return redirect(url_for('index'))

    conn = get_db_connection()
    try:
        cards = conn.execute('SELECT * FROM Cards WHERE deck_id = ?', (deck_id,)).fetchall()

        if request.method == 'POST':
            card_id = request.form.get('card_id')
            result = request.form.get('result')
            current_index = request.form.get('index', 0, type=int)

            if card_id and result in ('correct', 'incorrect'):
                is_correct = 1 if result == 'correct' else 0
                conn.execute(
                    'INSERT INTO Attempts (card_id, is_correct) VALUES (?, ?)',
                    (card_id, is_correct)
                )
                conn.commit()

            return redirect(url_for('quiz', deck_id=deck_id, index=current_index + 1))

        index = request.args.get('index', 0, type=int)
    finally:
        conn.close()

    return render_template('quiz.html', deck_id=deck_id, cards=cards, index=index)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)