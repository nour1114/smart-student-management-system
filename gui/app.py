"""Main Tkinter window, sidebar navigation, theme styling, and status bar."""

import tkinter as tk
from tkinter import ttk

from config import APP_SIZE, APP_TITLE, COLORS, MIN_SIZE
from database import DatabaseManager
from gui.courses_tab import CoursesTab
from gui.dashboard_tab import DashboardTab
from gui.enrollments_tab import EnrollmentsTab
from gui.reports_tab import ReportsTab
from gui.students_tab import StudentsTab
from reports import ReportService
from services import CourseService, DashboardService, EnrollmentService, StudentService


class StudentManagementApp(tk.Tk):
    """Top-level desktop window tying together navigation, tabs, and services."""

    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(APP_SIZE)
        self.minsize(*MIN_SIZE)
        self.configure(bg=COLORS["bg"])

        # Shared service objects
        self.db = db
        self.student_service = StudentService(db)
        self.course_service = CourseService(db)
        self.enrollment_service = EnrollmentService(db)
        self.dashboard_service = DashboardService(db)
        self.report_service = ReportService(
            self.student_service, self.course_service, self.enrollment_service
        )

        self.status_var = tk.StringVar(value="Ready.")
        self.nav_buttons: dict[str, tk.Button] = {}
        self.pages: dict[str, ttk.Frame] = {}
        self.active_page = "dashboard"

        self._configure_styles()
        self._build_layout()
        self.show_page("dashboard")

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("Main.TFrame", background=COLORS["bg"])
        style.configure("Card.TFrame", background=COLORS["card"], relief="flat")
        style.configure("Main.TLabel", background=COLORS["bg"], foreground=COLORS["text"], font=("Segoe UI", 10))
        style.configure("Card.TLabel", background=COLORS["card"], foreground=COLORS["text"], font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=COLORS["bg"], foreground=COLORS["muted"], font=("Segoe UI", 9))
        style.configure("Heading.TLabel", background=COLORS["bg"], foreground=COLORS["text"], font=("Segoe UI", 16, "bold"))
        style.configure("CardTitle.TLabel", background=COLORS["card"], foreground=COLORS["text"], font=("Segoe UI", 11, "bold"))

        style.configure("TButton", font=("Segoe UI", 9), padding=(10, 5))
        style.configure(
            "Primary.TButton",
            background=COLORS["primary"],
            foreground="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            padding=(12, 5),
        )
        style.map("Primary.TButton", background=[("active", COLORS["primary_dark"])])

        style.configure(
            "Danger.TButton",
            background=COLORS["danger"],
            foreground="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 5),
        )
        style.map("Danger.TButton", background=[("active", "#B91C1C")])

        style.configure(
            "Treeview",
            font=("Segoe UI", 9),
            rowheight=26,
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground=COLORS["text"],
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            background="#E2E8F0",
            foreground=COLORS["text"],
            padding=(6, 5),
        )
        style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", COLORS["text"])])
        style.configure("TRadiobutton", background=COLORS["card"], foreground=COLORS["text"], font=("Segoe UI", 9))

    def _build_layout(self) -> None:
        # Left sidebar
        sidebar = tk.Frame(self, bg=COLORS["sidebar"], width=215)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=COLORS["sidebar"], padx=16, pady=20)
        brand.pack(fill="x")
        tk.Label(
            brand, text="Smart SMS", bg=COLORS["sidebar"], fg="#FFFFFF", font=("Segoe UI", 15, "bold")
        ).pack(anchor="w")
        tk.Label(
            brand,
            text="IT301 Student System",
            bg=COLORS["sidebar"],
            fg="#94A3B8",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        tk.Frame(sidebar, bg="#334155", height=1).pack(fill="x", padx=14, pady=(0, 10))

        nav_items = [
            ("dashboard", "Dashboard"),
            ("students", "Students"),
            ("courses", "Courses"),
            ("enrollments", "Enrollments & Grades"),
            ("reports", "Reports & Export"),
        ]
        for key, label in nav_items:
            btn = tk.Button(
                sidebar,
                text=f"   {label}",
                anchor="w",
                bd=0,
                padx=14,
                pady=11,
                font=("Segoe UI", 10),
                bg=COLORS["sidebar"],
                fg="#E2E8F0",
                activebackground=COLORS["sidebar_hover"],
                activeforeground="#FFFFFF",
                cursor="hand2",
                command=lambda k=key: self.show_page(k),
            )
            btn.pack(fill="x", padx=8, pady=2)
            self.nav_buttons[key] = btn

        tk.Label(
            sidebar,
            text="SQLite • Local Storage\nDr. Ahmed Warad — IT301",
            bg=COLORS["sidebar"],
            fg="#64748B",
            font=("Segoe UI", 8),
            justify="left",
        ).pack(side="bottom", anchor="w", padx=16, pady=16)

        # Right area: stacked pages + bottom status bar
        right_area = tk.Frame(self, bg=COLORS["bg"])
        right_area.pack(side="right", fill="both", expand=True)

        self.content_area = tk.Frame(right_area, bg=COLORS["bg"])
        self.content_area.pack(fill="both", expand=True)

        status_bar = tk.Frame(right_area, bg="#E2E8F0", height=26)
        status_bar.pack(side="bottom", fill="x")
        self.status_label = tk.Label(
            status_bar,
            textvariable=self.status_var,
            bg="#E2E8F0",
            fg=COLORS["text"],
            font=("Segoe UI", 9),
            anchor="w",
            padx=12,
        )
        self.status_label.pack(fill="x", pady=3)

        # Build pages
        self.pages["dashboard"] = DashboardTab(self.content_area, self.dashboard_service, self.set_status)
        self.pages["students"] = StudentsTab(
            self.content_area, self.student_service, self.set_status, self.refresh_dependents
        )
        self.pages["courses"] = CoursesTab(
            self.content_area, self.course_service, self.set_status, self.refresh_dependents
        )
        self.pages["enrollments"] = EnrollmentsTab(
            self.content_area,
            self.student_service,
            self.course_service,
            self.enrollment_service,
            self.set_status,
            self.refresh_dependents,
        )
        self.pages["reports"] = ReportsTab(
            self.content_area,
            self.student_service,
            self.report_service,
            self.set_status,
            self.refresh_dependents,
        )

    def show_page(self, page_key: str) -> None:
        for key, frame in self.pages.items():
            frame.pack_forget()
            btn = self.nav_buttons[key]
            if key == page_key:
                btn.configure(bg=COLORS["sidebar_active"], fg="#FFFFFF", font=("Segoe UI", 10, "bold"))
            else:
                btn.configure(bg=COLORS["sidebar"], fg="#E2E8F0", font=("Segoe UI", 10))

        self.active_page = page_key
        target = self.pages[page_key]
        target.refresh()
        target.pack(fill="both", expand=True)

    def refresh_dependents(self) -> None:
        """Keep dashboard, dropdowns, and reports synced after any data edit."""
        for key, page in self.pages.items():
            if key != self.active_page:
                page.refresh()

    def set_status(self, message: str, is_error: bool = False) -> None:
        self.status_var.set(message)
        self.status_label.configure(fg=COLORS["danger"] if is_error else COLORS["text"])
