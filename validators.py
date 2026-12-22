"""Input validation helpers for student, course, and grade records."""

from config import DEPARTMENTS, LEVELS, SEMESTERS, STUDENT_STATUSES
from models import ValidationError


def validate_student_id(student_id: str) -> str:
    """Accept 5-12 alphanumeric characters, starting with a year or a letter."""
    cleaned = student_id.strip().upper()
    if not cleaned:
        raise ValidationError("Student ID is required.")
    if not (5 <= len(cleaned) <= 12):
        raise ValidationError("Student ID must be between 5 and 12 characters.")
    if not cleaned.isalnum():
        raise ValidationError("Student ID may only contain letters and numbers (no spaces).")
    if not (cleaned[:4].isdigit() or cleaned[0].isalpha()):
        raise ValidationError("Student ID must start with a 4-digit year or a letter.")
    return cleaned


def validate_name(value: str, field_label: str = "Name") -> str:
    """Names must contain at least two letters and only common name characters."""
    cleaned = value.strip()
    if len(cleaned) < 2:
        raise ValidationError(f"{field_label} must be at least 2 characters long.")
    if not any(ch.isalpha() for ch in cleaned):
        raise ValidationError(f"{field_label} must contain at least one letter.")
    for ch in cleaned:
        if not (ch.isalpha() or ch in (" ", "-", "'")):
            raise ValidationError(f"{field_label} contains an invalid character: '{ch}'.")
    return " ".join(cleaned.split()).title()


def validate_email(email: str) -> str:
    """Check the basic structure of an email without relying on external packages."""
    cleaned = email.strip().lower()
    if not cleaned or any(ch.isspace() for ch in cleaned):
        raise ValidationError("Please enter a valid email address without spaces.")
    if cleaned.count("@") != 1:
        raise ValidationError("Email must contain exactly one '@' symbol.")

    local_part, domain_part = cleaned.split("@", 1)
    if not local_part or not domain_part:
        raise ValidationError("Email must include a username and domain.")
    if len(cleaned) > 254 or len(local_part) > 64:
        raise ValidationError("Email address is too long.")
    if local_part.startswith(".") or local_part.endswith(".") or ".." in local_part:
        raise ValidationError("Email username contains an invalid dot placement.")

    allowed_local = set("abcdefghijklmnopqrstuvwxyz0123456789.!#$%&'*+/=?^_`{|}~-")
    if any(ch not in allowed_local for ch in local_part):
        raise ValidationError("Email username contains an invalid character.")

    labels = domain_part.split(".")
    if len(labels) < 2 or any(not label for label in labels):
        raise ValidationError("Email domain must contain valid dot-separated sections.")
    if len(labels[-1]) < 2 or not labels[-1].isalpha():
        raise ValidationError("Email domain extension must contain at least 2 letters.")
    for label in labels:
        if len(label) > 63 or label.startswith("-") or label.endswith("-"):
            raise ValidationError("Email domain contains an invalid section.")
        if not all(ch.isascii() and (ch.isalnum() or ch == "-") for ch in label):
            raise ValidationError("Email domain contains an invalid character.")
    return cleaned


def validate_phone(phone: str) -> str:
    """Phone is optional; when supplied, allow 7-15 digits and one leading plus."""
    cleaned = phone.strip()
    if not cleaned:
        return ""
    if cleaned.count("+") > 1 or ("+" in cleaned and not cleaned.startswith("+")):
        raise ValidationError("A '+' sign is allowed only once at the beginning of a phone number.")
    allowed = set("0123456789+- ")
    if not all(ch in allowed for ch in cleaned):
        raise ValidationError("Phone number can only contain digits, spaces, '-', or '+'.")
    digits_only = "".join(ch for ch in cleaned if ch in "0123456789")
    if not (7 <= len(digits_only) <= 15):
        raise ValidationError("Phone number must contain between 7 and 15 digits.")
    return cleaned


def validate_department(department: str) -> str:
    cleaned = department.strip()
    if cleaned not in DEPARTMENTS:
        raise ValidationError("Please choose a valid department from the list.")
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
    """Validate course codes such as IT301: 2-4 letters followed by 2-4 digits."""
    cleaned = code.strip().upper().replace(" ", "")
    if not (4 <= len(cleaned) <= 8):
        raise ValidationError("Course code must be 4-8 characters (e.g. IT301).")

    split_at = 0
    while split_at < len(cleaned) and cleaned[split_at].isascii() and cleaned[split_at].isalpha():
        split_at += 1

    prefix = cleaned[:split_at]
    number = cleaned[split_at:]
    if not (2 <= len(prefix) <= 4):
        raise ValidationError("Course code must start with 2 to 4 English letters (e.g. IT301).")
    if not (number.isascii() and number.isdigit() and 2 <= len(number) <= 4):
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
    if credits not in range(1, 7):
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
