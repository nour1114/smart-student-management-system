"""Unit tests for validation, CRUD, duplicate prevention, GPA, and CSV handling."""

import sys
import tempfile
import unittest
from pathlib import Path

# Allow running directly with `python3 -m unittest discover tests`
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from database import DatabaseManager
from models import Student, ValidationError, score_to_grade, standing_from_gpa
from reports import ReportService, calculate_weighted_gpa
from services import CourseService, DashboardService, EnrollmentService, StudentService
import validators


class TestValidatorsAndModels(unittest.TestCase):
    def test_student_name_and_initials(self):
        s = Student("2026099", "omar", "hassan", "OMAR@UNI.EDU.EG", "Software Engineering", 3)
        self.assertEqual(s.full_name, "Omar Hassan")
        self.assertEqual(s.email, "omar@uni.edu.eg")
        self.assertEqual(s.initials(), "OH")
        self.assertEqual(s.admission_year, "2026")

    def test_score_to_grade(self):
        self.assertEqual(score_to_grade(94), ("A", 4.0))
        self.assertEqual(score_to_grade(85), ("A-", 3.7))
        self.assertEqual(score_to_grade(76), ("B", 3.0))
        self.assertEqual(score_to_grade(49.5), ("F", 0.0))

    def test_standing(self):
        self.assertEqual(standing_from_gpa(3.8), "Dean's List")
        self.assertEqual(standing_from_gpa(2.5), "Good Standing")
        self.assertEqual(standing_from_gpa(1.7), "Probation")
        self.assertEqual(standing_from_gpa(None), "No Grades Yet")

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValidationError):
            validators.validate_student_id("12")
        with self.assertRaises(ValidationError):
            validators.validate_email("not-an-email")
        with self.assertRaises(ValidationError):
            validators.validate_email("a@b")
        with self.assertRaises(ValidationError):
            validators.validate_phone("abc123")
        with self.assertRaises(ValidationError):
            validators.validate_course_code("INVALID")
        with self.assertRaises(ValidationError):
            validators.validate_scores(45, 50)
        with self.assertRaises(ValidationError):
            validators.validate_scores(20, 65)

    def test_weighted_gpa_skips_ungraded(self):
        records = [
            {"credits": 3, "gpa_points": 4.0},
            {"credits": 4, "gpa_points": 3.0},
            {"credits": 3, "gpa_points": None},
        ]
        gpa, credits = calculate_weighted_gpa(records)
        self.assertEqual(credits, 7)
        self.assertEqual(gpa, round((12.0 + 12.0) / 7, 2))


class TestDatabaseServices(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.db = DatabaseManager(self.db_path)
        self.db.init_db()
        self.students = StudentService(self.db)
        self.courses = CourseService(self.db)
        self.enrollments = EnrollmentService(self.db)
        self.dashboard = DashboardService(self.db)
        self.reports = ReportService(self.students, self.courses, self.enrollments)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_student_crud_and_duplicate_block(self):
        created = self.students.add_student(
            "2026101", "yara", "samir", "yara.s@uni.edu.eg", "01011223344", "Software Engineering", 3
        )
        self.assertEqual(created.full_name, "Yara Samir")

        # Duplicate ID
        with self.assertRaises(ValidationError):
            self.students.add_student(
                "2026101", "Other", "Name", "other@uni.edu.eg", "", "Computer Science", 2
            )
        # Duplicate Email
        with self.assertRaises(ValidationError):
            self.students.add_student(
                "2026102", "Other", "Name", "yara.s@uni.edu.eg", "", "Computer Science", 2
            )

        updated = self.students.update_student(
            "2026101", "Yara", "Kamal", "yara.s@uni.edu.eg", "01099998888", "Computer Science", 4, "Active"
        )
        self.assertEqual(updated.department, "Computer Science")
        self.assertEqual(updated.level, 4)

        results = self.students.list_students(search_text="Kamal")
        self.assertEqual(len(results), 1)
        self.assertEqual(self.students.suggest_next_id("2026"), "2026001")

        self.students.delete_student("2026101")
        self.assertIsNone(self.students.get_student("2026101"))

    def test_enrollment_grading_cascade_and_transcript(self):
        self.students.add_student("2026001", "Ali", "Noor", "ali@uni.edu.eg", "", "Information Technology", 2)
        self.courses.add_course("IT301", "Advanced Programming Tools", "Software Engineering", 3, "Dr. Ahmed Warad", "Fall 2026")
        self.courses.add_course("CS204", "Data Structures", "Computer Science", 4, "Dr. Tamer Zaki", "Fall 2026")

        eid1 = self.enrollments.enroll_student("2026001", "IT301", "Fall 2026")
        eid2 = self.enrollments.enroll_student("2026001", "CS204", "Fall 2026")

        # Duplicate enrollment prevented
        with self.assertRaises(ValidationError):
            self.enrollments.enroll_student("2026001", "IT301", "Fall 2026")

        rec = self.enrollments.save_grade(eid1, 36, 54)
        self.assertEqual(rec.total_score, 90.0)
        self.assertEqual(rec.letter_grade, "A")

        # Updating an existing grade replaces it cleanly
        rec = self.enrollments.save_grade(eid1, 30, 50)
        self.assertEqual(rec.total_score, 80.0)
        self.assertEqual(rec.letter_grade, "B+")

        self.enrollments.save_grade(eid2, 20, 25)  # 45 -> F (0.0)

        transcript = self.reports.get_student_transcript("2026001")
        self.assertEqual(transcript["registered_credits"], 7)
        self.assertEqual(transcript["gpa"], round((3.3 * 3 + 0.0 * 4) / 7, 2))
        self.assertEqual(transcript["standing"], "Probation")

        # Deleting the student cascades to enrollments and grades
        self.students.delete_student("2026001")
        self.assertEqual(len(self.enrollments.list_enrollments()), 0)
        summary = self.dashboard.get_summary()
        self.assertEqual(summary["total_students"], 0)
        self.assertEqual(summary["total_enrollments"], 0)

    def test_seed_and_csv_import_export(self):
        self.assertTrue(self.db.seed_sample_data())
        self.assertFalse(self.db.seed_sample_data())  # idempotent

        result = self.reports.import_students_csv(ROOT / "sample_students.csv")
        self.assertEqual(result["added"], 3)
        self.assertEqual(result["skipped"], 1)

        out_students = Path(self.temp_dir.name) / "students.csv"
        out_grades = Path(self.temp_dir.name) / "grades.csv"
        out_txt = Path(self.temp_dir.name) / "transcript.txt"

        self.reports.export_students_csv(out_students)
        self.reports.export_grades_csv(out_grades)
        self.reports.export_transcript_txt("2026001", out_txt)

        self.assertTrue(out_students.exists() and out_students.stat().st_size > 100)
        self.assertTrue(out_grades.exists() and out_grades.stat().st_size > 100)
        self.assertIn("OFFICIAL STUDENT TRANSCRIPT", out_txt.read_text(encoding="utf-8"))

    def test_dashboard_summary_metrics(self):
        self.db.seed_sample_data()
        summary = self.dashboard.get_summary()
        self.assertEqual(summary["total_students"], 10)
        self.assertEqual(summary["total_courses"], 6)
        self.assertGreater(summary["total_enrollments"], 15)
        self.assertIsNotNone(summary["avg_gpa"])
        self.assertEqual(summary["departments_count"], 5)


if __name__ == "__main__":
    unittest.main()
