"""Modern Tkinter GUI for the SecurePass Password Generator."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional

from clipboard import ClipboardError, copy_to_clipboard
from constants import (
    APP_TITLE,
    COLOR_BG,
    COLOR_BORDER,
    COLOR_DANGER,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SECONDARY,
    COLOR_SUCCESS,
    COLOR_SURFACE,
    COLOR_TEXT,
    COLOR_TEXT_MUTED,
    DEFAULT_PASSWORD_LENGTH,
    FONT_BODY,
    FONT_HEADING,
    FONT_MONO,
    FONT_SMALL,
    FONT_TITLE,
    MAX_HISTORY_SIZE,
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
)
from generator import PasswordGenerationError, PasswordOptions, generate_password
from strength import StrengthResult, evaluate_strength
from utils import ValidationError, clamp_length, validate_character_types


class RoundedButton(tk.Canvas):
    """Canvas-based button with rounded corners and hover effects."""

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        command: Callable[[], None],
        bg_color: str = COLOR_PRIMARY,
        hover_color: str = COLOR_PRIMARY_HOVER,
        fg_color: str = "#FFFFFF",
        width: int = 140,
        height: int = 38,
        **kwargs,
    ) -> None:
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bg=COLOR_BG,
            **kwargs,
        )
        self._text = text
        self._command = command
        self._bg_color = bg_color
        self._hover_color = hover_color
        self._fg_color = fg_color
        self._width = width
        self._height = height
        self._enabled = True
        self._current_bg = bg_color

        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self) -> None:
        self.delete("all")
        radius = 8
        w, h = self._width, self._height
        self._create_rounded_rect(2, 2, w - 2, h - 2, radius, fill=self._current_bg)
        self.create_text(
            w // 2,
            h // 2,
            text=self._text,
            fill=self._fg_color,
            font=FONT_BODY,
        )

    def _create_rounded_rect(
        self, x1: int, y1: int, x2: int, y2: int, radius: int, **kwargs
    ) -> None:
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1,
        ]
        self.create_polygon(points, smooth=True, **kwargs)

    def _on_enter(self, _event: tk.Event) -> None:
        if self._enabled:
            self._current_bg = self._hover_color
            self._draw()

    def _on_leave(self, _event: tk.Event) -> None:
        if self._enabled:
            self._current_bg = self._bg_color
            self._draw()

    def _on_click(self, _event: tk.Event) -> None:
        if self._enabled and self._command:
            self._command()


class StrengthBar(tk.Frame):
    """Colored progress bar showing password strength."""

    def __init__(self, parent: tk.Misc, **kwargs) -> None:
        super().__init__(parent, bg=COLOR_BG, **kwargs)
        self._label = tk.Label(
            self,
            text="Strength: —",
            font=FONT_BODY,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_BG,
            anchor="w",
        )
        self._label.pack(fill=tk.X, pady=(0, 4))

        bar_frame = tk.Frame(self, bg=COLOR_BG)
        bar_frame.pack(fill=tk.X)

        self._canvas = tk.Canvas(
            bar_frame,
            height=10,
            bg=COLOR_BORDER,
            highlightthickness=0,
        )
        self._canvas.pack(fill=tk.X, expand=True)
        self._bar_id: Optional[int] = None

        self._detail = tk.Label(
            self,
            text="Generate a password to see strength analysis",
            font=FONT_SMALL,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_BG,
            anchor="w",
        )
        self._detail.pack(fill=tk.X, pady=(4, 0))

    def update_strength(self, result: StrengthResult) -> None:
        """Refresh the strength bar and labels."""
        self._label.config(
            text=f"Strength: {result.label}",
            fg=result.color,
        )
        self._canvas.delete("all")
        width = self._canvas.winfo_width() or 400
        fill_width = max(int(width * result.score / 100), 0)
        self._canvas.create_rectangle(
            0, 0, width, 10, fill=COLOR_BORDER, outline=""
        )
        if fill_width > 0:
            self._canvas.create_rectangle(
                0, 0, fill_width, 10, fill=result.color, outline=""
            )
        self._detail.config(
            text=(
                f"Score: {result.score:.0f}/100  ·  "
                f"Entropy: {result.entropy:.1f} bits  ·  "
                f"Diversity: {result.diversity}/4 categories"
            )
        )

    def reset(self) -> None:
        """Reset to default empty state."""
        self._label.config(text="Strength: —", fg=COLOR_TEXT_MUTED)
        self._canvas.delete("all")
        width = self._canvas.winfo_width() or 400
        self._canvas.create_rectangle(
            0, 0, width, 10, fill=COLOR_BORDER, outline=""
        )
        self._detail.config(text="Generate a password to see strength analysis")


class PasswordGeneratorApp:
    """Main application window and controller."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.minsize(620, 720)
        self.root.configure(bg=COLOR_BG)
        self.root.protocol("WM_DELETE_WINDOW", self._on_exit)

        self._current_password = ""
        self._history: list[str] = []
        self._syncing_length = False

        self._setup_styles()
        self._build_ui()
        self._center_window()

    def _setup_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Card.TFrame",
            background=COLOR_SURFACE,
            relief="flat",
        )
        style.configure(
            "TCheckbutton",
            background=COLOR_SURFACE,
            foreground=COLOR_TEXT,
            font=FONT_BODY,
        )
        style.map(
            "TCheckbutton",
            background=[("active", COLOR_SURFACE)],
        )
        style.configure(
            "TScale",
            background=COLOR_SURFACE,
            troughcolor=COLOR_BORDER,
        )
        style.configure(
            "TSpinbox",
            arrowsize=12,
            font=FONT_BODY,
        )

    def _center_window(self) -> None:
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _build_ui(self) -> None:
        main = tk.Frame(self.root, bg=COLOR_BG, padx=24, pady=20)
        main.pack(fill=tk.BOTH, expand=True)

        self._build_header(main)
        self._build_password_card(main)
        self._build_options_card(main)
        self._build_strength_section(main)
        self._build_history_section(main)
        self._build_buttons(main)
        self._build_status_bar(main)

    def _build_header(self, parent: tk.Frame) -> None:
        header = tk.Frame(parent, bg=COLOR_BG)
        header.pack(fill=tk.X, pady=(0, 16))

        tk.Label(
            header,
            text="SecurePass",
            font=FONT_TITLE,
            fg=COLOR_PRIMARY,
            bg=COLOR_BG,
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Cryptographically secure random password generator",
            font=FONT_BODY,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_BG,
        ).pack(anchor="w", pady=(2, 0))

    def _build_password_card(self, parent: tk.Frame) -> None:
        card = tk.Frame(
            parent,
            bg=COLOR_SURFACE,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            card,
            text="Generated Password",
            font=FONT_HEADING,
            fg=COLOR_TEXT,
            bg=COLOR_SURFACE,
        ).pack(anchor="w", pady=(0, 8))

        entry_frame = tk.Frame(card, bg=COLOR_SURFACE)
        entry_frame.pack(fill=tk.X)

        self.password_var = tk.StringVar(value="")
        self.password_entry = tk.Entry(
            entry_frame,
            textvariable=self.password_var,
            font=FONT_MONO,
            fg=COLOR_TEXT,
            bg="#F8FAFC",
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_PRIMARY,
            state="readonly",
            readonlybackground="#F8FAFC",
        )
        self.password_entry.pack(fill=tk.X, ipady=10, padx=(0, 0))

    def _build_options_card(self, parent: tk.Frame) -> None:
        card = tk.Frame(
            parent,
            bg=COLOR_SURFACE,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            card,
            text="Password Options",
            font=FONT_HEADING,
            fg=COLOR_TEXT,
            bg=COLOR_SURFACE,
        ).pack(anchor="w", pady=(0, 12))

        length_frame = tk.Frame(card, bg=COLOR_SURFACE)
        length_frame.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            length_frame,
            text=f"Length ({MIN_PASSWORD_LENGTH}–{MAX_PASSWORD_LENGTH})",
            font=FONT_BODY,
            fg=COLOR_TEXT,
            bg=COLOR_SURFACE,
        ).pack(side=tk.LEFT)

        self.length_var = tk.IntVar(value=DEFAULT_PASSWORD_LENGTH)

        spin_frame = tk.Frame(length_frame, bg=COLOR_SURFACE)
        spin_frame.pack(side=tk.RIGHT)

        self.length_spinbox = ttk.Spinbox(
            spin_frame,
            from_=MIN_PASSWORD_LENGTH,
            to=MAX_PASSWORD_LENGTH,
            textvariable=self.length_var,
            width=5,
            command=self._on_spinbox_change,
        )
        self.length_spinbox.pack(side=tk.RIGHT)
        self.length_spinbox.bind("<Return>", self._on_spinbox_change)
        self.length_spinbox.bind("<FocusOut>", self._on_spinbox_change)

        slider_frame = tk.Frame(card, bg=COLOR_SURFACE)
        slider_frame.pack(fill=tk.X, pady=(0, 14))

        self.length_slider = ttk.Scale(
            slider_frame,
            from_=MIN_PASSWORD_LENGTH,
            to=MAX_PASSWORD_LENGTH,
            orient=tk.HORIZONTAL,
            variable=self.length_var,
            command=self._on_slider_change,
        )
        self.length_slider.pack(fill=tk.X)

        checks_frame = tk.Frame(card, bg=COLOR_SURFACE)
        checks_frame.pack(fill=tk.X)

        left_checks = tk.Frame(checks_frame, bg=COLOR_SURFACE)
        left_checks.pack(side=tk.LEFT, fill=tk.X, expand=True)

        right_checks = tk.Frame(checks_frame, bg=COLOR_SURFACE)
        right_checks.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.upper_var = tk.BooleanVar(value=True)
        self.lower_var = tk.BooleanVar(value=True)
        self.digits_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=True)
        self.ambiguous_var = tk.BooleanVar(value=False)

        ttk.Checkbutton(
            left_checks, text="Uppercase Letters (A–Z)", variable=self.upper_var
        ).pack(anchor="w", pady=3)
        ttk.Checkbutton(
            left_checks, text="Lowercase Letters (a–z)", variable=self.lower_var
        ).pack(anchor="w", pady=3)
        ttk.Checkbutton(
            right_checks, text="Numbers (0–9)", variable=self.digits_var
        ).pack(anchor="w", pady=3)
        ttk.Checkbutton(
            right_checks, text="Symbols (!@#$…)", variable=self.symbols_var
        ).pack(anchor="w", pady=3)

        ttk.Checkbutton(
            card,
            text="Exclude Ambiguous Characters (0, O, 1, I, l)",
            variable=self.ambiguous_var,
        ).pack(anchor="w", pady=(10, 0))

    def _build_strength_section(self, parent: tk.Frame) -> None:
        card = tk.Frame(
            parent,
            bg=COLOR_SURFACE,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            card,
            text="Password Strength",
            font=FONT_HEADING,
            fg=COLOR_TEXT,
            bg=COLOR_SURFACE,
        ).pack(anchor="w", pady=(0, 8))

        self.strength_bar = StrengthBar(card)
        self.strength_bar.pack(fill=tk.X)

    def _build_history_section(self, parent: tk.Frame) -> None:
        card = tk.Frame(
            parent,
            bg=COLOR_SURFACE,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        tk.Label(
            card,
            text=f"Password History (last {MAX_HISTORY_SIZE})",
            font=FONT_HEADING,
            fg=COLOR_TEXT,
            bg=COLOR_SURFACE,
        ).pack(anchor="w", pady=(0, 8))

        list_frame = tk.Frame(card, bg=COLOR_SURFACE)
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.history_listbox = tk.Listbox(
            list_frame,
            font=FONT_MONO,
            fg=COLOR_TEXT,
            bg="#F8FAFC",
            selectbackground=COLOR_PRIMARY,
            selectforeground="#FFFFFF",
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            height=5,
            yscrollcommand=scrollbar.set,
        )
        self.history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_listbox.yview)

        self.history_listbox.bind("<Double-Button-1>", self._on_history_select)

        tk.Label(
            card,
            text="Double-click a history entry to copy it",
            font=FONT_SMALL,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_SURFACE,
        ).pack(anchor="w", pady=(6, 0))

    def _build_buttons(self, parent: tk.Frame) -> None:
        btn_frame = tk.Frame(parent, bg=COLOR_BG)
        btn_frame.pack(fill=tk.X, pady=(0, 8))

        RoundedButton(
            btn_frame,
            text="Generate Password",
            command=self._on_generate,
            bg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=150,
        ).pack(side=tk.LEFT, padx=(0, 8))

        RoundedButton(
            btn_frame,
            text="Copy Password",
            command=self._on_copy,
            bg_color=COLOR_SUCCESS,
            hover_color="#15803D",
            width=130,
        ).pack(side=tk.LEFT, padx=(0, 8))

        RoundedButton(
            btn_frame,
            text="Clear",
            command=self._on_clear,
            bg_color=COLOR_SECONDARY,
            hover_color="#475569",
            width=90,
        ).pack(side=tk.LEFT, padx=(0, 8))

        RoundedButton(
            btn_frame,
            text="Exit",
            command=self._on_exit,
            bg_color=COLOR_DANGER,
            hover_color="#B91C1C",
            width=80,
        ).pack(side=tk.RIGHT)

    def _build_status_bar(self, parent: tk.Frame) -> None:
        self.status_var = tk.StringVar(value="Ready — configure options and generate a password")
        status = tk.Label(
            parent,
            textvariable=self.status_var,
            font=FONT_SMALL,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_BORDER,
            anchor="w",
            padx=10,
            pady=6,
        )
        status.pack(fill=tk.X, side=tk.BOTTOM)

    def _set_status(self, message: str) -> None:
        self.status_var.set(message)

    def _on_slider_change(self, _value: str) -> None:
        if self._syncing_length:
            return
        self._syncing_length = True
        try:
            length = clamp_length(int(float(self.length_var.get())))
            self.length_var.set(length)
        finally:
            self._syncing_length = False

    def _on_spinbox_change(self, *_args) -> None:
        if self._syncing_length:
            return
        self._syncing_length = True
        try:
            length = clamp_length(int(self.length_var.get()))
            self.length_var.set(length)
        except (tk.TclError, ValueError):
            self.length_var.set(DEFAULT_PASSWORD_LENGTH)
        finally:
            self._syncing_length = False

    def _get_options(self) -> PasswordOptions:
        return PasswordOptions(
            length=int(self.length_var.get()),
            use_upper=self.upper_var.get(),
            use_lower=self.lower_var.get(),
            use_digits=self.digits_var.get(),
            use_symbols=self.symbols_var.get(),
            exclude_ambiguous=self.ambiguous_var.get(),
        )

    def _on_generate(self) -> None:
        try:
            options = self._get_options()
            validate_character_types(
                options.use_upper,
                options.use_lower,
                options.use_digits,
                options.use_symbols,
            )
            password = generate_password(options)
            self._set_password(password)
            self._add_to_history(password)
            self._auto_copy(password)
            self._set_status(
                f"Password generated ({len(password)} chars) and copied to clipboard."
            )
        except ValidationError as exc:
            self._show_warning("Validation Error", exc.message)
            self._set_status(exc.message)
        except PasswordGenerationError as exc:
            self._show_warning("Generation Error", exc.message)
            self._set_status(exc.message)
        except Exception as exc:
            self._show_error("Unexpected Error", str(exc))
            self._set_status("An unexpected error occurred.")

    def _set_password(self, password: str) -> None:
        self._current_password = password
        self.password_var.set(password)
        result = evaluate_strength(password)
        self.strength_bar.update_strength(result)

    def _add_to_history(self, password: str) -> None:
        if password in self._history:
            self._history.remove(password)
        self._history.insert(0, password)
        if len(self._history) > MAX_HISTORY_SIZE:
            self._history = self._history[:MAX_HISTORY_SIZE]
        self._refresh_history_list()

    def _refresh_history_list(self) -> None:
        self.history_listbox.delete(0, tk.END)
        for idx, pwd in enumerate(self._history, start=1):
            masked = pwd if len(pwd) <= 40 else f"{pwd[:20]}…{pwd[-10:]}"
            self.history_listbox.insert(tk.END, f"{idx}. {masked}")

    def _auto_copy(self, password: str) -> None:
        try:
            copy_to_clipboard(password)
            messagebox.showinfo(
                "Password Copied",
                "Your password has been generated and copied to the clipboard.",
            )
        except ClipboardError as exc:
            messagebox.showwarning(
                "Clipboard Warning",
                f"{exc.message}\n\nPassword was generated but not copied.",
            )

    def _on_copy(self) -> None:
        if not self._current_password:
            self._show_warning(
                "Nothing to Copy",
                "Generate a password first before copying.",
            )
            self._set_status("Nothing to copy.")
            return
        try:
            copy_to_clipboard(self._current_password)
            messagebox.showinfo(
                "Copied",
                "Password copied to clipboard successfully.",
            )
            self._set_status("Password copied to clipboard.")
        except ClipboardError as exc:
            self._show_warning("Clipboard Error", exc.message)
            self._set_status(exc.message)

    def _on_history_select(self, _event: tk.Event) -> None:
        selection = self.history_listbox.curselection()
        if not selection:
            return
        index = selection[0]
        if 0 <= index < len(self._history):
            password = self._history[index]
            self._set_password(password)
            try:
                copy_to_clipboard(password)
                self._set_status("History password loaded and copied to clipboard.")
                messagebox.showinfo("Copied", "History password copied to clipboard.")
            except ClipboardError as exc:
                self._set_status("History password loaded.")
                self._show_warning("Clipboard Error", exc.message)

    def _on_clear(self) -> None:
        self._current_password = ""
        self.password_var.set("")
        self.strength_bar.reset()
        self._set_status("Cleared — ready to generate a new password.")

    def _on_exit(self) -> None:
        self.root.quit()
        self.root.destroy()

    def _show_warning(self, title: str, message: str) -> None:
        messagebox.showwarning(title, message)

    def _show_error(self, title: str, message: str) -> None:
        messagebox.showerror(title, message)


def run_app() -> None:
    """Launch the Password Generator application."""
    root = tk.Tk()
    PasswordGeneratorApp(root)
    root.mainloop()
