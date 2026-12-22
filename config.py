"""Shared paths and constant settings for the Student Management System."""

from pathlib import Path

# Base folders resolved relative to this file so the app works from any cwd
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"

DB_PATH = DATA_DIR / "students.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
LOG_PATH = DATA_DIR / "app.log"

APP_TITLE = "Smart Student Management System - IT301"
APP_SIZE = "1160x720"
MIN_SIZE = (980, 620)

# Tuples keep fixed dropdown options immutable
DEPARTMENTS = (
    "Software Engineering",
    "Computer Science",
    "Information Technology",
    "Information Systems",
    "Artificial Intelligence",
)

STUDENT_STATUSES = ("Active", "Inactive", "Graduated")
LEVELS = (1, 2, 3, 4)
SEMESTERS = ("Fall 2026", "Spring 2027", "Summer 2027")

# (minimum total score, letter grade, GPA points on 4.0 scale)
GRADE_SCALE = (
    (90.0, "A", 4.0),
    (85.0, "A-", 3.7),
    (80.0, "B+", 3.3),
    (75.0, "B", 3.0),
    (70.0, "B-", 2.7),
    (65.0, "C+", 2.3),
    (60.0, "C", 2.0),
    (55.0, "D+", 1.5),
    (50.0, "D", 1.0),
    (0.0, "F", 0.0),
)

# Quick dictionary lookup for grade points
GRADE_POINTS = {letter: points for _, letter, points in GRADE_SCALE}

# Simple color palette for the Tkinter UI
COLORS = {
    "sidebar": "#1E293B",
    "sidebar_hover": "#334155",
    "sidebar_active": "#2563EB",
    "bg": "#F1F5F9",
    "card": "#FFFFFF",
    "primary": "#2563EB",
    "primary_dark": "#1D4ED8",
    "success": "#16A34A",
    "warning": "#D97706",
    "danger": "#DC2626",
    "text": "#0F172A",
    "muted": "#64748B",
    "border": "#CBD5E1",
    "row_alt": "#F8FAFC",
}
