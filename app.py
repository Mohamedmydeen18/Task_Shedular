from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime


app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('tasks.db')
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            date TEXT,
            time TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)
    conn.commit()
    conn.close()


create_table()

@app.route("/")
def index():
    conn = get_db_connection()
    tasks = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()

    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    reminders = []
    for task in tasks:
        task_time = f"{task['date']} {task['time']}"
        if task_time <= now and task["status"] == "Pending":
            reminders.append(task["task"])

    return render_template(
        "index.html",
        tasks=tasks,
        reminders=reminders
    )

@app.route("/add", methods=["POST"])
def add_task():
    task = request.form["task"]
    date = request.form["date"]
    time = request.form["time"]

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO tasks (task, date, time, status) VALUES (?, ?, ?, ?)",
        (task, date, time, "Pending")
    )
    conn.commit()
    conn.close()
    return redirect("/")



@app.route("/delete/<int:id>")
def delete_task(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/complete/<int:id>")
def complete_task(id):
    conn = get_db_connection()
    conn.execute(
        "UPDATE tasks SET status='Completed' WHERE id=?",
        (id,)
    )
    conn.commit()
    conn.close()
    return redirect("/")


if __name__ == "__main__":
    app.run()

