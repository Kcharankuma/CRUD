
from flask import Flask, request, redirect, render_template_string
import sqlite3

app = Flask(__name__)

DB = "students.db"


# =====================================
# DATABASE CONNECTION
# =====================================

def database():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


# =====================================
# DATABASE CREATION AND MIGRATION
# =====================================

with database() as con:

    con.execute("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            course TEXT NOT NULL
        )
    """)

    columns = [
        row["name"]
        for row in con.execute(
            "PRAGMA table_info(students)"
        ).fetchall()
    ]

    if "email" not in columns:
        con.execute("""
            ALTER TABLE students
            ADD COLUMN email TEXT DEFAULT ''
        """)

    print("Database initialized successfully!")


# =====================================
# HTML AND CSS DESIGN
# =====================================

HTML = """
<!DOCTYPE html>
<html>
<head>

<title>Student Management Dashboard</title>

<meta name="viewport" content="width=device-width, initial-scale=1">

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f1f5f9;
    color: #1e293b;
}

/* Header */

header {
    background: linear-gradient(120deg,#172554,#2563eb);
    color: white;
    padding: 25px 7%;
}

header h1 {
    margin: 0;
    font-size: 28px;
}

header p {
    margin-bottom: 0;
    color: #dbeafe;
}

/* Main container */

.container {
    width: 88%;
    margin: 30px auto;
}

/* Dashboard cards */

.cards {
    display: grid;
    grid-template-columns: repeat(3,1fr);
    gap: 20px;
    margin-bottom: 25px;
}

.card {
    background: white;
    padding: 25px;
    border-radius: 12px;
    box-shadow: 0 3px 12px #0001;
}

.card p {
    color: #64748b;
}

.card h2 {
    color: #2563eb;
    font-size: 30px;
    margin: 5px 0;
}

/* Panels */

.panel {
    background: white;
    padding: 25px;
    border-radius: 12px;
    margin-bottom: 25px;
    box-shadow: 0 3px 12px #0001;
}

.panel h2 {
    margin-top: 0;
}

/* Inputs */

input {
    padding: 12px;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    margin: 5px 0;
    width: 100%;
}

/* Buttons */

button {
    padding: 11px 17px;
    border: none;
    border-radius: 7px;
    cursor: pointer;
    color: white;
    background: #2563eb;
    margin: 3px;
}

button:hover {
    opacity: 0.85;
}

.add-btn {
    background: #2563eb;
}

.update-btn {
    background: #059669;
}

.delete-btn {
    background: #dc2626;
}

/* Table */

.table-container {
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
    background: white;
}

th, td {
    padding: 14px;
    border-bottom: 1px solid #e2e8f0;
    text-align: left;
}

th {
    background: #eff6ff;
    color: #1e40af;
}

/* Search */

.search {
    margin: 10px 0 20px;
}

/* Edit form */

.edit-form {
    min-width: 190px;
}

/* Footer */

footer {
    text-align: center;
    padding: 20px;
    color: #64748b;
}

/* Responsive design */

@media(max-width: 800px) {

    .container {
        width: 94%;
    }

    .cards {
        grid-template-columns: 1fr;
    }

    header h1 {
        font-size: 22px;
    }
}

</style>

</head>

<body>

<header>

<h1>Student Management System</h1>

<p>Manage student information easily</p>

</header>


<div class="container">


<!-- DASHBOARD CARDS -->

<div class="cards">

    <div class="card">
        <p>Total Students</p>
        <h2>{{ total }}</h2>
    </div>

    <div class="card">
        <p>Available Courses</p>
        <h2>{{ courses }}</h2>
    </div>

    <div class="card">
        <p>Application Status</p>
        <h2>Active</h2>
    </div>

</div>


<!-- ADD STUDENT -->

<div class="panel">

<h2>Add New Student</h2>

<form action="/add" method="POST">

    <input
        type="text"
        name="name"
        placeholder="Enter Student Name"
        required
    >

    <input
        type="email"
        name="email"
        placeholder="Enter Email Address"
        required
    >

    <input
        type="text"
        name="course"
        placeholder="Enter Course Name"
        required
    >

    <button class="add-btn" type="submit">
        + Add Student
    </button>

</form>

</div>


<!-- STUDENT RECORDS -->

<div class="panel">

<h2>Student Records</h2>

<form method="GET" action="/">

    <input
        class="search"
        type="text"
        name="q"
        placeholder="Search by name, email or course..."
        value="{{ q }}"
    >

    <button type="submit">Search</button>

    <a href="/" style="text-decoration:none;">
        <button type="button">Reset</button>
    </a>

</form>


<div class="table-container">

<table>

<thead>

<tr>
    <th>ID</th>
    <th>Name</th>
    <th>Email</th>
    <th>Course</th>
    <th>Actions</th>
</tr>

</thead>

<tbody>

{% for s in students %}

<tr>

<td>{{ s.id }}</td>

<td>{{ s.name }}</td>

<td>{{ s.email }}</td>

<td>{{ s.course }}</td>

<td>

    <!-- UPDATE FORM -->

    <form
        class="edit-form"
        action="/update/{{ s.id }}"
        method="POST"
    >

        <input
            type="text"
            name="name"
            value="{{ s.name }}"
            required
        >

        <input
            type="email"
            name="email"
            value="{{ s.email }}"
            required
        >

        <input
            type="text"
            name="course"
            value="{{ s.course }}"
            required
        >

        <button class="update-btn" type="submit">
            Update
        </button>

    </form>


    <!-- DELETE FORM -->

    <form
        action="/delete/{{ s.id }}"
        method="POST"
        onsubmit="return confirm('Are you sure you want to delete this student?')"
    >

        <button class="delete-btn" type="submit">
            Delete
        </button>

    </form>

</td>

</tr>

{% endfor %}

</tbody>

</table>

</div>


{% if not students %}

<p style="text-align:center;color:#64748b;">
    No student records found.
</p>

{% endif %}

</div>

</div>


<footer>

<p>
Student Management System |
Python Flask | SQLite | GitHub
</p>

</footer>

</body>
</html>
"""


# =====================================
# READ OPERATION
# =====================================

@app.route("/")
def home():

    q = request.args.get("q", "").strip()

    with database() as con:

        students = con.execute("""
            SELECT * FROM students
            WHERE name LIKE ?
            OR email LIKE ?
            OR course LIKE ?
            ORDER BY id DESC
        """, (
            f"%{q}%",
            f"%{q}%",
            f"%{q}%"
        )).fetchall()

        total = con.execute("""
            SELECT COUNT(*) FROM students
        """).fetchone()[0]

        courses = con.execute("""
            SELECT COUNT(DISTINCT course)
            FROM students
        """).fetchone()[0]

    return render_template_string(
        HTML,
        students=students,
        total=total,
        courses=courses,
        q=q
    )


# =====================================
# CREATE OPERATION
# =====================================

@app.route("/add", methods=["POST"])
def add():

    name = request.form["name"].strip()
    email = request.form["email"].strip()
    course = request.form["course"].strip()

    if not name or not email or not course:
        return "All fields are required", 400

    with database() as con:

        con.execute("""
            INSERT INTO students(name,email,course)
            VALUES(?,?,?)
        """, (name, email, course))

    return redirect("/")


# =====================================
# UPDATE OPERATION
# =====================================

@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    name = request.form["name"].strip()
    email = request.form["email"].strip()
    course = request.form["course"].strip()

    if not name or not email or not course:
        return "All fields are required", 400

    with database() as con:

        con.execute("""
            UPDATE students
            SET name=?, email=?, course=?
            WHERE id=?
        """, (name, email, course, id))

    return redirect("/")


# =====================================
# DELETE OPERATION
# =====================================

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):

    with database() as con:

        con.execute("""
            DELETE FROM students
            WHERE id=?
        """, (id,))

    return redirect("/")


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":

    print("Starting Student Management System...")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
