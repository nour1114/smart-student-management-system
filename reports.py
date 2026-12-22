"""Reporting, GPA analytics, CSV import/export, and text transcript generation."""

import csv
from datetime import datetime
from pathlib import Path
from typing import Optional

from config import EXPORT_DIR
from database import logger
from models import ValidationError, standing_from_gpa
from services import CourseService, EnrollmentService, StudentService


def calculate_weighted_gpa(records: list[dict]) -> tuple[Optional[float], int]:
    """Compute credit-weighted GPA from enrollment/grade dicts.

    Ungraded enrollments (gpa_points is None) are skipped so they don't drag
    down a student's average before exams are recorded.
    """
    weighted_sum = 0.0
    total_credits = 0

    for item in records:
        points = item.get("gpa_points")
        if points is None:
            continue
        credits = int(item["credits"])
        weighted_sum += float(points) * credits
        total_credits += credits

    if total_credits == 0:
        return None, 0

    return round(weighted_sum / total_credits, 2), total_credits


class ReportService:
    """Generates transcripts, academic standings, and CSV/TXT file exports."""

    def __init__(
        self,
        student_service: StudentService,
        course_service: CourseService,
        enrollment_service: EnrollmentService,
    ):
        self.students = student_service
        self.courses = course_service
        self.enrollments = enrollment_service

    def get_student_transcript(self, student_id: str) -> dict:
        student = self.students.get_student(student_id)
        if not student:
            raise ValidationError(f"Student '{student_id}' was not found.")

        records = self.enrollments.get_student_courses_and_grades(student.student_id)
        gpa, graded_credits = calculate_weighted_gpa(records)
        registered_credits = sum(int(r["credits"]) for r in records)

        return {
            "student": student,
            "records": records,
            "gpa": gpa,
            "graded_credits": graded_credits,
            "registered_credits": registered_credits,
            "standing": standing_from_gpa(gpa),
        }

    def format_transcript_text(self, student_id: str) -> str:
        """Build a clean plain-text transcript ready for display or TXT export."""
        data = self.get_student_transcript(student_id)
        s = data["student"]
        gpa_str = f"{data['gpa']:.2f}" if data["gpa"] is not None else "N/A"

        lines = [
            "=" * 68,
            "                OFFICIAL STUDENT TRANSCRIPT",
            "=" * 68,
            f"Student ID   : {s.student_id}   (Intake Year: {s.admission_year})",
            f"Name         : {s.full_name} ({s.initials()})",
            f"Department   : {s.department}",
            f"Level/Status : Year {s.level}  |  {s.status}",
            f"Email        : {s.email}",
            "-" * 68,
            f"{'Code':<8} {'Course Name':<28} {'Cr':>2} {'Mid':>5} {'Fin':>5} {'Tot':>6} {'Grd':>4}",
            "-" * 68,
        ]

        if not data["records"]:
            lines.append("  No courses registered yet.")
        else:
            for r in data["records"]:
                name = r["course_name"]
                if len(name) > 27:
                    name = name[:24] + "..."
                mid = f"{r['midterm']:.1f}" if r["midterm"] is not None else "-"
                fin = f"{r['final_exam']:.1f}" if r["final_exam"] is not None else "-"
                tot = f"{r['total_score']:.1f}" if r["total_score"] is not None else "-"
                grd = r["letter_grade"] if r["letter_grade"] else "IP"
                lines.append(
                    f"{r['course_code']:<8} {name:<28} {r['credits']:>2} "
                    f"{mid:>5} {fin:>5} {tot:>6} {grd:>4}"
                )

        lines.extend(
            [
                "-" * 68,
                f"Registered Credits : {data['registered_credits']}",
                f"Graded Credits     : {data['graded_credits']}",
                f"Cumulative GPA     : {gpa_str} / 4.00",
                f"Academic Standing  : {data['standing']}",
                f"Generated On       : {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                "=" * 68,
            ]
        )
        return "\n".join(lines)

    def get_gpa_rankings(self) -> list[dict]:
        """Return all students who have at least one grade, sorted highest GPA first."""
        rankings: list[dict] = []
        for student in self.students.list_students():
            records = self.enrollments.get_student_courses_and_grades(student.student_id)
            gpa, credits = calculate_weighted_gpa(records)
            if gpa is None:
                continue
            rankings.append(
                {
                    "student_id": student.student_id,
                    "full_name": student.full_name,
                    "department": student.department,
                    "level": student.level,
                    "credits": credits,
                    "gpa": gpa,
                    "standing": standing_from_gpa(gpa),
                }
            )
        rankings.sort(key=lambda item: (-item["gpa"], item["student_id"]))
        return rankings

    def get_at_risk_students(self, threshold: float = 2.0) -> list[dict]:
        return [r for r in self.get_gpa_rankings() if r["gpa"] < threshold]

    def export_students_csv(self, output_path: Path | str | None = None) -> Path:
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        path = Path(output_path) if output_path else EXPORT_DIR / "students_export.csv"

        students = self.students.list_students()
        with open(path, mode="w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                ["student_id", "first_name", "last_name", "email", "phone", "department", "level", "status"]
            )
            for s in students:
                writer.writerow(
                    [s.student_id, s.first_name, s.last_name, s.email, s.phone, s.department, s.level, s.status]
                )
        return path

    def export_grades_csv(self, output_path: Path | str | None = None) -> Path:
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        path = Path(output_path) if output_path else EXPORT_DIR / "grades_export.csv"

        rows = self.enrollments.list_enrollments()
        with open(path, mode="w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                [
                    "student_id",
                    "student_name",
                    "course_code",
                    "course_name",
                    "semester",
                    "credits",
                    "midterm",
                    "final_exam",
                    "total_score",
                    "letter_grade",
                    "gpa_points",
                ]
            )
            for r in rows:
                writer.writerow(
                    [
                        r["student_id"],
                        r["student_name"],
                        r["course_code"],
                        r["course_name"],
                        r["semester"],
                        r["credits"],
                        "" if r["midterm"] is None else r["midterm"],
                        "" if r["final_exam"] is None else r["final_exam"],
                        "" if r["total_score"] is None else r["total_score"],
                        r["letter_grade"] or "IP",
                        "" if r["gpa_points"] is None else r["gpa_points"],
                    ]
                )
        return path

    def export_transcript_txt(self, student_id: str, output_path: Path | str | None = None) -> Path:
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        sid = student_id.strip().upper()
        path = Path(output_path) if output_path else EXPORT_DIR / f"transcript_{sid}.txt"
        content = self.format_transcript_text(sid)
        with open(path, mode="w", encoding="utf-8") as handle:
            handle.write(content + "\n")
        return path

    def import_students_csv(self, csv_path: Path | str) -> dict:
        """Import students from CSV with validation and duplicate tracking."""
        path = Path(csv_path)
        if not path.exists():
            raise ValidationError(f"File not found: {path}")

        required_cols = {"student_id", "first_name", "last_name", "email", "department", "level"}
        existing_ids, existing_emails = self.students.existing_emails_and_ids()
        seen_in_file: set[str] = set()

        added = 0
        errors: list[str] = []

        try:
            with open(path, mode="r", newline="", encoding="utf-8-sig") as handle:
                reader = csv.DictReader(handle)
                if not reader.fieldnames:
                    raise ValidationError("The selected CSV file is empty.")

                header_set = {name.strip().lower() for name in reader.fieldnames if name}
                missing = required_cols - header_set
                if missing:
                    raise ValidationError(
                        f"CSV is missing required column(s): {', '.join(sorted(missing))}"
                    )

                for row_num, raw_row in enumerate(reader, start=2):
                    # Normalize header keys to lowercase
                    row = {k.strip().lower(): (v or "").strip() for k, v in raw_row.items() if k}
                    sid = row.get("student_id", "").upper()
                    email = row.get("email", "").lower()

                    if sid in existing_ids or sid in seen_in_file:
                        errors.append(f"Row {row_num}: skipped duplicate student ID '{sid}'.")
                        continue
                    if email in existing_emails:
                        errors.append(f"Row {row_num}: skipped duplicate email '{email}'.")
                        continue

                    try:
                        self.students.add_student(
                            student_id=row.get("student_id", ""),
                            first_name=row.get("first_name", ""),
                            last_name=row.get("last_name", ""),
                            email=row.get("email", ""),
                            phone=row.get("phone", ""),
                            department=row.get("department", ""),
                            level=row.get("level", ""),
                            status=row.get("status") or "Active",
                        )
                        added += 1
                        seen_in_file.add(sid)
                        existing_emails.add(email)
                    except ValidationError as exc:
                        errors.append(f"Row {row_num}: {exc}")
        except UnicodeDecodeError as exc:
            logger.error("CSV encoding error for %s: %s", path, exc)
            raise ValidationError("Could not read CSV file. Save it using UTF-8 encoding.") from exc
        except OSError as exc:
            logger.error("CSV read error for %s: %s", path, exc)
            raise ValidationError(f"Could not open file: {exc}") from exc

        return {"added": added, "skipped": len(errors), "errors": errors}
