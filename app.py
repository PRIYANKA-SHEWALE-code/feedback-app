from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'secret123'

# Create DB table
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            rating INTEGER,
            comments TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Home Page
@app.route('/')
def index():
    return render_template('index.html')

# Submit Feedback
@app.route('/submit-feedback', methods=['POST'])
def submit_feedback():
    name = request.form['name']
    email = request.form['email']
    rating = request.form['rating']
    comments = request.form['comments']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO feedback (name, email, rating, comments) VALUES (?, ?, ?, ?)",
              (name, email, rating, comments))
    conn.commit()
    conn.close()

    return redirect('/')

# Admin Dashboard
@app.route('/admin-dashboard')
def admin():
    if not session.get('admin'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM feedback")
    data = c.fetchall()

    c.execute("SELECT COUNT(*) FROM feedback")
    total = c.fetchone()[0]

    c.execute("SELECT AVG(rating) FROM feedback")
    avg = c.fetchone()[0]

    conn.close()

    return render_template('admin.html', data=data, total=total, avg=avg)


# LOGIN ROUTE — MUST BE OUTSIDE
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == '1234':
            session['admin'] = True
            return redirect('/admin-dashboard')
        else:
            return "Invalid Credentials"

    return render_template('login.html')

import csv
from flask import make_response

import csv
import io
from flask import make_response

@app.route('/export-csv')
def export_csv():
    if not session.get('admin'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM feedback")
    data = c.fetchall()
    conn.close()

    # Use StringIO as in-memory file
    si = io.StringIO()
    writer = csv.writer(si)
    writer.writerow(['ID', 'Name', 'Email', 'Rating', 'Comments'])  # headers
    for row in data:
        writer.writerow(row)

    # Create Flask response
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=feedback.csv"
    output.headers["Content-type"] = "text/csv"

    return output


if __name__ == '__main__':
    app.run(debug=True)