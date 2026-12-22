-- Database schema for the Smart Student Management System (SQLite)
-- Make sure PRAGMA foreign_keys = ON is executed on every connection.

CREATE TABLE IF NOT EXISTS students (
    student_id  TEXT PRIMARY KEY,
    first_name  TEXT NOT NULL,
    last_name   TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    phone       TEXT,
    department  TEXT NOT NULL,
    level       INTEGER NOT NULL CHECK (level BETWEEN 1 AND 4),
    status      TEXT NOT NULL DEFAULT 'Active'
                CHECK (status IN ('Active', 'Inactive', 'Graduated')),
    created_at  TEXT NOT NULL DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS courses (
    course_code TEXT PRIMARY KEY,
    course_name TEXT NOT NULL,
    department  TEXT NOT NULL,
    credits     INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 6),
    instructor  TEXT NOT NULL,
    semester    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    TEXT NOT NULL,
    course_code   TEXT NOT NULL,
    semester      TEXT NOT NULL,
    enrolled_at   TEXT NOT NULL DEFAULT (date('now')),
    UNIQUE (student_id, course_code, semester),
    FOREIGN KEY (student_id)  REFERENCES students(student_id)  ON DELETE CASCADE,
    FOREIGN KEY (course_code) REFERENCES courses(course_code)  ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS grades (
    grade_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    enrollment_id INTEGER NOT NULL UNIQUE,
    midterm       REAL NOT NULL DEFAULT 0 CHECK (midterm BETWEEN 0 AND 40),
    final_exam    REAL NOT NULL DEFAULT 0 CHECK (final_exam BETWEEN 0 AND 60),
    total_score   REAL NOT NULL DEFAULT 0 CHECK (total_score BETWEEN 0 AND 100),
    letter_grade  TEXT NOT NULL,
    gpa_points    REAL NOT NULL CHECK (gpa_points BETWEEN 0.0 AND 4.0),
    updated_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (enrollment_id) REFERENCES enrollments(enrollment_id) ON DELETE CASCADE
);
