# Database Design

**DBMS:** SQLite 3  
**Schema source:** `schema.sql`

## Entities and relationships
- `students` to `enrollments`: one-to-many.
- `courses` to `enrollments`: one-to-many.
- `enrollments` to `grades`: one-to-zero-or-one; the grade record references a unique enrollment.

## Integrity rules represented in the schema
- Student ID and course code are primary keys.
- Student email is unique.
- Student level is constrained to 1–4.
- Student status is constrained to Active, Inactive, or Graduated.
- Course credits are constrained to 1–6.
- Duplicate student/course/semester enrollment is prevented.
- Midterm score is 0–40 and final exam is 0–60.
- Foreign keys cascade deletes to dependent records.

## GPA
The application calculates credit-weighted GPA using graded courses. Ungraded enrollments are excluded from the GPA denominator.

See [ERD](database_erd.svg) and [schema.sql](schema.sql).
