# Presentation Outline, Live Demo Script & Viva Prep

Use this guide to prepare your **8–10 minute presentation** and **5-minute live demo + discussion** for IT301.

---

## 1. Slide Outline (9 Slides — ~8–9 Minutes)

1. **Title Slide** — Project name, course (`IT301`), Dr. Ahmed Ali Mohammed Warad, team members (Nour Elsayed, Malak Mohamed, Shahd Fathy).
2. **Problem Overview** — Why spreadsheets and manual lists cause duplicates, typos, and slow GPA calculation.
3. **Proposed Solution** — Desktop Python app with normalized SQLite storage, automated validation, GPA calculation, and reporting.
4. **System Features** — Dashboard, Student CRUD, Course CRUD, Enrollments & Grades, Transcripts/Rankings, CSV Import/Export.
5. **Technologies Used** — Python 3.12, Tkinter (`ttk`), SQLite, `csv`, `logging`, `unittest` (zero external installs).
6. **System Architecture** — Show the 3-layer diagram from `docs/TECHNICAL_REPORT.md` (GUI → Services/Validation → SQLite).
7. **Database Design** — Show the ER diagram (`students`, `courses`, `enrollments`, `grades`) and explain `FOREIGN KEY`, `UNIQUE`, and `ON DELETE CASCADE`.
8. **Screenshots & Testing Results** — Live screenshots of the 5 screens + summary of the 9/9 passing unit tests.
9. **Limitations & Conclusion** — Honest limitations (no login yet, local single-user DB) and future extensions.

---

## 2. Live Demo Script (5 Minutes — Covers All 8 Required Actions)

| # | Required Action | What to Do in the App |
|---|---|---|
| 1 | Start the application | Run `python3 main.py`. Show the Dashboard KPIs and charts. |
| 2 | Add new data | Go to **Students**, click **Auto** for ID, enter a student, click **Add Student**. |
| 3 | Search existing data | Type `"Omar"` in the search bar, filter by Department, then click **Reset**. |
| 4 | Update information | Click the new student row, change level or phone, click **Update Selected**. |
| 5 | Delete a record | Select the temporary test student and click **Delete Selected** → confirm. |
| 6 | Display reports | Open **Reports & Export**, pick `2026001 - Omar Hassan` (transcript), toggle **At-Risk (< 2.0)**, and export a CSV/TXT file. |
| 7 | Demonstrate input validation | Try adding a student with email `bad-email` or midterm score `55` (max is 40) to trigger the warning dialog. |
| 8 | Handle an invalid operation | Try enrolling `2026001` in `IT301` for `Fall 2026` again → show the duplicate enrollment error message caught cleanly. |

*(Bonus demo if time permits: import `sample_students.csv` from Reports & Export — it adds 3 new students and skips row 5 because `2026001` already exists!)*

---

## 3. Sample Discussion Questions & Talking Points

1. **Why did you select Python for your project?**
   - Clear syntax, built-in `sqlite3` and `tkinter` modules (no extra installs), strong support for OOP and data structures, and fast development for a desktop prototype.

2. **Why did you choose SQLite instead of MySQL?**
   - It is serverless, runs offline on any laptop/lab PC, stores data in one file (`data/students.db`), and still enforces real relational features (`PRIMARY KEY`, `FOREIGN KEY`, `CHECK`, `UNIQUE`, transactions).

3. **Which Python data structures did you use, and why?**
   - **Tuples** for fixed constants (`DEPARTMENTS`, `SEMESTERS`, `GRADE_SCALE`) so they can't be modified accidentally.
   - **Dictionaries** for fast lookups (`GRADE_POINTS`, department counts, grade counts, dashboard summary).
   - **Lists** for ordered query results, filtered rows, and transcript output lines.
   - **Sets** for fast `O(1)` duplicate detection during CSV import (`existing_ids`, `existing_emails`, `seen_in_file`) and ID suggestion.

4. **How does your application validate user input?**
   - All validation lives in `validators.py`: string methods/slicing for names, IDs, emails (`@` index & domain check), and course codes (`IT301` split into prefix/number), plus `try/except ValueError` for numeric fields (level, credits, midterm 0–40, final 0–60). SQLite `CHECK` and `UNIQUE` constraints add a second safety layer.

5. **What happens if a database operation fails?**
   - Inside `DatabaseManager.connect()`, any `sqlite3.Error` triggers `conn.rollback()` so partial writes are never saved, logs the error to `data/app.log`, and raises either a friendly `ValidationError` (for duplicate/integrity conflicts) or `DatabaseError` caught by the GUI and shown cleanly via `messagebox` and the status bar.

6. **How did you organize your source code?**
   - By responsibility: `config.py` (settings), `models.py` (OOP classes & exceptions), `database.py` (SQLite wrapper & seeding), `validators.py` (input checks), `services.py` (CRUD queries), `reports.py` (GPA & CSV/TXT), `gui/` (one module per screen), and `tests/` (unit tests).

7. **What are the main limitations of your system?**
   - Single-user local database with no login/role permissions, basic Canvas charts instead of interactive plots, no attendance tracking, and TXT transcripts instead of formatted PDFs.

8. **How could the system be extended in the future?**
   - Add user authentication (Admin vs Instructor vs Student), attendance tracking, PDF transcript generation (e.g., `reportlab`), automated backup, and a web/API version using Flask or FastAPI with PostgreSQL.
