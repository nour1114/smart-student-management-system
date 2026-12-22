"""Enrollments and Grades screen."""

import tkinter as tk
from tkinter import messagebox, ttk

from config import SEMESTERS
from models import DatabaseError, ValidationError, score_to_grade


class EnrollmentsTab(ttk.Frame):
    """Register students in courses, drop enrollments, and record/edit grades."""

    def __init__(self, parent, student_service, course_service, enrollment_service, set_status, on_data_change):
        super().__init__(parent, style="Main.TFrame")
        self.student_service = student_service
        self.course_service = course_service
        self.enrollment_service = enrollment_service
        self.set_status = set_status
        self.on_data_change = on_data_change

        self.enroll_student_var = tk.StringVar()
        self.enroll_course_var = tk.StringVar()
        self.enroll_semester_var = tk.StringVar(value=SEMESTERS[0])

        self.selected_enrollment_id: int | None = None
        self.selected_label_var = tk.StringVar(value="Select a row below to edit its grade")
        self.midterm_var = tk.StringVar()
        self.final_var = tk.StringVar()
        self.preview_var = tk.StringVar(value="Total: -  |  Letter: -  |  Points: -")

        self.search_var = tk.StringVar()
        self.filter_course_var = tk.StringVar(value="All")
        self.filter_semester_var = tk.StringVar(value="All")

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ttk.Frame(self, style="Main.TFrame")
        header.pack(fill="x", padx=20, pady=(16, 10))
        ttk.Label(header, text="Enrollments & Grades", style="Heading.TLabel").pack(side="left")

        # Top two side-by-side panels
        top_row = ttk.Frame(self, style="Main.TFrame")
        top_row.pack(fill="x", padx=20, pady=(0, 12))
        top_row.columnconfigure(0, weight=1, uniform="top")
        top_row.columnconfigure(1, weight=1, uniform="top")

        # Enroll card
        enroll_card = ttk.Frame(top_row, style="Card.TFrame", padding=14)
        enroll_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        enroll_card.columnconfigure(1, weight=1)
        ttk.Label(enroll_card, text="Enroll Student in Course", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )

        ttk.Label(enroll_card, text="Student:", style="Card.TLabel").grid(row=1, column=0, sticky="w", padx=(0, 6), pady=4)
        self.student_combo = ttk.Combobox(enroll_card, textvariable=self.enroll_student_var, state="readonly")
        self.student_combo.grid(row=1, column=1, sticky="ew", pady=4)

        ttk.Label(enroll_card, text="Course:", style="Card.TLabel").grid(row=2, column=0, sticky="w", padx=(0, 6), pady=4)
        self.course_combo = ttk.Combobox(enroll_card, textvariable=self.enroll_course_var, state="readonly")
        self.course_combo.grid(row=2, column=1, sticky="ew", pady=4)

        sem_row = ttk.Frame(enroll_card, style="Card.TFrame")
        sem_row.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Label(sem_row, text="Semester:", style="Card.TLabel").pack(side="left", padx=(0, 6))
        ttk.Combobox(
            sem_row, textvariable=self.enroll_semester_var, values=SEMESTERS, state="readonly", width=13
        ).pack(side="left")
        ttk.Button(sem_row, text="Enroll Student", style="Primary.TButton", command=self._enroll).pack(side="right")

        # Grade editor card
        grade_card = ttk.Frame(top_row, style="Card.TFrame", padding=14)
        grade_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        grade_card.columnconfigure(1, weight=1)
        grade_card.columnconfigure(3, weight=1)
        ttk.Label(grade_card, text="Record / Update Grade", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 4)
        )
        ttk.Label(grade_card, textvariable=self.selected_label_var, style="Muted.TLabel").grid(
            row=1, column=0, columnspan=4, sticky="w", pady=(0, 6)
        )

        ttk.Label(grade_card, text="Midterm (0-40):", style="Card.TLabel").grid(row=2, column=0, sticky="w", padx=(0, 6), pady=4)
        mid_entry = ttk.Entry(grade_card, textvariable=self.midterm_var, width=8)
        mid_entry.grid(row=2, column=1, sticky="ew", padx=(0, 10), pady=4)
        mid_entry.bind("<KeyRelease>", lambda _e: self._update_preview())

        ttk.Label(grade_card, text="Final (0-60):", style="Card.TLabel").grid(row=2, column=2, sticky="w", padx=(0, 6), pady=4)
        fin_entry = ttk.Entry(grade_card, textvariable=self.final_var, width=8)
        fin_entry.grid(row=2, column=3, sticky="ew", pady=4)
        fin_entry.bind("<KeyRelease>", lambda _e: self._update_preview())

        ttk.Label(grade_card, textvariable=self.preview_var, style="Card.TLabel").grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(8, 0)
        )
        actions = ttk.Frame(grade_card, style="Card.TFrame")
        actions.grid(row=3, column=2, columnspan=2, sticky="e", pady=(8, 0))
        ttk.Button(actions, text="Save Grade", style="Primary.TButton", command=self._save_grade).pack(side="left", padx=(0, 6))
        ttk.Button(actions, text="Drop", style="Danger.TButton", command=self._drop_enrollment).pack(side="left")

        # Filter bar
        filter_bar = ttk.Frame(self, style="Main.TFrame")
        filter_bar.pack(fill="x", padx=20, pady=(0, 8))

        ttk.Label(filter_bar, text="Search:", style="Main.TLabel").pack(side="left", padx=(0, 6))
        search_entry = ttk.Entry(filter_bar, textvariable=self.search_var, width=24)
        search_entry.pack(side="left", padx=(0, 12))
        search_entry.bind("<KeyRelease>", lambda _e: self._load_table())

        ttk.Label(filter_bar, text="Course:", style="Main.TLabel").pack(side="left", padx=(0, 6))
        self.filter_course_combo = ttk.Combobox(filter_bar, textvariable=self.filter_course_var, state="readonly", width=10)
        self.filter_course_combo.pack(side="left", padx=(0, 12))
        self.filter_course_combo.bind("<<ComboboxSelected>>", lambda _e: self._load_table())

        ttk.Label(filter_bar, text="Semester:", style="Main.TLabel").pack(side="left", padx=(0, 6))
        sem_filter = ttk.Combobox(
            filter_bar, textvariable=self.filter_semester_var, values=("All",) + SEMESTERS, state="readonly", width=12
        )
        sem_filter.pack(side="left", padx=(0, 8))
        sem_filter.bind("<<ComboboxSelected>>", lambda _e: self._load_table())

        ttk.Button(filter_bar, text="Reset", command=self._reset_filters).pack(side="left")
        self.count_label = ttk.Label(filter_bar, text="", style="Muted.TLabel")
        self.count_label.pack(side="right")

        # Treeview table
        table_card = ttk.Frame(self, style="Card.TFrame", padding=6)
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        columns = ("eid", "sid", "student", "code", "course", "semester", "mid", "final", "total", "letter", "pts")
        headings = ("ID", "Student ID", "Student Name", "Code", "Course Name", "Semester", "Mid /40", "Final /60", "Total", "Grade", "GPA")
        widths = (45, 90, 145, 70, 190, 95, 65, 70, 60, 58, 55)

        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", selectmode="browse")
        for col, heading, width in zip(columns, headings, widths):
            self.tree.heading(col, text=heading)
            self.tree.column(col, width=width, anchor="w" if col in ("student", "course") else "center")

        self.tree.tag_configure("alt", background="#F8FAFC")
        scroll_y = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

    def _update_preview(self) -> None:
        try:
            mid = float(self.midterm_var.get().strip())
            fin = float(self.final_var.get().strip())
            if 0 <= mid <= 40 and 0 <= fin <= 60:
                total = round(mid + fin, 2)
                letter, pts = score_to_grade(total)
                self.preview_var.set(f"Total: {total:.1f}  |  Letter: {letter}  |  Points: {pts:.1f}")
                return
        except ValueError:
            pass
        self.preview_var.set("Total: -  |  Letter: -  |  Points: -")

    def _on_row_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        vals = self.tree.item(selected[0], "values")
        self.selected_enrollment_id = int(vals[0])
        self.selected_label_var.set(f"{vals[1]} ({vals[2]})  —  {vals[3]} ({vals[5]})")
        self.midterm_var.set("" if vals[6] == "-" else vals[6])
        self.final_var.set("" if vals[7] == "-" else vals[7])
        self._update_preview()

    def _enroll(self) -> None:
        s_val = self.enroll_student_var.get().strip()
        c_val = self.enroll_course_var.get().strip()
        if not s_val or not c_val:
            messagebox.showwarning("Missing Selection", "Select both a student and a course.", parent=self)
            return
        # Pull ID / code before " - "
        student_id = s_val.split(" - ")[0].strip()
        course_code = c_val.split(" - ")[0].strip()

        try:
            self.enrollment_service.enroll_student(student_id, course_code, self.enroll_semester_var.get())
        except (ValidationError, DatabaseError) as exc:
            messagebox.showwarning("Cannot Enroll", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        self._load_table()
        self.on_data_change()
        msg = f"Enrolled {student_id} in {course_code} ({self.enroll_semester_var.get()})."
        self.set_status(msg)
        messagebox.showinfo("Enrolled", msg, parent=self)

    def _save_grade(self) -> None:
        if self.selected_enrollment_id is None:
            messagebox.showinfo("Select Enrollment", "Click an enrollment row in the table first.", parent=self)
            return
        try:
            record = self.enrollment_service.save_grade(
                self.selected_enrollment_id,
                self.midterm_var.get(),
                self.final_var.get(),
            )
        except (ValidationError, DatabaseError) as exc:
            messagebox.showwarning("Invalid Grade", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        self._load_table()
        self.on_data_change()
        msg = f"Saved grade: {record.total_score:.1f} ({record.letter_grade}, {record.gpa_points:.1f} GPA)."
        self.set_status(msg)
        messagebox.showinfo("Grade Saved", msg, parent=self)

    def _drop_enrollment(self) -> None:
        if self.selected_enrollment_id is None:
            messagebox.showinfo("Select Enrollment", "Please select an enrollment row to drop.", parent=self)
            return
        confirm = messagebox.askyesno(
            "Confirm Drop",
            f"Drop this enrollment?\n{self.selected_label_var.get()}",
            parent=self,
        )
        if not confirm:
            return
        try:
            self.enrollment_service.drop_enrollment(self.selected_enrollment_id)
        except (ValidationError, DatabaseError) as exc:
            messagebox.showerror("Error", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        self.selected_enrollment_id = None
        self.selected_label_var.set("Select a row below to edit its grade")
        self.midterm_var.set("")
        self.final_var.set("")
        self._update_preview()
        self._load_table()
        self.on_data_change()
        self.set_status("Dropped enrollment.")

    def _reset_filters(self) -> None:
        self.search_var.set("")
        self.filter_course_var.set("All")
        self.filter_semester_var.set("All")
        self._load_table()

    def refresh(self) -> None:
        students = self.student_service.list_students()
        courses = self.course_service.list_courses()

        s_items = [f"{s.student_id} - {s.full_name}" for s in students]
        c_items = [f"{c.course_code} - {c.course_name}" for c in courses]
        self.student_combo.configure(values=s_items)
        self.course_combo.configure(values=c_items)
        self.filter_course_combo.configure(values=["All"] + [c.course_code for c in courses])

        if s_items and self.enroll_student_var.get() not in s_items:
            self.enroll_student_var.set(s_items[0])
        if c_items and self.enroll_course_var.get() not in c_items:
            self.enroll_course_var.set(c_items[0])
        if self.filter_course_var.get() not in (["All"] + [c.course_code for c in courses]):
            self.filter_course_var.set("All")

        self._load_table()

    def _load_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            rows = self.enrollment_service.list_enrollments(
                search_text=self.search_var.get(),
                course_code=self.filter_course_var.get(),
                semester=self.filter_semester_var.get(),
            )
        except DatabaseError as exc:
            self.set_status(str(exc), is_error=True)
            return

        for idx, r in enumerate(rows):
            tag = ("alt",) if idx % 2 == 1 else ()
            values = (
                r["enrollment_id"],
                r["student_id"],
                r["student_name"],
                r["course_code"],
                r["course_name"],
                r["semester"],
                "-" if r["midterm"] is None else f"{r['midterm']:.1f}",
                "-" if r["final_exam"] is None else f"{r['final_exam']:.1f}",
                "-" if r["total_score"] is None else f"{r['total_score']:.1f}",
                r["letter_grade"] or "IP",
                "-" if r["gpa_points"] is None else f"{r['gpa_points']:.1f}",
            )
            self.tree.insert("", "end", values=values, tags=tag)

        self.count_label.configure(text=f"{len(rows)} enrollment(s) shown")
