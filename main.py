import os
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Simple Student CRUD API")

# Allow frontend (even if opened from another port) to call this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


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


@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "index.html")


# READ all students
@app.get("/students")
def get_students():
    init_db()
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


# CREATE a student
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


# UPDATE a student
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


# DELETE a student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    init_db()
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted"}
