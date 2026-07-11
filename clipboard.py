"""Clipboard operations with error handling."""

from typing import Optional

import pyperclip


class ClipboardError(Exception):
    """Raised when clipboard operations fail."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def copy_to_clipboard(text: str) -> None:
    """
    Copy text to the system clipboard.

    Args:
        text: The string to copy.

    Raises:
        ClipboardError: If the clipboard operation fails or text is empty.
    """
    if not text:
        raise ClipboardError("Nothing to copy — generate a password first.")

    try:
        pyperclip.copy(text)
    except pyperclip.PyperclipException as exc:
        raise ClipboardError(
            "Failed to copy to clipboard. Clipboard may be unavailable."
        ) from exc
    except Exception as exc:
        raise ClipboardError(
            f"Unexpected clipboard error: {exc}"
        ) from exc


def read_clipboard() -> Optional[str]:
    """Read text from the clipboard, returning None on failure."""
    try:
        return pyperclip.paste()
    except Exception:
        return None
