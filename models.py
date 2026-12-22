"""OOP data models and shared custom exceptions."""

from dataclasses import dataclass
from typing import Optional

from config import GRADE_SCALE


class ValidationError(ValueError):
    """Raised when user input breaks a validation rule."""


class DatabaseError(RuntimeError):
    """Raised when a SQLite operation fails unexpectedly."""


def score_to_grade(total_score: float) -> tuple[str, float]:
    """Convert a 0-100 score into a (letter_grade, gpa_points) tuple."""
    for min_score, letter, points in GRADE_SCALE:
        if total_score >= min_score:
            return letter, points
    return "F", 0.0


def standing_from_gpa(gpa: Optional[float]) -> str:
    """Return academic standing label based on cumulative GPA."""
    if gpa is None:
        return "No Grades Yet"
    elif gpa >= 3.5:
        return "Dean's List"
    elif gpa >= 2.0:
        return "Good Standing"
    else:
        return "Probation"


class Person:
    """Base class holding common personal details."""

    def __init__(self, first_name: str, last_name: str, email: str, phone: str = ""):
        self.first_name = first_name.strip().title()
        self.last_name = last_name.strip().title()
        self.email = email.strip().lower()
        self.phone = phone.strip()

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def initials(self) -> str:
        # Use string indexing safely in case a name is short
        first = self.first_name[0].upper() if self.first_name else ""
        last = self.last_name[0].upper() if self.last_name else ""
        return f"{first}{last}"


class Student(Person):
    """Represents a university student record."""

    def __init__(
        self,
        student_id: str,
        first_name: str,
        last_name: str,
        email: str,
        department: str,
        level: int,
        phone: str = "",
        status: str = "Active",
        created_at: str = "",
    ):
        super().__init__(first_name, last_name, email, phone)
        self.student_id = student_id.strip().upper()
        self.department = department.strip()
        self.level = int(level)
        self.status = status.strip()
        self.created_at = created_at

    @property
    def admission_year(self) -> str:
        # First 4 characters of an ID like '2026001' hold the intake year
        return self.student_id[:4] if len(self.student_id) >= 4 else "N/A"

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "department": self.department,
            "level": self.level,
            "status": self.status,
            "created_at": self.created_at,
        }

    def to_table_row(self) -> tuple:
        return (
            self.student_id,
            self.full_name,
            self.email,
            self.phone,
            self.department,
            f"Year {self.level}",
            self.status,
        )

    def __repr__(self) -> str:
        return f"Student(id={self.student_id!r}, name={self.full_name!r})"


@dataclass
class Course:
    """Represents a course offered in a semester."""

    course_code: str
    course_name: str
    department: str
    credits: int
    instructor: str
    semester: str

    def __post_init__(self):
        self.course_code = self.course_code.strip().upper()
        self.course_name = self.course_name.strip()
        self.department = self.department.strip()
        self.credits = int(self.credits)
        self.instructor = self.instructor.strip()
        self.semester = self.semester.strip()

    @property
    def prefix(self) -> str:
        # Pull leading letters via slicing (e.g. 'IT301' -> 'IT')
        idx = 0
        while idx < len(self.course_code) and self.course_code[idx].isalpha():
            idx += 1
        return self.course_code[:idx]

    def to_table_row(self) -> tuple:
        return (
            self.course_code,
            self.course_name,
            self.department,
            self.credits,
            self.instructor,
            self.semester,
        )


@dataclass
class Enrollment:
    """Represents a student enrolled in a course for a given semester."""

    enrollment_id: Optional[int]
    student_id: str
    course_code: str
    semester: str
    enrolled_at: str = ""


@dataclass
class GradeRecord:
    """Holds midterm, final, total score, letter grade, and GPA points."""

    enrollment_id: int
    midterm: float
    final_exam: float
    grade_id: Optional[int] = None
    updated_at: str = ""

    @property
    def total_score(self) -> float:
        return round(float(self.midterm) + float(self.final_exam), 2)

    @property
    def letter_grade(self) -> str:
        letter, _ = score_to_grade(self.total_score)
        return letter

    @property
    def gpa_points(self) -> float:
        _, points = score_to_grade(self.total_score)
        return points
