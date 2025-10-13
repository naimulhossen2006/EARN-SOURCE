from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secretkey123"
DB_PATH = "database.db"

# --- Initialize Database ---
def init_db():
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # Users Table
        c.execute("""CREATE TABLE users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT,
                        balance INTEGER DEFAULT 0,
                        refer_count INTEGER DEFAULT 0
                    )""")
        # Tasks Table
        c.execute("""CREATE TABLE tasks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT,
                        code TEXT
                    )""")
        # Add demo user
        c.execute("INSERT INTO users (name) VALUES (?)", ("User1",))
        conn.commit()
        conn.close()

init_db()

# --- Helper ---
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# --- Routes ---

# User Dashboard
@app.route('/')
def index():
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = 1").fetchone()
    tasks = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return render_template("index.html", user=user, tasks=tasks)

# Complete Daily Task
@app.route('/complete_task/<int:task_id>')
def complete_task(task_id):
    conn = get_db_connection()
    conn.execute("UPDATE users SET balance = balance + 5 WHERE id = 1")
    conn.commit()
    conn.close()
    flash("Daily Task Completed! +5 টাকা")
    return redirect(url_for('index'))

# Add Referral
@app.route('/add_referral')
def add_referral():
    conn = get_db_connection()
    conn.execute("UPDATE users SET refer_count = refer_count +1, balance = balance +10 WHERE id = 1")
    conn.commit()
    conn.close()
    flash("Referral Added! +10 টাকা")
    return redirect(url_for('index'))

# Check Withdraw
@app.route('/check_withdraw')
def check_withdraw():
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id=1").fetchone()
    conn.close()
    if user['balance'] >=1000 and user['refer_count'] >=10:
        flash("Withdraw is Active ✅")
    else:
        need_balance = max(0,1000-user['balance'])
        need_refer = max(0,10-user['refer_count'])
        flash(f"Withdraw Not Active ❌\nNeed Balance: {need_balance} টাকা, Need Referrals: {need_refer}")
    return redirect(url_for('index'))

# --- Admin Panel ---
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        code = request.form['code']
        conn.execute("INSERT INTO tasks (name, code) VALUES (?,?)", (name, code))
        conn.commit()
        flash("Task Added!")
        return redirect(url_for('admin'))
    tasks = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return render_template("admin.html", tasks=tasks)

# Delete Task
@app.route('/delete_task/<int:task_id>')
def delete_task(task_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()
    flash("Task Deleted!")
    return redirect(url_for('admin'))

if __name__ == "__main__":
    app.run(debug=True)