"""Business logic and parameterized SQLite CRUD operations."""

import sqlite3
from typing import Optional

from database import DatabaseManager, logger
from models import (
    Course,
    DatabaseError,
    GradeRecord,
    Student,
    ValidationError,
    score_to_grade,
    standing_from_gpa,
)
import validators


class StudentService:
    """Handles student registration, updates, deletion, and searching."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def _row_to_student(self, row: sqlite3.Row) -> Student:
        return Student(
            student_id=row["student_id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            phone=row["phone"] or "",
            department=row["department"],
            level=row["level"],
            status=row["status"],
            created_at=row["created_at"],
        )

    def suggest_next_id(self, year: str = "2026") -> str:
        """Suggest the next free student ID for the given intake year."""
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT student_id FROM students WHERE student_id LIKE ?",
                (f"{year}%",),
            ).fetchall()
        existing_ids = {row["student_id"] for row in rows}
        seq = 1
        while f"{year}{seq:03d}" in existing_ids:
            seq += 1
        return f"{year}{seq:03d}"

    def add_student(
        self,
        student_id: str,
        first_name: str,
        last_name: str,
        email: str,
        phone: str,
        department: str,
        level,
        status: str = "Active",
    ) -> Student:
        student = Student(
            student_id=validators.validate_student_id(student_id),
            first_name=validators.validate_name(first_name, "First name"),
            last_name=validators.validate_name(last_name, "Last name"),
            email=validators.validate_email(email),
            phone=validators.validate_phone(phone),
            department=validators.validate_department(department),
            level=validators.validate_level(level),
            status=validators.validate_status(status),
        )

        try:
            with self.db.connect() as conn:
                conn.execute(
                    """
                    INSERT INTO students
                        (student_id, first_name, last_name, email, phone, department, level, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        student.student_id,
                        student.first_name,
                        student.last_name,
                        student.email,
                        student.phone,
                        student.department,
                        student.level,
                        student.status,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            msg = str(exc).lower()
            if "student_id" in msg or "primary key" in msg:
                raise ValidationError(f"Student ID '{student.student_id}' already exists.") from exc
            if "email" in msg:
                raise ValidationError(f"Email '{student.email}' is already registered.") from exc
            raise ValidationError("Duplicate student record.") from exc
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not save student: {exc}") from exc

        return student

    def get_student(self, student_id: str) -> Optional[Student]:
        cleaned = student_id.strip().upper()
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM students WHERE student_id = ?",
                (cleaned,),
            ).fetchone()
        return self._row_to_student(row) if row else None

    def list_students(
        self,
        search_text: str = "",
        department: str = "All",
        status: str = "All",
    ) -> list[Student]:
        query = "SELECT * FROM students WHERE 1=1"
        params: list = []

        term = search_text.strip()
        if term:
            like = f"%{term}%"
            query += (
                " AND (student_id LIKE ? OR first_name LIKE ? OR last_name LIKE ?"
                " OR (first_name || ' ' || last_name) LIKE ? OR email LIKE ?)"
            )
            params.extend([like, like, like, like, like])

        if department and department != "All":
            query += " AND department = ?"
            params.append(department)

        if status and status != "All":
            query += " AND status = ?"
            params.append(status)

        query += " ORDER BY student_id ASC"

        try:
            with self.db.connect() as conn:
                rows = conn.execute(query, params).fetchall()
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not load students: {exc}") from exc

        return [self._row_to_student(r) for r in rows]

    def update_student(
        self,
        student_id: str,
        first_name: str,
        last_name: str,
        email: str,
        phone: str,
        department: str,
        level,
        status: str,
    ) -> Student:
        sid = validators.validate_student_id(student_id)
        if not self.get_student(sid):
            raise ValidationError(f"Student '{sid}' was not found.")

        student = Student(
            student_id=sid,
            first_name=validators.validate_name(first_name, "First name"),
            last_name=validators.validate_name(last_name, "Last name"),
            email=validators.validate_email(email),
            phone=validators.validate_phone(phone),
            department=validators.validate_department(department),
            level=validators.validate_level(level),
            status=validators.validate_status(status),
        )

        try:
            with self.db.connect() as conn:
                conn.execute(
                    """
                    UPDATE students
                    SET first_name = ?, last_name = ?, email = ?, phone = ?,
                        department = ?, level = ?, status = ?
                    WHERE student_id = ?
                    """,
                    (
                        student.first_name,
                        student.last_name,
                        student.email,
                        student.phone,
                        student.department,
                        student.level,
                        student.status,
                        student.student_id,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            if "email" in str(exc).lower():
                raise ValidationError(f"Email '{student.email}' is already used by another student.") from exc
            raise ValidationError("Update conflicts with an existing record.") from exc
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not update student: {exc}") from exc

        return student

    def delete_student(self, student_id: str) -> None:
        sid = student_id.strip().upper()
        try:
            with self.db.connect() as conn:
                cur = conn.execute("DELETE FROM students WHERE student_id = ?", (sid,))
                if cur.rowcount == 0:
                    raise ValidationError(f"Student '{sid}' does not exist.")
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not delete student: {exc}") from exc

    def existing_emails_and_ids(self) -> tuple[set[str], set[str]]:
        """Return sets of existing student IDs and emails for fast duplicate checks."""
        with self.db.connect() as conn:
            rows = conn.execute("SELECT student_id, email FROM students").fetchall()
        ids = {row["student_id"].upper() for row in rows}
        emails = {row["email"].lower() for row in rows}
        return ids, emails


class CourseService:
    """Handles course catalog CRUD operations."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def _row_to_course(self, row: sqlite3.Row) -> Course:
        return Course(
            course_code=row["course_code"],
            course_name=row["course_name"],
            department=row["department"],
            credits=row["credits"],
            instructor=row["instructor"],
            semester=row["semester"],
        )

    def add_course(
        self,
        course_code: str,
        course_name: str,
        department: str,
        credits,
        instructor: str,
        semester: str,
    ) -> Course:
        course = Course(
            course_code=validators.validate_course_code(course_code),
            course_name=validators.validate_course_name(course_name),
            department=validators.validate_department(department),
            credits=validators.validate_credits(credits),
            instructor=validators.validate_course_name(instructor) if "." in instructor else validators.validate_name(instructor, "Instructor name"),
            semester=validators.validate_semester(semester),
        )

        try:
            with self.db.connect() as conn:
                conn.execute(
                    """
                    INSERT INTO courses
                        (course_code, course_name, department, credits, instructor, semester)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        course.course_code,
                        course.course_name,
                        course.department,
                        course.credits,
                        course.instructor,
                        course.semester,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ValidationError(f"Course code '{course.course_code}' already exists.") from exc
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not save course: {exc}") from exc

        return course

    def get_course(self, course_code: str) -> Optional[Course]:
        code = course_code.strip().upper()
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM courses WHERE course_code = ?",
                (code,),
            ).fetchone()
        return self._row_to_course(row) if row else None

    def list_courses(self, search_text: str = "", department: str = "All") -> list[Course]:
        query = "SELECT * FROM courses WHERE 1=1"
        params: list = []

        term = search_text.strip()
        if term:
            like = f"%{term}%"
            query += " AND (course_code LIKE ? OR course_name LIKE ? OR instructor LIKE ?)"
            params.extend([like, like, like])

        if department and department != "All":
            query += " AND department = ?"
            params.append(department)

        query += " ORDER BY course_code ASC"

        try:
            with self.db.connect() as conn:
                rows = conn.execute(query, params).fetchall()
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not load courses: {exc}") from exc

        return [self._row_to_course(r) for r in rows]

    def update_course(
        self,
        course_code: str,
        course_name: str,
        department: str,
        credits,
        instructor: str,
        semester: str,
    ) -> Course:
        code = validators.validate_course_code(course_code)
        if not self.get_course(code):
            raise ValidationError(f"Course '{code}' was not found.")

        course = Course(
            course_code=code,
            course_name=validators.validate_course_name(course_name),
            department=validators.validate_department(department),
            credits=validators.validate_credits(credits),
            instructor=validators.validate_course_name(instructor) if "." in instructor else validators.validate_name(instructor, "Instructor name"),
            semester=validators.validate_semester(semester),
        )

        try:
            with self.db.connect() as conn:
                conn.execute(
                    """
                    UPDATE courses
                    SET course_name = ?, department = ?, credits = ?, instructor = ?, semester = ?
                    WHERE course_code = ?
                    """,
                    (
                        course.course_name,
                        course.department,
                        course.credits,
                        course.instructor,
                        course.semester,
                        course.course_code,
                    ),
                )
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not update course: {exc}") from exc

        return course

    def delete_course(self, course_code: str) -> None:
        code = course_code.strip().upper()
        try:
            with self.db.connect() as conn:
                cur = conn.execute("DELETE FROM courses WHERE course_code = ?", (code,))
                if cur.rowcount == 0:
                    raise ValidationError(f"Course '{code}' does not exist.")
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not delete course: {exc}") from exc

    def enrollment_counts(self) -> dict[str, int]:
        """Map each course code to the number of students enrolled in it."""
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT course_code, COUNT(*) AS total
                FROM enrollments
                GROUP BY course_code
                """
            ).fetchall()
        return {row["course_code"]: row["total"] for row in rows}


class EnrollmentService:
    """Handles student course enrollments and grade recording."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def enroll_student(self, student_id: str, course_code: str, semester: str) -> int:
        sid = validators.validate_student_id(student_id)
        code = validators.validate_course_code(course_code)
        sem = validators.validate_semester(semester)

        try:
            with self.db.connect() as conn:
                if not conn.execute("SELECT 1 FROM students WHERE student_id = ?", (sid,)).fetchone():
                    raise ValidationError(f"Student '{sid}' does not exist.")
                if not conn.execute("SELECT 1 FROM courses WHERE course_code = ?", (code,)).fetchone():
                    raise ValidationError(f"Course '{code}' does not exist.")

                cur = conn.execute(
                    """
                    INSERT INTO enrollments (student_id, course_code, semester)
                    VALUES (?, ?, ?)
                    """,
                    (sid, code, sem),
                )
                return int(cur.lastrowid)
        except sqlite3.IntegrityError as exc:
            raise ValidationError(
                f"Student '{sid}' is already enrolled in '{code}' for {sem}."
            ) from exc
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not enroll student: {exc}") from exc

    def drop_enrollment(self, enrollment_id: int) -> None:
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    "DELETE FROM enrollments WHERE enrollment_id = ?",
                    (int(enrollment_id),),
                )
                if cur.rowcount == 0:
                    raise ValidationError("Selected enrollment was not found.")
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not remove enrollment: {exc}") from exc

    def save_grade(self, enrollment_id: int, midterm_raw, final_raw) -> GradeRecord:
        midterm, final_exam = validators.validate_scores(midterm_raw, final_raw)
        record = GradeRecord(enrollment_id=int(enrollment_id), midterm=midterm, final_exam=final_exam)
        letter, points = score_to_grade(record.total_score)

        try:
            with self.db.connect() as conn:
                exists = conn.execute(
                    "SELECT 1 FROM enrollments WHERE enrollment_id = ?",
                    (record.enrollment_id,),
                ).fetchone()
                if not exists:
                    raise ValidationError("Enrollment record does not exist.")

                conn.execute(
                    """
                    INSERT INTO grades
                        (enrollment_id, midterm, final_exam, total_score, letter_grade, gpa_points, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, datetime('now', 'localtime'))
                    ON CONFLICT(enrollment_id) DO UPDATE SET
                        midterm = excluded.midterm,
                        final_exam = excluded.final_exam,
                        total_score = excluded.total_score,
                        letter_grade = excluded.letter_grade,
                        gpa_points = excluded.gpa_points,
                        updated_at = excluded.updated_at
                    """,
                    (
                        record.enrollment_id,
                        record.midterm,
                        record.final_exam,
                        record.total_score,
                        letter,
                        points,
                    ),
                )
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not save grade: {exc}") from exc

        return record

    def list_enrollments(
        self,
        search_text: str = "",
        course_code: str = "All",
        semester: str = "All",
    ) -> list[dict]:
        query = """
            SELECT
                e.enrollment_id,
                e.student_id,
                s.first_name || ' ' || s.last_name AS student_name,
                e.course_code,
                c.course_name,
                c.credits,
                e.semester,
                g.midterm,
                g.final_exam,
                g.total_score,
                g.letter_grade,
                g.gpa_points
            FROM enrollments e
            JOIN students s ON s.student_id = e.student_id
            JOIN courses c ON c.course_code = e.course_code
            LEFT JOIN grades g ON g.enrollment_id = e.enrollment_id
            WHERE 1=1
        """
        params: list = []

        term = search_text.strip()
        if term:
            like = f"%{term}%"
            query += (
                " AND (e.student_id LIKE ? OR (s.first_name || ' ' || s.last_name) LIKE ?"
                " OR e.course_code LIKE ? OR c.course_name LIKE ?)"
            )
            params.extend([like, like, like, like])

        if course_code and course_code != "All":
            query += " AND e.course_code = ?"
            params.append(course_code)

        if semester and semester != "All":
            query += " AND e.semester = ?"
            params.append(semester)

        query += " ORDER BY e.semester DESC, e.student_id ASC, e.course_code ASC"

        try:
            with self.db.connect() as conn:
                rows = conn.execute(query, params).fetchall()
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not load enrollments: {exc}") from exc

        return [dict(row) for row in rows]

    def get_student_courses_and_grades(self, student_id: str) -> list[dict]:
        sid = student_id.strip().upper()
        try:
            with self.db.connect() as conn:
                rows = conn.execute(
                    """
                    SELECT
                        e.enrollment_id,
                        e.course_code,
                        c.course_name,
                        c.credits,
                        e.semester,
                        g.midterm,
                        g.final_exam,
                        g.total_score,
                        g.letter_grade,
                        g.gpa_points
                    FROM enrollments e
                    JOIN courses c ON c.course_code = e.course_code
                    LEFT JOIN grades g ON g.enrollment_id = e.enrollment_id
                    WHERE e.student_id = ?
                    ORDER BY e.semester ASC, e.course_code ASC
                    """,
                    (sid,),
                ).fetchall()
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not load transcript records: {exc}") from exc
        return [dict(row) for row in rows]


class DashboardService:
    """Builds summary KPIs and chart data for the dashboard screen."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def get_summary(self) -> dict:
        try:
            with self.db.connect() as conn:
                total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
                active_students = conn.execute(
                    "SELECT COUNT(*) FROM students WHERE status = 'Active'"
                ).fetchone()[0]
                total_courses = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
                total_enrollments = conn.execute("SELECT COUNT(*) FROM enrollments").fetchone()[0]
                avg_row = conn.execute("SELECT AVG(gpa_points) FROM grades").fetchone()[0]

                dept_rows = conn.execute(
                    """
                    SELECT department, COUNT(*) AS total
                    FROM students
                    GROUP BY department
                    ORDER BY total DESC
                    """
                ).fetchall()

                grade_rows = conn.execute(
                    """
                    SELECT letter_grade, COUNT(*) AS total
                    FROM grades
                    GROUP BY letter_grade
                    """
                ).fetchall()
        except sqlite3.Error as exc:
            logger.error("Dashboard summary failed: %s", exc)
            raise DatabaseError(f"Could not load dashboard metrics: {exc}") from exc

        dept_counts = {row["department"]: row["total"] for row in dept_rows}
        grade_counts = {row["letter_grade"]: row["total"] for row in grade_rows}

        # Average GPA rounded nicely, or None if no grades exist yet
        avg_gpa = round(float(avg_row), 2) if avg_row is not None else None

        return {
            "total_students": total_students,
            "active_students": active_students,
            "total_courses": total_courses,
            "total_enrollments": total_enrollments,
            "avg_gpa": avg_gpa,
            "avg_standing": standing_from_gpa(avg_gpa),
            "departments_count": len(set(dept_counts.keys())),
            "dept_counts": dept_counts,
            "grade_counts": grade_counts,
        }
