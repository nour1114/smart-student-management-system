"""Entry point for the Smart Student Management System (IT301)."""

import sys
from tkinter import messagebox

from config import DB_PATH
from database import DatabaseManager, logger
from gui.app import StudentManagementApp
from models import DatabaseError


def main() -> None:
    try:
        db = DatabaseManager(DB_PATH)
        db.init_db()
        seeded = db.seed_sample_data()
    except DatabaseError as exc:
        logger.critical("Startup database error: %s", exc)
        messagebox.showerror("Startup Error", str(exc))
        sys.exit(1)

    app = StudentManagementApp(db)
    if seeded:
        app.set_status("Initialized database with sample students, courses, and grades.")
    else:
        app.set_status("Database loaded successfully.")
    app.mainloop()


if __name__ == "__main__":
    main()
