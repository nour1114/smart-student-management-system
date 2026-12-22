"""Courses catalog management screen (CRUD, search, and enrollment counts)."""

import tkinter as tk
from tkinter import messagebox, ttk

from config import DEPARTMENTS, SEMESTERS
from models import DatabaseError, ValidationError


class CoursesTab(ttk.Frame):
    """Form and table for managing university courses."""

    def __init__(self, parent, course_service, set_status, on_data_change):
        super().__init__(parent, style="Main.TFrame")
        self.course_service = course_service
        self.set_status = set_status
        self.on_data_change = on_data_change

        self.code_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.dept_var = tk.StringVar(value=DEPARTMENTS[0])
        self.credits_var = tk.StringVar(value="3")
        self.instructor_var = tk.StringVar()
        self.semester_var = tk.StringVar(value=SEMESTERS[0])

        self.search_var = tk.StringVar()
        self.filter_dept_var = tk.StringVar(value="All")

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ttk.Frame(self, style="Main.TFrame")
        header.pack(fill="x", padx=20, pady=(16, 10))
        ttk.Label(header, text="Course Catalog", style="Heading.TLabel").pack(side="left")

        form_card = ttk.Frame(self, style="Card.TFrame", padding=14)
        form_card.pack(fill="x", padx=20, pady=(0, 12))
        for col in (1, 3, 5):
            form_card.columnconfigure(col, weight=1)

        ttk.Label(form_card, text="Course Code:", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 6), pady=5)
        self.code_entry = ttk.Entry(form_card, textvariable=self.code_var)
        self.code_entry.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=5)

        ttk.Label(form_card, text="Course Name:", style="Card.TLabel").grid(row=0, column=2, sticky="w", padx=(0, 6), pady=5)
        ttk.Entry(form_card, textvariable=self.name_var).grid(row=0, column=3, columnspan=3, sticky="ew", pady=5)

        ttk.Label(form_card, text="Department:", style="Card.TLabel").grid(row=1, column=0, sticky="w", padx=(0, 6), pady=5)
        ttk.Combobox(
            form_card, textvariable=self.dept_var, values=DEPARTMENTS, state="readonly"
        ).grid(row=1, column=1, sticky="ew", padx=(0, 12), pady=5)

        ttk.Label(form_card, text="Instructor:", style="Card.TLabel").grid(row=1, column=2, sticky="w", padx=(0, 6), pady=5)
        ttk.Entry(form_card, textvariable=self.instructor_var).grid(row=1, column=3, sticky="ew", padx=(0, 12), pady=5)

        meta = ttk.Frame(form_card, style="Card.TFrame")
        meta.grid(row=1, column=4, columnspan=2, sticky="ew", pady=5)
        ttk.Label(meta, text="Credits:", style="Card.TLabel").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            meta, textvariable=self.credits_var, values=("1", "2", "3", "4", "5", "6"), state="readonly", width=4
        ).pack(side="left", padx=(0, 12))
        ttk.Label(meta, text="Semester:", style="Card.TLabel").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            meta, textvariable=self.semester_var, values=SEMESTERS, state="readonly", width=12
        ).pack(side="left", fill="x", expand=True)

        btn_row = ttk.Frame(form_card, style="Card.TFrame")
        btn_row.grid(row=2, column=0, columnspan=6, sticky="w", pady=(10, 0))
        ttk.Button(btn_row, text="Add Course", style="Primary.TButton", command=self._add_course).pack(side="left", padx=(0, 8))
        ttk.Button(btn_row, text="Update Selected", command=self._update_course).pack(side="left", padx=(0, 8))
        ttk.Button(btn_row, text="Delete Selected", style="Danger.TButton", command=self._delete_course).pack(side="left", padx=(0, 8))
        ttk.Button(btn_row, text="Clear Form", command=self._clear_form).pack(side="left")

        filter_bar = ttk.Frame(self, style="Main.TFrame")
        filter_bar.pack(fill="x", padx=20, pady=(0, 8))

        ttk.Label(filter_bar, text="Search:", style="Main.TLabel").pack(side="left", padx=(0, 6))
        search_entry = ttk.Entry(filter_bar, textvariable=self.search_var, width=28)
        search_entry.pack(side="left", padx=(0, 12))
        search_entry.bind("<KeyRelease>", lambda _e: self.refresh())

        ttk.Label(filter_bar, text="Department:", style="Main.TLabel").pack(side="left", padx=(0, 6))
        dept_filter = ttk.Combobox(
            filter_bar, textvariable=self.filter_dept_var, values=("All",) + DEPARTMENTS, state="readonly", width=22
        )
        dept_filter.pack(side="left", padx=(0, 8))
        dept_filter.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Button(filter_bar, text="Reset", command=self._reset_filters).pack(side="left")
        self.count_label = ttk.Label(filter_bar, text="", style="Muted.TLabel")
        self.count_label.pack(side="right")

        table_card = ttk.Frame(self, style="Card.TFrame", padding=6)
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        columns = ("code", "name", "department", "credits", "instructor", "semester", "enrolled")
        headings = ("Code", "Course Name", "Department", "Credits", "Instructor", "Semester", "Enrolled")
        widths = (85, 230, 175, 65, 165, 105, 75)

        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", selectmode="browse")
        for col, heading, width in zip(columns, headings, widths):
            self.tree.heading(col, text=heading)
            self.tree.column(col, width=width, anchor="w" if col in ("name", "department", "instructor") else "center")

        self.tree.tag_configure("alt", background="#F8FAFC")
        scroll_y = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

    def _clear_form(self) -> None:
        self.code_entry.configure(state="normal")
        self.code_var.set("")
        self.name_var.set("")
        self.dept_var.set(DEPARTMENTS[0])
        self.credits_var.set("3")
        self.instructor_var.set("")
        self.semester_var.set(SEMESTERS[0])
        self.tree.selection_remove(self.tree.selection())

    def _reset_filters(self) -> None:
        self.search_var.set("")
        self.filter_dept_var.set("All")
        self.refresh()

    def _on_row_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        code = self.tree.item(selected[0], "values")[0]
        course = self.course_service.get_course(code)
        if not course:
            return
        self.code_entry.configure(state="normal")
        self.code_var.set(course.course_code)
        self.code_entry.configure(state="readonly")
        self.name_var.set(course.course_name)
        self.dept_var.set(course.department)
        self.credits_var.set(str(course.credits))
        self.instructor_var.set(course.instructor)
        self.semester_var.set(course.semester)

    def _add_course(self) -> None:
        try:
            course = self.course_service.add_course(
                course_code=self.code_var.get(),
                course_name=self.name_var.get(),
                department=self.dept_var.get(),
                credits=self.credits_var.get(),
                instructor=self.instructor_var.get(),
                semester=self.semester_var.get(),
            )
        except ValidationError as exc:
            messagebox.showwarning("Invalid Course Data", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        self._clear_form()
        self.refresh()
        self.on_data_change()
        msg = f"Added course {course.course_code} ({course.course_name})."
        self.set_status(msg)
        messagebox.showinfo("Success", msg, parent=self)

    def _update_course(self) -> None:
        code = self.code_var.get().strip()
        if not code:
            messagebox.showinfo("Select Course", "Click a course row in the table first.", parent=self)
            return
        try:
            course = self.course_service.update_course(
                course_code=code,
                course_name=self.name_var.get(),
                department=self.dept_var.get(),
                credits=self.credits_var.get(),
                instructor=self.instructor_var.get(),
                semester=self.semester_var.get(),
            )
        except ValidationError as exc:
            messagebox.showwarning("Validation Error", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        self.refresh()
        self.on_data_change()
        msg = f"Updated course {course.course_code}."
        self.set_status(msg)
        messagebox.showinfo("Updated", msg, parent=self)

    def _delete_course(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Course", "Please select a course to delete.", parent=self)
            return
        vals = self.tree.item(selected[0], "values")
        code, name, enrolled = vals[0], vals[1], vals[6]
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete course {code} ({name})?\nThis will remove {enrolled} enrollment record(s) and their grades.",
            parent=self,
        )
        if not confirm:
            return
        try:
            self.course_service.delete_course(code)
        except (ValidationError, DatabaseError) as exc:
            messagebox.showerror("Delete Failed", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        self._clear_form()
        self.refresh()
        self.on_data_change()
        self.set_status(f"Deleted course {code}.")

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            courses = self.course_service.list_courses(
                search_text=self.search_var.get(),
                department=self.filter_dept_var.get(),
            )
            counts = self.course_service.enrollment_counts()
        except DatabaseError as exc:
            self.set_status(str(exc), is_error=True)
            return

        for idx, c in enumerate(courses):
            tag = ("alt",) if idx % 2 == 1 else ()
            row = c.to_table_row() + (counts.get(c.course_code, 0),)
            self.tree.insert("", "end", values=row, tags=tag)

        self.count_label.configure(text=f"{len(courses)} course(s) shown")
