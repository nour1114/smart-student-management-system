"""Regression tests for edge cases in user-input validation."""

import unittest

from models import ValidationError
import validators


class TestValidationEdgeCases(unittest.TestCase):
    def test_student_id_must_follow_documented_prefix_rule(self):
        self.assertEqual(validators.validate_student_id("2026001"), "2026001")
        self.assertEqual(validators.validate_student_id("SE123"), "SE123")
        for value in ("123AB", "12 345", "1234"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validators.validate_student_id(value)

    def test_email_rejects_malformed_dot_and_domain_labels(self):
        for value in (
            "first..last@uni.edu",
            ".first@uni.edu",
            "first@-uni.edu",
            "first@uni..edu",
            "first@uni.c",
            "first name@uni.edu",
        ):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validators.validate_email(value)

    def test_email_normalizes_valid_address(self):
        self.assertEqual(
            validators.validate_email("  Nour.Elsayed@Uni.EDU.eg "),
            "nour.elsayed@uni.edu.eg",
        )

    def test_phone_allows_one_leading_plus(self):
        self.assertEqual(validators.validate_phone("+20 100-123-4567"), "+20 100-123-4567")
        self.assertEqual(validators.validate_phone(""), "")
        for value in ("20+1001234567", "++201001234567", "abc1234567"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validators.validate_phone(value)

    def test_course_code_requires_ascii_letters_and_digits(self):
        self.assertEqual(validators.validate_course_code("it301"), "IT301")
        with self.assertRaises(ValidationError):
            validators.validate_course_code("IT٣٠١")


if __name__ == "__main__":
    unittest.main()
