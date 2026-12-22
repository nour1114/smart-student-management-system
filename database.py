"""SQLite database manager, schema initialization, and sample seed data."""

import logging
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from config import DATA_DIR, DB_PATH, LOG_PATH, SCHEMA_PATH
from models import DatabaseError, score_to_grade


def setup_logger() -> logging.Logger:
    """Configure a lightweight file logger for database and file errors."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("sms")
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


logger = setup_logger()


class DatabaseManager:
    """Handles SQLite connections, schema setup, and safe transactions."""

    def __init__(self, db_path: Path | str = DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Yield a connection with foreign keys enabled and auto commit/rollback."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        # SQLite disables FK checks by default on every new connection
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except sqlite3.Error as exc:
            conn.rollback()
            logger.error("SQLite error on %s: %s", self.db_path, exc)
            raise
        finally:
            conn.close()

    def init_db(self, schema_path: Path = SCHEMA_PATH) -> None:
        """Create tables by reading and executing schema.sql."""
        try:
            sql_script = Path(schema_path).read_text(encoding="utf-8")
            with self.connect() as conn:
                conn.executescript(sql_script)
        except OSError as exc:
            logger.error("Could not read schema file %s: %s", schema_path, exc)
            raise DatabaseError(f"Failed to read database schema file: {exc}") from exc
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to initialize database: {exc}") from exc

    def is_empty(self) -> bool:
        """Return True if neither students nor courses have any rows yet."""
        with self.connect() as conn:
            s_count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
            c_count = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
        return s_count == 0 and c_count == 0

    def seed_sample_data(self) -> bool:
        """Insert realistic starter data only when the database is empty."""
        if not self.is_empty():
            return False

        sample_students = [
            ("2026001", "Omar", "Hassan", "omar.hassan@uni.edu.eg", "01012345678", "Software Engineering", 3, "Active"),
            ("2026002", "Nour", "El-Sayed", "nour.elsayed@uni.edu.eg", "01123456789", "Software Engineering", 3, "Active"),
            ("2026003", "Youssef", "Mahmoud", "youssef.m@uni.edu.eg", "01234567890", "Computer Science", 3, "Active"),
            ("2026004", "Salma", "Ibrahim", "salma.ibrahim@uni.edu.eg", "01098765432", "Information Technology", 2, "Active"),
            ("2026005", "Karim", "Abdelrahman", "karim.a@uni.edu.eg", "01555123456", "Artificial Intelligence", 4, "Active"),
            ("2026006", "Mariam", "Adel", "mariam.adel@uni.edu.eg", "01022334455", "Information Systems", 2, "Active"),
            ("2026007", "Tarek", "Fathy", "tarek.fathy@uni.edu.eg", "01144556677", "Computer Science", 3, "Active"),
            ("2026008", "Hana", "Mostafa", "hana.mostafa@uni.edu.eg", "01277889900", "Software Engineering", 3, "Active"),
            ("2026009", "Ali", "Saeed", "ali.saeed@uni.edu.eg", "01066554433", "Information Technology", 1, "Active"),
            ("2025010", "Laila", "Nabil", "laila.nabil@uni.edu.eg", "01199887766", "Software Engineering", 4, "Graduated"),
        ]

        sample_courses = [
            ("IT301", "Advanced Programming Tools", "Software Engineering", 3, "Dr. Ahmed Warad", "Fall 2026"),
            ("SE302", "Software Architecture & Design", "Software Engineering", 3, "Dr. Heba Mansour", "Fall 2026"),
            ("DB201", "Database Systems", "Information Systems", 3, "Dr. Khaled Amer", "Fall 2026"),
            ("CS204", "Data Structures & Algorithms", "Computer Science", 4, "Dr. Tamer Zaki", "Fall 2026"),
            ("AI310", "Introduction to AI", "Artificial Intelligence", 3, "Dr. Rania Farid", "Spring 2027"),
            ("NET210", "Computer Networks", "Information Technology", 3, "Dr. Sherif Lotfy", "Spring 2027"),
        ]

        sample_enrollments = [
            # (student_id, course_code, semester, midterm, final_exam) or None for ungraded
            ("2026001", "IT301", "Fall 2026", 35, 53),
            ("2026001", "SE302", "Fall 2026", 32, 48),
            ("2026001", "DB201", "Fall 2026", 30, 44),
            ("2026002", "IT301", "Fall 2026", 38, 56),
            ("2026002", "SE302", "Fall 2026", 36, 52),
            ("2026002", "CS204", "Fall 2026", 34, 51),
            ("2026003", "CS204", "Fall 2026", 27, 41),
            ("2026003", "DB201", "Fall 2026", 25, 36),
            ("2026003", "IT301", "Fall 2026", 29, 43),
            ("2026004", "DB201", "Fall 2026", 31, 47),
            ("2026004", "NET210", "Spring 2027", None, None),
            ("2026005", "AI310", "Spring 2027", 37, 55),
            ("2026005", "CS204", "Fall 2026", 33, 49),
            ("2026006", "DB201", "Fall 2026", 21, 24),
            ("2026006", "IT301", "Fall 2026", 18, 28),
            ("2026007", "CS204", "Fall 2026", 28, 39),
            ("2026007", "SE302", "Fall 2026", 30, 46),
            ("2026008", "IT301", "Fall 2026", 34, 50),
            ("2026008", "SE302", "Fall 2026", 33, 47),
            ("2026009", "DB201", "Fall 2026", 24, 34),
            ("2025010", "IT301", "Fall 2026", 36, 54),
            ("2025010", "AI310", "Spring 2027", 35, 51),
        ]

        try:
            with self.connect() as conn:
                conn.executemany(
                    """
                    INSERT INTO students
                        (student_id, first_name, last_name, email, phone, department, level, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    sample_students,
                )
                conn.executemany(
                    """
                    INSERT INTO courses
                        (course_code, course_name, department, credits, instructor, semester)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    sample_courses,
                )
                for student_id, course_code, semester, mid, final in sample_enrollments:
                    cur = conn.execute(
                        """
                        INSERT INTO enrollments (student_id, course_code, semester)
                        VALUES (?, ?, ?)
                        """,
                        (student_id, course_code, semester),
                    )
                    if mid is not None and final is not None:
                        total = round(mid + final, 2)
                        letter, points = score_to_grade(total)
                        conn.execute(
                            """
                            INSERT INTO grades
                                (enrollment_id, midterm, final_exam, total_score, letter_grade, gpa_points)
                            VALUES (?, ?, ?, ?, ?, ?)
                            """,
                            (cur.lastrowid, mid, final, total, letter, points),
                        )
            logger.info("Seeded sample data (%d students, %d courses).", len(sample_students), len(sample_courses))
            return True
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to seed sample data: {exc}") from exc
