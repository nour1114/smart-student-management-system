"""Dashboard screen with KPI cards and simple Tkinter Canvas bar charts."""

import tkinter as tk
from tkinter import ttk

from config import COLORS


class DashboardTab(ttk.Frame):
    """Displays high-level statistics and visual charts from SQLite."""

    def __init__(self, parent, dashboard_service, set_status):
        super().__init__(parent, style="Main.TFrame")
        self.dashboard_service = dashboard_service
        self.set_status = set_status
        self._summary = {}

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ttk.Frame(self, style="Main.TFrame")
        header.pack(fill="x", padx=20, pady=(16, 10))

        ttk.Label(header, text="Academic Overview", style="Heading.TLabel").pack(side="left")
        ttk.Button(header, text="Refresh", command=self.refresh).pack(side="right")

        # KPI cards row
        self.cards_frame = ttk.Frame(self, style="Main.TFrame")
        self.cards_frame.pack(fill="x", padx=20, pady=(0, 14))
        for col in range(4):
            self.cards_frame.columnconfigure(col, weight=1, uniform="kpi")

        self.kpi_vars = {
            "students": tk.StringVar(value="0"),
            "students_sub": tk.StringVar(value=""),
            "courses": tk.StringVar(value="0"),
            "courses_sub": tk.StringVar(value=""),
            "enrollments": tk.StringVar(value="0"),
            "enrollments_sub": tk.StringVar(value=""),
            "avg_gpa": tk.StringVar(value="-"),
            "gpa_sub": tk.StringVar(value=""),
        }

        self._make_card(0, "Total Students", self.kpi_vars["students"], self.kpi_vars["students_sub"], COLORS["primary"])
        self._make_card(1, "Courses Offered", self.kpi_vars["courses"], self.kpi_vars["courses_sub"], COLORS["success"])
        self._make_card(2, "Enrollments", self.kpi_vars["enrollments"], self.kpi_vars["enrollments_sub"], COLORS["warning"])
        self._make_card(3, "Average GPA", self.kpi_vars["avg_gpa"], self.kpi_vars["gpa_sub"], "#7C3AED")

        # Charts row
        charts = ttk.Frame(self, style="Main.TFrame")
        charts.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        charts.columnconfigure(0, weight=3, uniform="chart")
        charts.columnconfigure(1, weight=2, uniform="chart")
        charts.rowconfigure(0, weight=1)

        dept_box = ttk.Frame(charts, style="Card.TFrame", padding=14)
        dept_box.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ttk.Label(dept_box, text="Students by Department", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 8))
        self.dept_canvas = tk.Canvas(dept_box, bg=COLORS["card"], highlightthickness=0, height=280)
        self.dept_canvas.pack(fill="both", expand=True)
        self.dept_canvas.bind("<Configure>", lambda _e: self._draw_dept_chart())

        grade_box = ttk.Frame(charts, style="Card.TFrame", padding=14)
        grade_box.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ttk.Label(grade_box, text="Grade Distribution", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 8))
        self.grade_canvas = tk.Canvas(grade_box, bg=COLORS["card"], highlightthickness=0, height=280)
        self.grade_canvas.pack(fill="both", expand=True)
        self.grade_canvas.bind("<Configure>", lambda _e: self._draw_grade_chart())

    def _make_card(self, col: int, title: str, value_var: tk.StringVar, sub_var: tk.StringVar, accent: str) -> None:
        outer = tk.Frame(self.cards_frame, bg=COLORS["card"], highlightbackground=COLORS["border"], highlightthickness=1)
        pad_right = 0 if col == 3 else 10
        outer.grid(row=0, column=col, sticky="ew", padx=(0, pad_right))

        tk.Frame(outer, bg=accent, height=4).pack(fill="x")
        body = tk.Frame(outer, bg=COLORS["card"], padx=14, pady=12)
        body.pack(fill="x")

        tk.Label(body, text=title, bg=COLORS["card"], fg=COLORS["muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(body, textvariable=value_var, bg=COLORS["card"], fg=COLORS["text"], font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(2, 0))
        tk.Label(body, textvariable=sub_var, bg=COLORS["card"], fg=COLORS["muted"], font=("Segoe UI", 9)).pack(anchor="w")

    def refresh(self) -> None:
        try:
            self._summary = self.dashboard_service.get_summary()
        except Exception as exc:
            self.set_status(f"Failed to load dashboard: {exc}", is_error=True)
            return

        s = self._summary
        self.kpi_vars["students"].set(str(s["total_students"]))
        self.kpi_vars["students_sub"].set(f"{s['active_students']} currently active")
        self.kpi_vars["courses"].set(str(s["total_courses"]))
        self.kpi_vars["courses_sub"].set(f"Across {s['departments_count']} departments")
        self.kpi_vars["enrollments"].set(str(s["total_enrollments"]))
        self.kpi_vars["enrollments_sub"].set("Total course registrations")

        avg_gpa = s["avg_gpa"]
        self.kpi_vars["avg_gpa"].set(f"{avg_gpa:.2f}" if avg_gpa is not None else "N/A")
        self.kpi_vars["gpa_sub"].set(s["avg_standing"])

        self._draw_dept_chart()
        self._draw_grade_chart()

    def _draw_dept_chart(self) -> None:
        c = self.dept_canvas
        c.delete("all")
        data = self._summary.get("dept_counts", {})
        width = max(c.winfo_width(), 320)
        height = max(c.winfo_height(), 220)

        if not data:
            c.create_text(width / 2, height / 2, text="No student records yet.", fill=COLORS["muted"], font=("Segoe UI", 10))
            return

        max_val = max(data.values())
        left_pad = 155
        right_pad = 40
        top_pad = 18
        row_h = min(46, max(28, (height - top_pad * 2) / len(data)))
        bar_area_w = max(80, width - left_pad - right_pad)
        palette = ["#2563EB", "#0EA5E9", "#16A34A", "#D97706", "#7C3AED"]

        for idx, (dept, count) in enumerate(data.items()):
            y = top_pad + idx * row_h
            bar_h = row_h * 0.56
            bar_w = (count / max_val) * bar_area_w
            color = palette[idx % len(palette)]

            label = dept if len(dept) <= 22 else dept[:19] + "..."
            c.create_text(left_pad - 10, y + bar_h / 2, text=label, anchor="e", fill=COLORS["text"], font=("Segoe UI", 9))
            c.create_rectangle(left_pad, y, left_pad + bar_w, y + bar_h, fill=color, outline="")
            c.create_text(left_pad + bar_w + 8, y + bar_h / 2, text=str(count), anchor="w", fill=COLORS["text"], font=("Segoe UI", 9, "bold"))

    def _draw_grade_chart(self) -> None:
        c = self.grade_canvas
        c.delete("all")
        counts = self._summary.get("grade_counts", {})
        width = max(c.winfo_width(), 260)
        height = max(c.winfo_height(), 220)

        if not counts:
            c.create_text(width / 2, height / 2, text="No grades recorded yet.", fill=COLORS["muted"], font=("Segoe UI", 10))
            return

        # Group fine-grained grades into clean buckets for readability
        buckets = [
            ("A / A-", counts.get("A", 0) + counts.get("A-", 0), "#16A34A"),
            ("B+ / B / B-", counts.get("B+", 0) + counts.get("B", 0) + counts.get("B-", 0), "#2563EB"),
            ("C+ / C", counts.get("C+", 0) + counts.get("C", 0), "#0EA5E9"),
            ("D+ / D", counts.get("D+", 0) + counts.get("D", 0), "#D97706"),
            ("F", counts.get("F", 0), "#DC2626"),
        ]

        max_val = max((val for _, val, _ in buckets), default=1) or 1
        pad_x = 24
        top_pad = 24
        bottom_pad = 40
        plot_h = max(80, height - top_pad - bottom_pad)
        slot_w = (width - pad_x * 2) / len(buckets)
        bar_w = slot_w * 0.56

        # Baseline
        base_y = top_pad + plot_h
        c.create_line(pad_x, base_y, width - pad_x, base_y, fill=COLORS["border"])

        for idx, (label, val, color) in enumerate(buckets):
            cx = pad_x + idx * slot_w + slot_w / 2
            x1 = cx - bar_w / 2
            x2 = cx + bar_w / 2
            bar_h = (val / max_val) * (plot_h - 16)
            y1 = base_y - bar_h

            if val > 0:
                c.create_rectangle(x1, y1, x2, base_y, fill=color, outline="")
                c.create_text(cx, y1 - 10, text=str(val), fill=COLORS["text"], font=("Segoe UI", 9, "bold"))
            c.create_text(cx, base_y + 16, text=label, fill=COLORS["muted"], font=("Segoe UI", 8))
