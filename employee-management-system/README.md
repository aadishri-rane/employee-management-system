# PeopleDesk – Employee Management System

A Flask + MySQL web application for managing employee records. Built as a beginner full-stack portfolio project.

## Features
- Admin login with hashed password storage
- Dashboard showing employee and department counts
- Create, read, update and delete employee records (CRUD)
- Search by employee name, email or job title
- Filter by department
- Responsive HTML/CSS interface
- Parameterized SQL queries

## Tech stack
Python, Flask, MySQL, HTML, CSS, Jinja2.

## Run locally (Windows / macOS / Linux)

1. Install Python 3.10+ and MySQL Server. Start the MySQL service.
2. Create a database:
   ```sql
   CREATE DATABASE employee_management;
   ```
3. Open this project folder in a terminal and create a virtual environment:
   ```bash
   python -m venv .venv
   ```
   Windows:
   ```bash
   .venv\\Scripts\\activate
   ```
   macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and update `DB_PASSWORD` with your local MySQL password. Set a unique `SECRET_KEY` and `ADMIN_PASSWORD`.
6. Start the app:
   ```bash
   python app.py
   ```
7. Open http://127.0.0.1:5000

The app creates the `employees` and `users` tables on first launch. The default demo login is `admin` / `admin123` only if you have not configured `ADMIN_USERNAME` and `ADMIN_PASSWORD` in `.env`. Change these values before using the app beyond a local demo.

## Database design
- `users`: admin account and password hash
- `employees`: name, email, department, job title, salary and joining date

## Notes
This is an educational portfolio project, not a production HR system. For production use, add CSRF protection, role-based access control, audit logging, stronger validation, migrations, and deployment hardening.
