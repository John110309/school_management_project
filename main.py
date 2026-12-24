from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, EmailStr
import sqlite3

connection = sqlite3.connect("school.db")
cursor = connection.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(
        student_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        Class TEXT NOT NULL,
        email TEXT NOT NULL
    )
""")
connection.commit()
connection.close()

app = FastAPI()

class Student(BaseModel):
    student_id: int = Field(gt=0)
    name: str
    age: int = Field(gt=0)
    Class: str
    email: EmailStr

class StudentUpdate(BaseModel):
    name: str | None = None
    age: int | None = Field(default=None, gt=0)
    Class: str | None = None
    email: EmailStr | None = None

@app.post("/students")
def add_student(student: Student):
    connection = sqlite3.connect("school.db")
    cursor = connection.cursor()
    try:
        cursor.execute("""
            INSERT INTO  students(student_id, name, age, Class, email)
            VALUES(?, ?, ?, ?, ?)
        """, (student.student_id, student.name, student.age, student.Class, student.email))
        connection.commit()
        connection.close()
        return {
            "message": "student added successfully",
            "student": student
        }
    
    except sqlite3.IntegrityError:
        connection.close()
        raise HTTPException(
            status_code = 409,
            detail = "student id already exists"
        )

@app.get("/students")
def get_students():
    connection = sqlite3.connect("school.db")
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    connection.close()
    return students

@app.get("/students/{student_id}")
def get_student(student_id: int):
    connection = sqlite3.connect("school.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM students
        WHERE student_id = ?
    """, (student_id, ))
    student = cursor.fetchone()
    connection.close()
    if student is not None:
        return student
    else:
        raise HTTPException(
            status_code = 404,
            detail = "not found"
        )

@app.put("/students/{student_id}")
def update_student(student_id: int, student: StudentUpdate):
    update_data = student.model_dump(exclude_unset=True)
    if update_data != {}:
        connection = sqlite3.connect("school.db")
        cursor = connection.cursor()
        cursor.execute(
            "SELECT * FROM students WHERE student_id = ?",
            (student_id,)
        )
        output = cursor.fetchone()
        if output is not None:
            name = update_data.get("name", output[1])
            age = update_data.get("age", output[2])
            Class = update_data.get("Class", output[3])
            email = update_data.get("email", output[4])
            cursor.execute("""
                UPDATE students
                SET name = ?, age = ?, Class = ?, email = ?
                WHERE student_id = ?
            """, (name, age, Class, email, student_id))
            connection.commit()
            cursor.execute(
                "SELECT * FROM students WHERE student_id = ?",
                (student_id,)
            )
            student_details = cursor.fetchone()
            connection.close()
            return {
                "message": "student updated",
                "student": student_details
            }
        else:
            connection.close()
            raise HTTPException(
                status_code=404,
                detail="student_id is wrong"
            )
    else:
        raise HTTPException(
            status_code=400,
            detail="empty inputs are not accepted"
        )
        
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    connection = sqlite3.connect("school.db")
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id, ))
    student = cursor.fetchone()
    if student is not None:
        cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id, ))
        connection.commit()
        connection.close()
        return {
            "message": "student deleted"
        }
    else:
        connection.close()
        raise HTTPException(
            status_code = 404,
            detail = "data not found"
        )

def get_connection():
    connection = sqlite3.connect("school.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

connection = get_connection()
cursor = connection.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS enrollments(
        enrollment_id INTEGER PRIMARY KEY,
        student_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        FOREIGN KEY(student_id) REFERENCES students(student_id),
        FOREIGN KEY(course_id) REFERENCES courses(course_id),

        UNIQUE(student_id, course_id)
    )
""")
connection.commit()
connection.close()

@app.post("/courses")
def add_enrollment(student_id: int, course_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
    student = cursor.fetchone()
    if student is None:
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    
    cursor.execute("SELECT * FROM courses WHERE course_id = ?", (course_id,))
    course = cursor.fetchone()
    if course is None:
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )
    
    cursor.execute("""
        INSERT INTO enrollments(student_id, course_id)
        VALUES(?, ?)
    """, (student_id, course_id))
    connection.commit()
    connection.close()
    return {
        "message": "Student enrolled in course successfully"
    }

@app.get("/students/{student_id}/courses")
def get_student_courses(student_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
    student = cursor.fetchone()
    if student is None:
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    
    cursor.execute("""
        SELECT courses.course_id, courses.course_name
        FROM enrollments
        JOIN courses
        ON enrollments.course_id = courses.course_id
        WHERE enrollments.student_id = ?
    """, (student_id,))
    courses = cursor.fetchall()
    student_name = student[1]
    connection.close()
    return {
        "student_id": student_id,
        "student_name": student_name,
        "courses": courses
    }

@app.get("/courses/{course_id}/students")
def get_course_students(course_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM courses WHERE course_id = ?", (course_id,))
    course = cursor.fetchone()
    if course is None:
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )
    
    cursor.execute("""
        SELECT students.student_id, students.name
        FROM enrollments
        JOIN students
        ON enrollments.student_id = students.student_id
        WHERE enrollments.course_id = ?
    """, (course_id,))
    students = cursor.fetchall()
    course_name = course[1]
    connection.close()
    return {
        "course_id": course_id,
        "course_name": course_name,
        "students": students
    }
