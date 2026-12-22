# Technical Report — Smart Student Management System

*(Draft formatted to match Deliverable 2 in the IT301 project guidelines. Export to Word/PDF and insert screenshots from your machine before submitting.)*

---

## 1. Cover Page

- **University / Faculty:** `[Faculty Name]`
- **Department:** Software Engineering
- **Course:** IT301 – Advanced Programming Tools
- **Academic Level:** Third Year (2026–2027)
- **Project Title:** Smart Student Management System
- **Instructor:** Dr. Ahmed Ali Mohammed Warad
- **Group Members:**
  - Nour Elsayed
  - Malak Mohamed
  - Shahd Fathy
- **Submission Date:** `[Date]`

---

## 2. Introduction

Managing student records, course offerings, registrations, and exam grades is a core task for any university department. When these tasks are handled through separate spreadsheets or paper lists, mistakes happen easily: duplicate student IDs, typos in email addresses, missing grades, and slow GPA calculation.

The **Smart Student Management System** is a local desktop application built with Python, Tkinter, and SQLite. It brings student registration, course management, enrollment tracking, grade entry, GPA calculation, transcript export, and basic analytics together in one clean, reliable interface.

---

## 3. Problem Statement

### Problem Background
Small academic offices and lab coordinators often track student details in one spreadsheet, course rosters in another, and exam scores in separate files. Merging those sheets at the end of the semester takes time and makes it hard to spot students who need academic support.

### Problem Statement
Departments lack a lightweight, offline, easy-to-use tool that enforces consistent student/course data rules, prevents duplicate enrollments, computes weighted GPAs automatically, and produces readable transcripts and summaries without requiring expensive server setup.

### Target Users
- Academic advisors and department coordinators
- Course instructors and teaching assistants
- Administrative staff handling registration and grade sheets

### Expected Outcomes
- A working desktop application with persistent SQLite storage
- Faster record entry, search, filtering, and transcript generation
- Reduced human error through automated validation and database constraints

### Proposed Solution
A modular Python desktop app using a normalized four-table SQLite database (`students`, `courses`, `enrollments`, `grades`), clean OOP models, parameterized SQL queries, and a multi-screen Tkinter interface with CSV/TXT import and export.

---

## 4. Project Objectives

1. **Centralize student and course data** in a normalized SQLite database supporting full CRUD operations with zero data loss between runs.
2. **Prevent invalid and duplicate entries** by validating user input (IDs, emails, phone numbers, course codes, scores) and enforcing primary keys, unique constraints, and foreign keys.
3. **Automate grading and GPA calculation** from midterm (0–40) and final (0–60) scores using a standard 4.0 credit-weighted GPA scale and standing rules.
4. **Provide clear search, reporting, and data exchange** through live filtering, dashboard charts, plain-text transcript generation, and CSV import/export.
5. **Apply core Python and software engineering concepts** cleanly across OOP classes, lists/tuples/sets/dictionaries, string processing, exception handling, file handling, and automated unit tests.

---

## 5. Functional Requirements

| ID | Feature | Description |
|---|---|---|
| FR-01 | Student Registration & CRUD | Add, view, update, and delete student records with optional auto-suggested ID. |
| FR-02 | Student Search & Filtering | Search students by ID, name, or email; filter by department and status. |
| FR-03 | Course Management & CRUD | Add, view, update, and delete courses with live enrolled-student counts. |
| FR-04 | Course Enrollment | Enroll students in courses per semester while blocking duplicate enrollments; allow dropping enrollments. |
| FR-05 | Grading & GPA Calculation | Enter/update midterm (0–40) and final (0–60) scores; compute total, letter grade, GPA points, and weighted cumulative GPA automatically. |
| FR-06 | Dashboard Visualization | Show KPI totals and bar charts for students by department and grade distribution. |
| FR-07 | Transcript & Performance Reports | Generate formatted transcripts (`.txt`), rank students by GPA, and filter Dean's List (`>= 3.5`) or at-risk (`< 2.0`) students. |
| FR-08 | CSV Import & Export | Export students/grades to CSV and bulk-import students from CSV with row-level validation. |

---

## 6. Non-Functional Requirements

- **Usability:** Clear sidebar navigation, consistent form layout, readable tables, immediate status bar messages, and confirmation dialogs before destructive deletes.
- **Reliability & Data Integrity:** `PRAGMA foreign_keys = ON` on every connection, automatic commit/rollback on errors, and unique/check constraints inside SQLite.
- **Security:** Every SQL query uses parameterized placeholders (`?`) to prevent SQL injection.
- **Portability:** Uses only Python standard library modules (`sqlite3`, `tkinter`, `csv`, `pathlib`, `logging`), requiring no third-party package installs.
- **Maintainability:** Code is separated into config, models, database, validators, services, reports, GUI tabs, and unit tests.

---

## 7. System Architecture

The system follows a straightforward **three-layer architecture**:

1. **Presentation Layer (`gui/`):** Tkinter windows, forms, Treeview tables, Canvas charts, and file dialogs.
2. **Application / Logic Layer (`models.py`, `validators.py`, `services.py`, `reports.py`):** OOP models, input validation, GPA math, CSV/TXT handling, and business rules.
3. **Data Layer (`database.py`, `schema.sql`, `data/students.db`):** SQLite connection management, transaction commit/rollback, schema creation, and sample data seeding.

### System Architecture Diagram

```mermaid
flowchart TD
    User["User (Advisor / Staff)"] --> GUI["Presentation Layer (Tkinter GUI: gui/)"]
    GUI --> Val["validators.py (Input Validation)"]
    GUI --> Svc["services.py (Student, Course, Enrollment, Dashboard)"]
    GUI --> Rep["reports.py (GPA, Transcripts, CSV Import/Export)"]
    Svc --> Mod["models.py (Person, Student, Course, GradeRecord)"]
    Rep --> Svc
    Rep --> Files["Local Files (CSV / TXT exports)"]
    Svc --> DB["database.py (DatabaseManager)"]
    DB --> SQLite[("SQLite: data/students.db")]
    DB --> Log["data/app.log"]
```

### Use Case Diagram

```mermaid
flowchart LR
    Staff["Academic Staff / Admin"]
    UC1(["Manage Students (CRUD & Search)"])
    UC2(["Manage Courses (CRUD & Search)"])
    UC3(["Enroll / Drop Students"])
    UC4(["Record & Update Grades"])
    UC5(["View Dashboard & Charts"])
    UC6(["Generate & Export Transcript"])
    UC7(["View GPA Rankings & At-Risk List"])
    UC8(["Import / Export CSV Files"])

    Staff --- UC1
    Staff --- UC2
    Staff --- UC3
    Staff --- UC4
    Staff --- UC5
    Staff --- UC6
    Staff --- UC7
    Staff --- UC8
```

---

## 8. Database Design

SQLite was selected because it is serverless, built into Python, stores the entire database in a single portable file (`data/students.db`), and supports relational integrity (`FOREIGN KEY`, `CHECK`, `UNIQUE`, and `ON DELETE CASCADE`).

### Database ER Diagram

```mermaid
erDiagram
    STUDENTS ||--o{ ENROLLMENTS : registers
    COURSES ||--o{ ENROLLMENTS : offers
    ENROLLMENTS ||--o| GRADES : receives

    STUDENTS {
        TEXT student_id PK
        TEXT first_name
        TEXT last_name
        TEXT email UK
        TEXT phone
        TEXT department
        INTEGER level
        TEXT status
        TEXT created_at
    }

    COURSES {
        TEXT course_code PK
        TEXT course_name
        TEXT department
        INTEGER credits
        TEXT instructor
        TEXT semester
    }

    ENROLLMENTS {
        INTEGER enrollment_id PK
        TEXT student_id FK
        TEXT course_code FK
        TEXT semester
        TEXT enrolled_at
    }

    GRADES {
        INTEGER grade_id PK
        INTEGER enrollment_id FK
        REAL midterm
        REAL final_exam
        REAL total_score
        TEXT letter_grade
        REAL gpa_points
        TEXT updated_at
    }
```

### Key Integrity Rules
- `students.email` is `UNIQUE` to prevent duplicate accounts.
- `enrollments` has `UNIQUE(student_id, course_code, semester)` so a student cannot enroll in the same course twice in the same semester.
- `ON DELETE CASCADE` keeps data consistent when a student, course, or enrollment is removed.
- `CHECK` constraints enforce valid levels (`1–4`), credits (`1–6`), midterm (`0–40`), final (`0–60`), and total (`0–100`).

---

## 9. Implementation

### Mapping Python Concepts (IT301 Section 3.2)

| Concept | Where It Is Used |
|---|---|
| Variables & Data Types | Strings, ints, floats, booleans, and `None` across models, scores, and counts. |
| Conditional Statements (`if/elif/else`) | `standing_from_gpa()`, validation checks, grade conversion, report filters. |
| Loops (`for`, `while`) | Table rendering, GPA calculation, `suggest_next_id()` `while` loop, course code prefix splitting. |
| Functions | Modular helpers in `validators.py`, `models.py`, and `reports.py`. |
| Lists | Query results (`list[Student]`, `list[dict]`), transcript lines, CSV error list. |
| Tuples | Immutable `DEPARTMENTS`, `SEMESTERS`, `GRADE_SCALE`, Treeview column tuples. |
| Sets | Fast duplicate checking (`existing_ids`, `existing_emails`, `seen_in_file`), unique department count. |
| Dictionaries | `GRADE_POINTS` lookup, dashboard KPIs, department/grade counts, CSV row normalization. |
| String Processing & Slicing | `.strip()`, `.title()`, `.lower()`, `.split()`, `.index("@")`, `student_id[:4]` intake year, `course_code[:idx]` prefix. |
| Exception Handling | `ValidationError`, `DatabaseError`, `sqlite3.IntegrityError`, `ValueError`, `OSError`, `UnicodeDecodeError`. |
| File Handling | Reading `schema.sql`, writing `data/app.log`, CSV import/export, `.txt` transcript export. |
| OOP | `Person` → `Student` inheritance, `Course`/`Enrollment`/`GradeRecord` dataclasses, `DatabaseManager`, GUI frames inheriting `ttk.Frame`. |

### GUI Screenshots

#### 1. Dashboard (Academic Overview)
![Dashboard Overview](04_Screenshots/01_dashboard.png)

#### 2. Student Records Management
![Student Records](04_Screenshots/02_students.png)

#### 3. Course Catalog Management
![Course Catalog](04_Screenshots/03_courses.png)

#### 4. Enrollments & Grades
![Enrollments and Grades](04_Screenshots/04_enrollments_grades.png)

#### 5. Reports, Transcripts & Data Exchange
![Reports and Data Exchange](04_Screenshots/05_reports_export.png)

---

## 10. Testing and Results

Automated unit tests (`tests/test_system.py`) were executed with `python3 -m unittest discover -s tests -v`. All **9 tests passed** in 0.47s:

| Test Case | What It Verified | Result |
|---|---|---|
| `test_student_name_and_initials` | Name formatting, email normalization, initials, intake year slicing | Pass |
| `test_score_to_grade` | Boundary mapping (`94 -> A`, `85 -> A-`, `76 -> B`, `49.5 -> F`) | Pass |
| `test_standing` | Dean's List, Good Standing, Probation, and ungraded state | Pass |
| `test_invalid_inputs_rejected` | Rejects bad IDs, emails, phones, course codes, out-of-range scores | Pass |
| `test_weighted_gpa_skips_ungraded` | Correctly weights credits and ignores ungraded courses | Pass |
| `test_student_crud_and_duplicate_block` | Add, duplicate ID/email block, update, search, auto ID, delete | Pass |
| `test_enrollment_grading_cascade_and_transcript` | Enrollment duplicate block, grade upsert, GPA math, cascading delete | Pass |
| `test_seed_and_csv_import_export` | Idempotent seed, CSV import (`3 added, 1 skipped`), CSV/TXT exports | Pass |
| `test_dashboard_summary_metrics` | KPI totals, average GPA, department count | Pass |

In addition, all five GUI screens were smoke-tested headlessly under `xvfb-run`, confirming that every screen loads, searches, filters, and refreshes cleanly without runtime errors.

---

## 11. Challenges and Limitations

### Challenges Solved
- **SQLite foreign keys are disabled by default:** Solved by running `PRAGMA foreign_keys = ON;` inside `DatabaseManager.connect()` for every connection.
- **Keeping dropdowns synced across tabs:** Solved with an `on_data_change` callback in `StudentManagementApp` that refreshes dependent tabs whenever records change.
- **Duplicate handling during CSV import:** Solved using Python `set`s to catch duplicates both inside the uploaded file and against existing database rows.

### Current Limitations
- Single-user local desktop app (no login/role-based authentication yet).
- No attendance tracking module or automated email notifications.
- Charts are rendered on a basic Tkinter Canvas rather than interactive plotting widgets.

---

## 12. Conclusion

The Smart Student Management System satisfies all IT301 functional, database, GUI, programming, and documentation requirements. It demonstrates clean modular Python design, reliable SQLite persistence with parameterized queries and cascading relationships, thorough input validation, and an easy-to-use desktop interface.

Future improvements could include user login with Admin/Instructor roles, attendance tracking, PDF transcript generation, and migrating the backend to PostgreSQL or a web frontend for multi-user campus access.

---

## 13. References

1. Python Software Foundation — `sqlite3` documentation: https://docs.python.org/3/library/sqlite3.html
2. Python Software Foundation — `tkinter` / `ttk` documentation: https://docs.python.org/3/library/tkinter.html
3. Python Software Foundation — `csv` module documentation: https://docs.python.org/3/library/csv.html
4. SQLite Foreign Key Support: https://www.sqlite.org/foreignkeys.html
5. Course Material: Dr. Ahmed Ali Mohammed Warad, *IT301 – Advanced Programming Tools Project Guidelines*, 2026–2027.
