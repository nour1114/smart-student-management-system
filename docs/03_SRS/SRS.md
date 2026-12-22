# Software Requirements Specification (SRS)
## Smart Student Management System
**Course:** IT301 – Advanced Programming Tools  
**Version:** 1.0  
**Repository:** https://github.com/nour1114/smart-student-management-system

> Prepared from the inspected repository documentation and schema. Verify every requirement against the final application before submission.

## 1. Introduction
### 1.1 Purpose
This document specifies the functional and non-functional requirements of a desktop application for managing student records, courses, enrollments, grades, academic performance, transcripts, and CSV exchange.

### 1.2 Scope
The system is a Python desktop application using Tkinter/ttk and a local SQLite database. It is intended for academic staff or an operator maintaining academic records. It is not described as a web or multi-user network service.

### 1.3 Intended audience
Project team, course instructor, testers, and users.

## 2. Overall Description
### 2.1 Product perspective
A standalone desktop system. The entry point initializes the database and launches the GUI.

### 2.2 User class
Academic staff/operator. Separate authenticated roles are not specified in the inspected project description.

### 2.3 Operating environment
Python, Tkinter/ttk, SQLite, and a desktop operating system with Tk support.

### 2.4 Constraints and assumptions
- Data is stored locally in SQLite.
- The user has access to the machine and database file.
- Grade inputs use a midterm range of 0–40 and final exam range of 0–60.
- Department, semester, level, and status values follow configured application choices.

## 3. Functional Requirements
- **FR-01 Student management:** create, view, update, delete, search, and filter student records.
- **FR-02 Course management:** create, view, update, delete, search, and filter course records.
- **FR-03 Enrollment management:** enroll a student in a course for a semester and drop an enrollment; duplicate enrollment for the same student/course/semester must be prevented.
- **FR-04 Grade management:** enter/update midterm and final marks and derive total score, letter grade, and GPA points.
- **FR-05 Dashboard:** display summary indicators and visual summaries for academic data.
- **FR-06 GPA and standing:** calculate credit-weighted GPA from graded enrollments and show academic standing according to configured thresholds.
- **FR-07 Transcript and rankings:** generate student transcript and GPA ranking views, including configured Dean's List and at-risk filters.
- **FR-08 CSV exchange:** import student data from CSV and export supported student/grade data to CSV.
- **FR-09 Transcript export:** save a transcript as a text file.
- **FR-10 Validation and errors:** validate user input, provide understandable error feedback, and log handled operational errors.

## 4. External Interface Requirements
### 4.1 User interface
Tkinter desktop window with navigation and screens for Dashboard, Students, Courses, Enrollments/Grading, and Reports.

### 4.2 Software interfaces
GUI communicates with application services; services use validation/domain logic and database access; reporting functions prepare summaries and export files.

### 4.3 Hardware interfaces
No specialized hardware is required.

## 5. Non-Functional Requirements
- **NFR-01 Usability:** screens and operations should be clearly grouped, with validation feedback.
- **NFR-02 Data integrity:** primary keys, unique constraints, checks, and foreign keys protect stored data.
- **NFR-03 Reliability:** database operations should handle failures without leaving partial writes.
- **NFR-04 Maintainability:** GUI, services, validation, models, database access, and reporting should remain separated.
- **NFR-05 Portability:** should run wherever a compatible Python and Tkinter installation is available.
- **NFR-06 Security boundary:** authentication, authorization, encryption at rest, and remote access controls are not established by the inspected project documentation. Treat this as a local academic application, not a hardened production student-record system.

## 6. Data Requirements
The database entities are students, courses, enrollments, and grades. Their relationships and constraints are shown in [the ERD](../02_Database/database_erd.svg). The local SQLite file is the persistent store. Automated backup/retention policy is not specified.

## 7. Use Cases
### UC-01 Register a student
Operator opens Students, enters required details, submits, and receives success or validation feedback.

### UC-02 Create a course
Operator opens Courses, enters course details, and saves. Duplicate course codes are rejected.

### UC-03 Enroll and grade
Operator selects a student and course, creates an enrollment, then enters midterm/final scores. The application derives grade information.

### UC-04 Review performance
Operator opens Reports and views a transcript, GPA, ranking, or configured academic filter.

### UC-05 Exchange data
Operator imports a student CSV or exports supported records/transcripts.

## 8. Acceptance Criteria
1. Valid student records can be created and retrieved; duplicate IDs/emails are rejected.
2. Course records can be created/edited and invalid credit values are rejected.
3. Duplicate student/course/semester enrollment is blocked.
4. Scores outside allowed ranges are rejected.
5. Dependent records follow the database's declared foreign-key delete behavior.
6. GPA/transcript output reflects graded course credits.
7. CSV/TXT operations produce the expected files and useful feedback.

## 9. Out of Scope / Known Limitations
Online portal, cloud synchronization, multi-user concurrency, authentication, role-based authorization, automated backups, audit trail, and email notifications are not claimed as implemented here.

## Appendix
- [Architecture diagram](../01_Architecture/application_architecture.svg)
- [Database ERD](../02_Database/database_erd.svg)
- [Screenshot capture checklist](../04_Screenshots/SCREENSHOT_CAPTURE_GUIDE.md)
