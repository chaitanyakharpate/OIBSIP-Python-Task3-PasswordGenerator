"""
SecurePass — Random Password Generator
Entry point for the desktop application.
"""

import tkinter as tk
from tkinter import messagebox

from gui import run_app


def main() -> None:
    """Initialize and run the Password Generator application."""
    try:
        run_app()
    except tk.TclError as exc:
        messagebox.showerror(
            "Startup Error",
            f"Failed to start the application:\n{exc}",
        )
    except Exception as exc:
        messagebox.showerror(
            "Fatal Error",
            f"An unexpected error occurred:\n{exc}",
        )


if __name__ == "__main__":
    main()
