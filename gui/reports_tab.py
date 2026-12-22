"""Reports, transcripts, GPA rankings, and CSV/TXT import/export screen."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from config import COLORS, EXPORT_DIR
from models import DatabaseError, ValidationError


class ReportsTab(ttk.Frame):
    """Displays student transcripts, rankings, at-risk alerts, and file import/export."""

    def __init__(self, parent, student_service, report_service, set_status, on_data_change):
        super().__init__(parent, style="Main.TFrame")
        self.student_service = student_service
        self.report_service = report_service
        self.set_status = set_status
        self.on_data_change = on_data_change

        self.student_var = tk.StringVar()
        self.view_mode_var = tk.StringVar(value="all")

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ttk.Frame(self, style="Main.TFrame")
        header.pack(fill="x", padx=20, pady=(16, 10))
        ttk.Label(header, text="Reports & Data Exchange", style="Heading.TLabel").pack(side="left")

        export_bar = ttk.Frame(header, style="Main.TFrame")
        export_bar.pack(side="right")
        ttk.Button(export_bar, text="Import Students CSV", command=self._import_csv).pack(side="left", padx=(0, 6))
        ttk.Button(export_bar, text="Export Students CSV", command=self._export_students_csv).pack(side="left", padx=(0, 6))
        ttk.Button(export_bar, text="Export Grades CSV", command=self._export_grades_csv).pack(side="left")

        body = ttk.Frame(self, style="Main.TFrame")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        body.columnconfigure(0, weight=1, uniform="rep")
        body.columnconfigure(1, weight=1, uniform="rep")
        body.rowconfigure(0, weight=1)

        # Left card: Transcript viewer
        left = ttk.Frame(body, style="Card.TFrame", padding=14)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ttk.Label(left, text="Student Transcript Preview", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 8))

        picker = ttk.Frame(left, style="Card.TFrame")
        picker.pack(fill="x", pady=(0, 8))
        self.student_combo = ttk.Combobox(picker, textvariable=self.student_var, state="readonly")
        self.student_combo.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.student_combo.bind("<<ComboboxSelected>>", lambda _e: self._show_transcript())
        ttk.Button(picker, text="Generate", style="Primary.TButton", command=self._show_transcript).pack(side="left", padx=(0, 6))
        ttk.Button(picker, text="Save .TXT", command=self._export_transcript).pack(side="left")

        text_frame = ttk.Frame(left, style="Card.TFrame")
        text_frame.pack(fill="both", expand=True)
        self.transcript_box = tk.Text(
            text_frame,
            wrap="none",
            font=("Consolas", 9) if self._has_font("Consolas") else ("Courier", 9),
            bg="#F8FAFC",
            fg=COLORS["text"],
            relief="solid",
            borderwidth=1,
            padx=8,
            pady=8,
            state="disabled",
        )
        y_scroll = ttk.Scrollbar(text_frame, orient="vertical", command=self.transcript_box.yview)
        x_scroll = ttk.Scrollbar(left, orient="horizontal", command=self.transcript_box.xview)
        self.transcript_box.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        self.transcript_box.pack(side="left", fill="both", expand=True)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(fill="x")

        # Right card: GPA rankings & At-risk filter
        right = ttk.Frame(body, style="Card.TFrame", padding=14)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ttk.Label(right, text="Academic Performance Summary", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 8))

        toggle_row = ttk.Frame(right, style="Card.TFrame")
        toggle_row.pack(fill="x", pady=(0, 8))
        ttk.Radiobutton(
            toggle_row, text="All Ranked", value="all", variable=self.view_mode_var, command=self._load_rankings
        ).pack(side="left", padx=(0, 10))
        ttk.Radiobutton(
            toggle_row, text="Dean's List (≥ 3.5)", value="dean", variable=self.view_mode_var, command=self._load_rankings
        ).pack(side="left", padx=(0, 10))
        ttk.Radiobutton(
            toggle_row, text="At-Risk (< 2.0)", value="risk", variable=self.view_mode_var, command=self._load_rankings
        ).pack(side="left")

        table_frame = ttk.Frame(right, style="Card.TFrame")
        table_frame.pack(fill="both", expand=True)
        cols = ("rank", "sid", "name", "credits", "gpa", "standing")
        heads = ("#", "Student ID", "Full Name", "Credits", "GPA", "Standing")
        widths = (36, 90, 155, 58, 56, 105)
        self.rank_tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")
        for col, head, width in zip(cols, heads, widths):
            self.rank_tree.heading(col, text=head)
            self.rank_tree.column(col, width=width, anchor="w" if col == "name" else "center")

        self.rank_tree.tag_configure("risk", foreground=COLORS["danger"])
        self.rank_tree.tag_configure("dean", foreground=COLORS["success"])
        r_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.rank_tree.yview)
        self.rank_tree.configure(yscrollcommand=r_scroll.set)
        self.rank_tree.pack(side="left", fill="both", expand=True)
        r_scroll.pack(side="right", fill="y")

        self.rank_note = ttk.Label(right, text="", style="Muted.TLabel")
        self.rank_note.pack(anchor="w", pady=(8, 0))

    @staticmethod
    def _has_font(name: str) -> bool:
        try:
            import tkinter.font as tkfont
            return name in tkfont.families()
        except Exception:
            return False

    def _selected_student_id(self) -> str:
        val = self.student_var.get().strip()
        return val.split(" - ")[0].strip() if val else ""

    def _show_transcript(self) -> None:
        sid = self._selected_student_id()
        if not sid:
            return
        try:
            text = self.report_service.format_transcript_text(sid)
        except (ValidationError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            return

        self.transcript_box.configure(state="normal")
        self.transcript_box.delete("1.0", "end")
        self.transcript_box.insert("1.0", text)
        self.transcript_box.configure(state="disabled")

    def _export_transcript(self) -> None:
        sid = self._selected_student_id()
        if not sid:
            messagebox.showinfo("Select Student", "Choose a student first.", parent=self)
            return
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        target = filedialog.asksaveasfilename(
            parent=self,
            title="Save Student Transcript",
            initialdir=str(EXPORT_DIR),
            initialfile=f"transcript_{sid}.txt",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")],
        )
        if not target:
            return
        try:
            saved = self.report_service.export_transcript_txt(sid, target)
        except (OSError, ValidationError) as exc:
            messagebox.showerror("Export Failed", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return
        msg = f"Saved transcript to {saved.name}."
        self.set_status(msg)
        messagebox.showinfo("Transcript Saved", f"Transcript saved to:\n{saved}", parent=self)

    def _export_students_csv(self) -> None:
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        target = filedialog.asksaveasfilename(
            parent=self,
            title="Export Students to CSV",
            initialdir=str(EXPORT_DIR),
            initialfile="students_export.csv",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
        )
        if not target:
            return
        try:
            saved = self.report_service.export_students_csv(target)
        except (OSError, DatabaseError) as exc:
            messagebox.showerror("Export Failed", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return
        self.set_status(f"Exported students to {saved.name}.")
        messagebox.showinfo("Export Complete", f"Students CSV saved to:\n{saved}", parent=self)

    def _export_grades_csv(self) -> None:
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        target = filedialog.asksaveasfilename(
            parent=self,
            title="Export Grades to CSV",
            initialdir=str(EXPORT_DIR),
            initialfile="grades_export.csv",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
        )
        if not target:
            return
        try:
            saved = self.report_service.export_grades_csv(target)
        except (OSError, DatabaseError) as exc:
            messagebox.showerror("Export Failed", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return
        self.set_status(f"Exported grades to {saved.name}.")
        messagebox.showinfo("Export Complete", f"Grades CSV saved to:\n{saved}", parent=self)

    def _import_csv(self) -> None:
        chosen = filedialog.askopenfilename(
            parent=self,
            title="Select Students CSV to Import",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if not chosen:
            return
        try:
            result = self.report_service.import_students_csv(chosen)
        except (ValidationError, DatabaseError) as exc:
            messagebox.showerror("Import Failed", str(exc), parent=self)
            self.set_status(str(exc), is_error=True)
            return

        summary = f"Imported: {result['added']} student(s)\nSkipped: {result['skipped']} row(s)"
        if result["errors"]:
            preview = "\n".join(result["errors"][:6])
            if len(result["errors"]) > 6:
                preview += f"\n...and {len(result['errors']) - 6} more."
            summary += f"\n\nDetails:\n{preview}"

        self.refresh()
        self.on_data_change()
        self.set_status(f"CSV import done: {result['added']} added, {result['skipped']} skipped.")
        messagebox.showinfo("Import Summary", summary, parent=self)

    def _load_rankings(self) -> None:
        for item in self.rank_tree.get_children():
            self.rank_tree.delete(item)
        try:
            rankings = self.report_service.get_gpa_rankings()
        except DatabaseError as exc:
            self.set_status(str(exc), is_error=True)
            return

        mode = self.view_mode_var.get()
        if mode == "dean":
            rows = [r for r in rankings if r["gpa"] >= 3.5]
        elif mode == "risk":
            rows = [r for r in rankings if r["gpa"] < 2.0]
        else:
            rows = rankings

        for idx, r in enumerate(rows, start=1):
            tag = ()
            if r["gpa"] < 2.0:
                tag = ("risk",)
            elif r["gpa"] >= 3.5:
                tag = ("dean",)
            self.rank_tree.insert(
                "",
                "end",
                values=(idx, r["student_id"], r["full_name"], r["credits"], f"{r['gpa']:.2f}", r["standing"]),
                tags=tag,
            )

        self.rank_note.configure(text=f"Showing {len(rows)} student(s) with recorded grades.")

    def refresh(self) -> None:
        students = self.student_service.list_students()
        items = [f"{s.student_id} - {s.full_name}" for s in students]
        self.student_combo.configure(values=items)
        if items and self.student_var.get() not in items:
            self.student_var.set(items[0])
        elif not items:
            self.student_var.set("")
            self.transcript_box.configure(state="normal")
            self.transcript_box.delete("1.0", "end")
            self.transcript_box.configure(state="disabled")

        if self.student_var.get():
            self._show_transcript()
        self._load_rankings()
