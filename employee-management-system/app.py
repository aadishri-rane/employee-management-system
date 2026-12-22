import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-development-secret")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "employee_management"),
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def init_db():
    """Create the database tables and a demo admin account if they don't exist."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(120) NOT NULL UNIQUE,
            department VARCHAR(80) NOT NULL,
            job_title VARCHAR(100) NOT NULL,
            salary DECIMAL(10,2) NOT NULL DEFAULT 0,
            date_joined DATE NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(80) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL
        )
    """)
    username = os.getenv("ADMIN_USERNAME", "admin")
    password = os.getenv("ADMIN_PASSWORD", "admin123")
    cur.execute("SELECT id FROM users WHERE username=%s", (username,))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (username, generate_password_hash(password))
        )
    conn.commit()
    cur.close()
    conn.close()

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    search = request.args.get("search", "").strip()
    department = request.args.get("department", "").strip()
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT COUNT(*) AS total FROM employees")
    total = cur.fetchone()["total"]
    cur.execute("SELECT COUNT(DISTINCT department) AS total FROM employees")
    departments_count = cur.fetchone()["total"]
    query = "SELECT * FROM employees WHERE 1=1"
    params = []
    if search:
        query += " AND (name LIKE %s OR email LIKE %s OR job_title LIKE %s)"
        term = f"%{search}%"
        params.extend([term, term, term])
    if department:
        query += " AND department=%s"
        params.append(department)
    query += " ORDER BY id DESC"
    cur.execute(query, tuple(params))
    employees = cur.fetchall()
    cur.execute("SELECT DISTINCT department FROM employees ORDER BY department")
    departments = [row["department"] for row in cur.fetchall()]
    cur.close()
    conn.close()
    return render_template("dashboard.html", employees=employees, total=total,
                           departments_count=departments_count, departments=departments,
                           search=search, selected_department=department)

@app.route("/employees/add", methods=["GET", "POST"])
@login_required
def add_employee():
    if request.method == "POST":
        data = employee_form_data()
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""INSERT INTO employees
                (name,email,department,job_title,salary,date_joined)
                VALUES (%s,%s,%s,%s,%s,%s)""", data)
            conn.commit()
            cur.close()
            conn.close()
            flash("Employee added successfully.", "success")
            return redirect(url_for("dashboard"))
        except Error as exc:
            flash("Could not add employee. Check that the email is unique and database is running.", "error")
    return render_template("employee_form.html", employee=None, page_title="Add employee")

@app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
@login_required
def edit_employee(employee_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM employees WHERE id=%s", (employee_id,))
    employee = cur.fetchone()
    cur.close()
    conn.close()
    if not employee:
        flash("Employee not found.", "error")
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        data = employee_form_data()
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""UPDATE employees SET name=%s,email=%s,department=%s,
            job_title=%s,salary=%s,date_joined=%s WHERE id=%s""", data + (employee_id,))
        conn.commit()
        cur.close()
        conn.close()
        flash("Employee updated successfully.", "success")
        return redirect(url_for("dashboard"))
    return render_template("employee_form.html", employee=employee, page_title="Edit employee")

@app.route("/employees/<int:employee_id>/delete", methods=["POST"])
@login_required
def delete_employee(employee_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE id=%s", (employee_id,))
    conn.commit()
    cur.close()
    conn.close()
    flash("Employee deleted.", "success")
    return redirect(url_for("dashboard"))

def employee_form_data():
    return (
        request.form.get("name", "").strip(),
        request.form.get("email", "").strip().lower(),
        request.form.get("department", "").strip(),
        request.form.get("job_title", "").strip(),
        request.form.get("salary", "0").strip() or "0",
        request.form.get("date_joined", "").strip()
    )

if __name__ == "__main__":
    try:
        init_db()
        print("Database ready. Demo login: admin / admin123 (change before real use).")
        app.run(debug=True)
    except Error as exc:
        print("Database connection failed:", exc)
        print("Check MySQL is running and your .env settings are correct.")
