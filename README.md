# Smart Student Management System (IT301)

A desktop Python application built with **Tkinter** and **SQLite** for the **IT301 – Advanced Programming Tools** semester project (Department of Software Engineering, Third Year, 2026–2027).

The system lets academic staff manage students, courses, enrollments, and grades (midterm out of 40 + final exam out of 60), automatically calculate credit-weighted GPA and academic standing, view dashboard statistics, generate plain-text transcripts, and import/export records via CSV.

## Main Features

- **Dashboard Overview**: Live KPI cards (total students, active courses, enrollments, average GPA) and two native Tkinter Canvas bar charts (students by department and grade distribution).
- **Student Management (CRUD)**: Add, update, delete, and search students by ID, name, or email; filter by department and status; auto-suggest the next available student ID.
- **Course Management (CRUD)**: Manage course codes, names, credit hours, instructors, departments, and semesters, with live enrolled-student counts.
- **Enrollments & Grading**: Register students in courses (with duplicate prevention), drop enrollments, and enter/update midterm (0–40) and final (0–60) scores with live total, letter grade, and GPA preview.
- **Transcripts & Academic Reports**: Generate formatted student transcripts, export them as `.txt`, rank students by cumulative GPA, and filter Dean's List (`>= 3.5`) or at-risk (`< 2.0`) students.
- **CSV Import & Export**: Export students and grade sheets to CSV, and bulk-import students from CSV (`sample_students.csv` included) with validation and duplicate skipping.
- **Validation & Logging**: Parameterized SQLite queries, foreign key constraints with cascading deletes, input validation, `try/except` error handling, and error logging to `data/app.log`.

## Installation Requirements

- **Python**: 3.10 or newer (developed and tested on Python 3.12).
- **Operating System**: Windows, macOS, or Linux (with Tkinter available).
- On Ubuntu/Debian Linux, if Tkinter is missing, install it with:
  ```bash
  sudo apt-get install python3-tk
  ```

## Required Python Libraries

This project uses **only the Python standard library** — no `pip install` step is needed:

- `sqlite3` (database persistence)
- `tkinter` / `ttk` (desktop GUI)
- `csv`, `pathlib`, `datetime`, `logging`, `dataclasses`, `unittest`

## How to Run the Application

1. Open a terminal inside the project folder (`student_management_system/`).
2. Run:
   ```bash
   python3 main.py
   ```
   *(On Windows, use `python main.py`.)*

To run the automated unit tests:
```bash
python3 -m unittest discover -s tests -v
```

## Database Setup

- No external database server is needed.
- When you run `main.py` for the first time, `DatabaseManager.init_db()` reads `schema.sql` and creates `data/students.db` with four normalized tables:
  1. `students`
  2. `courses`
  3. `enrollments`
  4. `grades`
- If the database is empty, `seed_sample_data()` inserts 10 sample students, 6 courses, and 22 enrollment/grade records so the app is ready to demonstrate right away.
- To reset the database to fresh starter data, delete `data/students.db` and run `python3 main.py` again.

## Project Structure

```text
student_management_system/
├── main.py                  # Entry point (init DB, seed if empty, launch GUI)
├── config.py                # Paths, constants, GPA scale, color palette
├── schema.sql               # SQLite table creation script
├── database.py              # DatabaseManager, PRAGMA foreign_keys, logging, seed data
├── models.py                # Person, Student, Course, Enrollment, GradeRecord, exceptions
├── validators.py            # Input validation functions (strings, slicing, try/except)
├── services.py              # Parameterized SQLite CRUD & dashboard queries
├── reports.py               # GPA calculation, transcripts, CSV import/export
├── sample_students.csv      # Sample file to test CSV import & duplicate handling
├── requirements.txt         # Standard library notes
├── data/                    # Created automatically (students.db, app.log)
├── exports/                 # Default folder for saved CSV/TXT exports
├── gui/
│   ├── app.py               # Main window, sidebar navigation, theme, status bar
│   ├── dashboard_tab.py     # KPI cards and Canvas charts
│   ├── students_tab.py      # Student CRUD + search/filters
│   ├── courses_tab.py       # Course CRUD + search/filters
│   ├── enrollments_tab.py   # Enroll/drop + midterm/final grade editor
│   └── reports_tab.py       # Transcript viewer, rankings, CSV import/export
├── tests/
│   └── test_system.py       # Automated unittest suite
└── docs/
    ├── README.md                # Documentation index
    ├── TECHNICAL_REPORT.md      # Technical report draft + Mermaid diagrams
    ├── PRESENTATION_AND_VIVA.md # Presentation outline, demo script, viva prep
    └── 04_Screenshots/          # Application screenshots
```

## Screenshots

### Dashboard
![Dashboard](docs/04_Screenshots/01_dashboard.png)

### Students
![Students](docs/04_Screenshots/02_students.png)

### Courses
![Courses](docs/04_Screenshots/03_courses.png)

### Enrollments & Grades
![Enrollments and Grades](docs/04_Screenshots/04_enrollments_grades.png)

### Reports & Export
![Reports and Export](docs/04_Screenshots/05_reports_export.png)

## Team Members & Responsibilities

| Member Name | Primary Responsibilities |
|---|---|
| Nour Elsayed | Database schema (`schema.sql`), `database.py`, OOP models (`models.py`), `config.py` |
| Malak Mohamed | Validation (`validators.py`), CRUD services (`services.py`), GPA & CSV reports (`reports.py`) |
| Shahd Fathy | Tkinter GUI (`gui/`), unit tests (`tests/test_system.py`), documentation & presentation |

## AI Assistance Acknowledgment

In accordance with Section 13 of the IT301 project guidelines, AI assistance was used during development to help structure the initial codebase, refine validation and reporting logic, and draft technical documentation. Before final submission, all team members should review, test, customize, and verify every module so they can explain and modify the implementation during the project discussion.





fork and pull request sumbission
