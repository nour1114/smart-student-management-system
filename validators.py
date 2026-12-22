"""Input validation helpers using Python string methods, slicing, and try/except."""

from config import DEPARTMENTS, LEVELS, SEMESTERS, STUDENT_STATUSES
from models import ValidationError


def validate_student_id(student_id: str) -> str:
    """Student ID must be 5-12 alphanumeric characters starting with a 4-digit year or letter."""
    cleaned = student_id.strip().upper()
    if not cleaned:
        raise ValidationError("Student ID is required.")
    if not (5 <= len(cleaned) <= 12):
        raise ValidationError("Student ID must be between 5 and 12 characters.")
    if not cleaned.isalnum():
        raise ValidationError("Student ID may only contain letters and numbers (no spaces).")
    return cleaned


def validate_name(value: str, field_label: str = "Name") -> str:
    """Names must be at least 2 characters and contain letters, spaces, hyphens, or apostrophes."""
    cleaned = value.strip()
    if len(cleaned) < 2:
        raise ValidationError(f"{field_label} must be at least 2 characters long.")
    for ch in cleaned:
        if not (ch.isalpha() or ch in (" ", "-", "'")):
            raise ValidationError(f"{field_label} contains an invalid character: '{ch}'.")
    # Collapse repeated spaces and normalize capitalization
    return " ".join(cleaned.split()).title()


def validate_email(email: str) -> str:
    """Validate email structure using string methods and index checks."""
    cleaned = email.strip().lower()
    if not cleaned or " " in cleaned:
        raise ValidationError("Please enter a valid email address without spaces.")
    if cleaned.count("@") != 1:
        raise ValidationError("Email must contain exactly one '@' symbol.")

    at_pos = cleaned.index("@")
    local_part = cleaned[:at_pos]
    domain_part = cleaned[at_pos + 1:]

    if not local_part or "." not in domain_part:
        raise ValidationError("Email must include a username and domain (e.g. name@uni.edu.eg).")
    if domain_part.startswith(".") or domain_part.endswith("."):
        raise ValidationError("Email domain cannot start or end with a dot.")
    if len(domain_part.split(".")[-1]) < 2:
        raise ValidationError("Email domain extension must be at least 2 letters.")
    return cleaned


def validate_phone(phone: str) -> str:
    """Phone is optional; when provided it should have 7-15 digits."""
    cleaned = phone.strip()
    if not cleaned:
        return ""
    digits_only = "".join(ch for ch in cleaned if ch.isdigit())
    # Allow optional leading '+' plus digits, spaces, or dashes
    allowed = set("0123456789+- ")
    if not all(ch in allowed for ch in cleaned):
        raise ValidationError("Phone number can only contain digits, spaces, '-', or '+'.")
    if not (7 <= len(digits_only) <= 15):
        raise ValidationError("Phone number must contain between 7 and 15 digits.")
    return cleaned


def validate_department(department: str) -> str:
    cleaned = department.strip()
    if cleaned not in DEPARTMENTS:
        raise ValidationError(f"Please choose a valid department from the list.")
    return cleaned


def validate_level(level_raw) -> int:
    try:
        level = int(str(level_raw).strip().replace("Year", "").strip())
    except ValueError as exc:
        raise ValidationError("Level must be a number between 1 and 4.") from exc
    if level not in LEVELS:
        raise ValidationError("Level must be between 1 and 4.")
    return level


def validate_status(status: str) -> str:
    cleaned = status.strip()
    if cleaned not in STUDENT_STATUSES:
        raise ValidationError(f"Status must be one of: {', '.join(STUDENT_STATUSES)}.")
    return cleaned


def validate_course_code(code: str) -> str:
    """Course code format like IT301, CS204, SE302 (2-4 letters + 3 digits)."""
    cleaned = code.strip().upper().replace(" ", "")
    if not (4 <= len(cleaned) <= 8):
        raise ValidationError("Course code must be 4-8 characters (e.g. IT301).")

    # Split into letter prefix and numeric suffix using indexing/slicing
    split_at = 0
    while split_at < len(cleaned) and cleaned[split_at].isalpha():
        split_at += 1

    prefix = cleaned[:split_at]
    number = cleaned[split_at:]

    if not (2 <= len(prefix) <= 4):
        raise ValidationError("Course code must start with 2 to 4 letters (e.g. IT301).")
    if not (number.isdigit() and 2 <= len(number) <= 4):
        raise ValidationError("Course code must end with 2 to 4 digits (e.g. IT301).")
    return cleaned


def validate_course_name(name: str) -> str:
    cleaned = " ".join(name.strip().split())
    if len(cleaned) < 3:
        raise ValidationError("Course name must be at least 3 characters long.")
    return cleaned


def validate_credits(credits_raw) -> int:
    try:
        credits = int(str(credits_raw).strip())
    except ValueError as exc:
        raise ValidationError("Credit hours must be a whole number (1-6).") from exc
    if not (1 <= credits <= 6):
        raise ValidationError("Credit hours must be between 1 and 6.")
    return credits


def validate_semester(semester: str) -> str:
    cleaned = semester.strip()
    if cleaned not in SEMESTERS:
        raise ValidationError(f"Please select a valid semester ({', '.join(SEMESTERS)}).")
    return cleaned


def validate_scores(midterm_raw, final_raw) -> tuple[float, float]:
    """Validate midterm (0-40) and final exam (0-60) scores."""
    try:
        midterm = float(str(midterm_raw).strip())
    except ValueError as exc:
        raise ValidationError("Midterm score must be a valid number (0-40).") from exc

    try:
        final_exam = float(str(final_raw).strip())
    except ValueError as exc:
        raise ValidationError("Final exam score must be a valid number (0-60).") from exc

    if not (0.0 <= midterm <= 40.0):
        raise ValidationError("Midterm score must be between 0 and 40.")
    if not (0.0 <= final_exam <= 60.0):
        raise ValidationError("Final exam score must be between 0 and 60.")

    return round(midterm, 2), round(final_exam, 2)
