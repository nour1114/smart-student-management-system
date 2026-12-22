"""Students management screen (CRUD, auto ID suggestion, search, and filters)."""

import tkinter as tk
from tkinter import messagebox, ttk

from config import DEPARTMENTS, LEVELS, STUDENT_STATUSES
from models import DatabaseError, ValidationError


class StudentsTab(ttk.Frame):
    """Form and searchable table for managing student records."""

    def __init__(self, parent, student_service, set_status, on_data_change):
        super().__init__(parent, style="Main.TFrame")
        self.student_service = student_service
        self.set_status = set_status
        self.on_data_change = on_data_change

        self.id_var = tk.StringVar()
        self.first_var = tk.StringVar()
        self.last_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.dept_var = tk.StringVar(value=DEPARTMENTS[0])
        self.level_var = tk.StringVar(value="3")
        self.status_var = tk.StringVar(value=STUDENT_STATUSES[0])

        self.search_var = tk.StringVar()
        self.filter_dept_var = tk.StringVar(value="All")
        self.filter_status_var = tk.StringVar(value="All")

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ttk.Frame(self, style="Main.TFrame")
        header.pack(fill="x", padx=20, pady=(16, 10))
        ttk.Label(header, text="Student Records", style="Heading.TLabel").pack(side="left")

        # Entry form card
        form_card = ttk.Frame(self, style="Card.TFrame", padding=14)
        form_card.pack(fill="x", padx=20, pady=(0, 12))
        for col in (1, 3, 5, 7):
            form_card.columnconfigure(col, weight=1)

        ttk.Label(form_card, text="Student ID:", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 6), pady=5)
        id_row = ttk.Frame(form_card, style="Card.TFrame")
        id_row.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=5)
        self.id_entry = ttk.Entry(id_row, textvariable=self.id_var, width=12)
        self.id_entry.pack(side="left", fill="x", expand=True)
        ttk.Button(id_row, text="Auto", width=5, command=self._fill_next_id).pack(side="left", padx=(4, 0))

        ttk.Label(form_card, text="First Name:", style="Card.TLabel").grid(row=0, column=2, sticky="w", padx=(0, 6), pady=5)
        ttk.Entry(form_card, textvariable=self.first_var).grid(row=0, column=3, sticky="ew", padx=(0, 12), pady=5)

        ttk.Label(form_card, text="Last Name:", style="Card.TLabel").grid(row=0, column=4, sticky="w", padx=(0, 6), pady=5)
        ttk.Entry(form_card, textvariable=self.last_var).grid(row=0, column=5, sticky="ew", padx=(0, 12), pady=5)

        ttk.Label(form_card, text="Phone:", style="Card.TLabel").grid(row=0, column=6, sticky="w", padx=(0, 6), pady=5)
        ttk.Entry(form_card, textvariable=self.phone_var).grid(row=0, column=7, sticky="ew", pady=5)

        ttk.Label(form_card, text="Email:", style="Card.TLabel").grid(row=1, column=0, sticky="w", padx=(0, 6), pady=5)
        ttk.Entry(form_card, textvariable=self.email_var).grid(row=1, column=1, columnspan=3, sticky="ew", padx=(0, 12), pady=5)

        ttk.Label(form_card, text="Department:", style="Card.TLabel").grid(row=1, column=4, sticky="w", padx=(0, 6), pady=5)
        ttk.Combobox(
            form_card, textvariable=self.dept_var, values=DEPARTMENTS, state="readonly"
        ).grid(row=1, column=5, sticky="ew", padx=(0, 12), pady=5)

        lvl_status = ttk.Frame(form_card, style="Card.TFrame")
        lvl_status.grid(row=1, column=6, columnspan=2, sticky="ew", pady=5)
        ttk.Label(lvl_status, text="Year:", style="Card.TLabel").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            lvl_status, textvariable=self.level_var, values=[str(x) for x in LEVELS], state="readonly", width=4
        ).pack(side="left", padx=(0, 10))
        ttk.Label(lvl_status, text="Status:", style="Card.TLabel").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            lvl_status, textvariable=self.status_var, values=STUDENT_STATUSES, state="readonly", width=10
        ).pack(side="left", fill="x", expand=True)

        # Action buttons
        btn_row = ttk.Frame(form_card, style="Card.TFrame")
        btn_row.grid(row=2, column=0, columnspan=8, sticky="w", pady=(10, 0))
        ttk.Button(btn_row, text="Add Student", style="Primary.TButton", command=self._add_student).pack(side="left", padx=(0, 8))
        ttk.Button(btn_row, text="Update Selected", command=self._update_student).pack(side="left", padx=(0, 8))
        ttk.Button(btn_row, text="Delete Selected", style="Danger.TButton", command=self._delete_student).pack(side="left", padx=(0, 8))
        ttk.Button(btn_row, text="Clear Form", command=self._clear_form).pack(side="left")

        # Search and filter bar
        filter_bar = ttk.Frame(self, style="Main.TFrame")
        filter_bar.pack(fill="x", padx=20, pady=(0, 8))

        ttk.Label(filter_bar, text="Search:", style="Main.TLabel").pack(side="left", padx=(0, 6))
        search_entry = ttk.Entry(filter_bar, textvariable=self.search_var, width=28)
        search_entry.pack(side="left", padx=(0, 12))
        search_entry.bind("<KeyRelease>", lambda _e: self.refresh())

        ttk.Label(filter_bar, text="Department:", style="Main.TLabel").pack(side="left", padx=(0, 6))
        dept_filter = ttk.Combobox(
            filter_bar, textvariable=self.filter_dept_var, values=("All",) + DEPARTMENTS, state="readonly", width=21
        )
        dept_filter.pack(side="left", padx=(0, 12))
        dept_filter.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Label(filter_bar, text="Status:", style="Main.TLabel").pack(side="left", padx=(0, 6))
        status_filter = ttk.Combobox(
            filter_bar, textvariable=self.filter_status_var, values=("All",) + STUDENT_STATUSES, state="readonly", width=11
        )
        status_filter.pack(side="left", padx=(0, 8))
        status_filter.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Button(filter_bar, text="Reset", command=self._reset_filters).pack(side="left")
        self.count_label = ttk.Label(filter_bar, text="", style="Muted.TLabel")
        self.count_label.pack(side="right")

        # Treeview table
        table_card = ttk.Frame(self, style="Card.TFrame", padding=6)
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        columns = ("id", "name", "email", "phone", "department", "level", "status")
        headings = ("Student ID", "Full Name", "Email", "Phone", "Department", "Level", "Status")
        widths = (100, 175, 220, 120, 175, 70, 90)

        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", selectmode="browse")
        for col, heading, width in zip(columns, headings, widths):
            self.tree.heading(col, text=heading)
            self.tree.column(col, width=width, anchor="w" if col in ("name", "email", "department") else "center")

        self.tree.tag_configure("alt", background="#F8FAFC")
        scroll_y = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

    def _fill_next_id(self) -> None:
        try:
            self.id_var.set(self.student_service.suggest_next_id("2026"))
        except Exception as exc:
            self.set_status(f"Could not suggest ID: {exc}", is_error=True)

    def _clear_form(self) -> None:
        self.id_var.set("")
        self.first_var.set("")
        self.last_var.set("")
        self.email_var.set("")
        self.phone_var.set("")
        self.dept_var.set(DEPARTMENTS[0])
        self.level_var.set("3")
        self.status_var.set(STUDENT_STATUSES[0])
        self.id_entry.configure(state="normal")
        self.tree.selection_remove(self.tree.selection())

    def _reset_filters(self) -> None:
        self.search_var.set("")
        self.filter_dept_var.set("All")
        self.filter_status_var.set("All")
        self.refresh()

    def _on_row_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        student = self.student_service.get_student(values[0])
        if not student:
            return
        self.id_entry.configure(state="normal")
        self.id_var.set(student.student_id)
        self.id_entry.configure(state="readonly")
        self.first_var.set(student.first_name)
        self.last_var.set(student.last_name)
        self.email_var.set(student.email)
        self.phone_var.set(student.phone)
        self.dept_var.set(student.department)
        self.level_var.set(str(student.level))
        self.status_var.set(student.status)

    def _add_student(self) -> None:
        try:
            student = self.student_service.add_student(
                student_id=self.id_var.get(),
                first_name=self.first_var.get(),
                last_name=self.last_var.get(),
                email=self.email_var.get(),
                phone=self.phone_var.get(),
                department=self.dept_var.get(),
                level=self.level_var.get(),
                status=self.status_var.get(),
            )
        except ValidationError as exc:
            messagebox.showwarning("Invalid Student Data", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        self._clear_form()
        self.refresh()
        self.on_data_change()
        msg = f"Added student {student.student_id} ({student.full_name})."
        self.set_status(msg)
        messagebox.showinfo("Success", msg, parent=self)

    def _update_student(self) -> None:
        sid = self.id_var.get().strip()
        if not sid:
            messagebox.showinfo("Select Student", "Click a student row in the table first.", parent=self)
            return
        try:
            student = self.student_service.update_student(
                student_id=sid,
                first_name=self.first_var.get(),
                last_name=self.last_var.get(),
                email=self.email_var.get(),
                phone=self.phone_var.get(),
                department=self.dept_var.get(),
                level=self.level_var.get(),
                status=self.status_var.get(),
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
        msg = f"Updated student {student.student_id}."
        self.set_status(msg)
        messagebox.showinfo("Updated", msg, parent=self)

    def _delete_student(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Student", "Please select a student to delete.", parent=self)
            return
        sid = self.tree.item(selected[0], "values")[0]
        full_name = self.tree.item(selected[0], "values")[1]
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete student {sid} ({full_name})?\nAll their enrollments and grades will also be removed.",
            parent=self,
        )
        if not confirm:
            return
        try:
            self.student_service.delete_student(sid)
        except (ValidationError, DatabaseError) as exc:
            messagebox.showerror("Delete Failed", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        self._clear_form()
        self.refresh()
        self.on_data_change()
        self.set_status(f"Deleted student {sid}.")

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            students = self.student_service.list_students(
                search_text=self.search_var.get(),
                department=self.filter_dept_var.get(),
                status=self.filter_status_var.get(),
            )
        except DatabaseError as exc:
            self.set_status(str(exc), is_error=True)
            return

        for idx, s in enumerate(students):
            tag = ("alt",) if idx % 2 == 1 else ()
            self.tree.insert("", "end", values=s.to_table_row(), tags=tag)

        self.count_label.configure(text=f"{len(students)} student(s) shown")
