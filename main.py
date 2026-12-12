import os
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)

app = FastAPI(title="EduFlow Student CRUD API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def get_db():
    db_path = os.getenv("STUDENT_DB_PATH", "students.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                course TEXT NOT NULL,
                age INTEGER NOT NULL
            )
            """
        )


init_db()


class Student(BaseModel):
    name: str
    email: str
    course: str
    age: int


# Page routes
@app.get("/")
def home_page():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/directory")
def directory_page():
    return FileResponse(BASE_DIR / "directory.html")


@app.get("/add")
def add_page():
    return FileResponse(BASE_DIR / "add.html")


@app.get("/courses")
def courses_page():
    return FileResponse(BASE_DIR / "courses.html")


# API routes (CRUD)
@app.get("/students")
def get_students():
    init_db()
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


@app.get("/students/{student_id}")
def get_student(student_id: int):
    init_db()
    with get_db() as conn:
        row = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return dict(row)


@app.post("/students", status_code=201)
def create_student(student: Student):
    init_db()
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO students (name, email, course, age) VALUES (?, ?, ?, ?)",
            (student.name, student.email, student.course, student.age),
        )
        row = conn.execute("SELECT * FROM students WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return dict(row)


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    init_db()
    with get_db() as conn:
        cursor = conn.execute(
            "UPDATE students SET name = ?, email = ?, course = ?, age = ? WHERE id = ?",
            (student.name, student.email, student.course, student.age, student_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Student not found")
        row = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    return dict(row)


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    init_db()
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted"}
