"""Utility functions for validation and helper operations."""

from typing import Callable, Optional

from constants import (
    MAX_PASSWORD_LENGTH,
    MIN_CHARACTER_TYPES,
    MIN_PASSWORD_LENGTH,
)


class ValidationError(Exception):
    """Raised when user input fails validation."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def count_selected_types(
    use_upper: bool,
    use_lower: bool,
    use_digits: bool,
    use_symbols: bool,
) -> int:
    """Return the number of selected character type options."""
    return sum((use_upper, use_lower, use_digits, use_symbols))


def validate_password_length(length: int) -> None:
    """
    Validate password length is within acceptable bounds.

    Raises:
        ValidationError: If length is invalid.
    """
    if not isinstance(length, int):
        raise ValidationError("Password length must be a whole number.")
    if length < MIN_PASSWORD_LENGTH:
        raise ValidationError(
            f"Password length must be at least {MIN_PASSWORD_LENGTH} characters."
        )
    if length > MAX_PASSWORD_LENGTH:
        raise ValidationError(
            f"Password length cannot exceed {MAX_PASSWORD_LENGTH} characters."
        )


def validate_character_types(
    use_upper: bool,
    use_lower: bool,
    use_digits: bool,
    use_symbols: bool,
) -> None:
    """
    Ensure at least two character types are selected.

    Raises:
        ValidationError: If fewer than two types are selected.
    """
    selected = count_selected_types(use_upper, use_lower, use_digits, use_symbols)
    if selected < MIN_CHARACTER_TYPES:
        raise ValidationError(
            f"Select at least {MIN_CHARACTER_TYPES} character types."
        )


def parse_length_value(value: str) -> int:
    """
    Parse and validate a length value from string input.

    Raises:
        ValidationError: If the value cannot be parsed or is out of range.
    """
    stripped = value.strip()
    if not stripped:
        raise ValidationError("Password length cannot be empty.")
    try:
        length = int(stripped)
    except ValueError as exc:
        raise ValidationError("Password length must be a valid number.") from exc
    validate_password_length(length)
    return length


def clamp_length(length: int) -> int:
    """Clamp length to valid min/max bounds."""
    return max(MIN_PASSWORD_LENGTH, min(MAX_PASSWORD_LENGTH, length))


def safe_execute(
    func: Callable[[], None],
    error_message: str,
    on_error: Optional[Callable[[str], None]] = None,
) -> bool:
    """
    Execute a callable and suppress unexpected exceptions.

    Returns:
        True if execution succeeded, False otherwise.
    """
    try:
        func()
        return True
    except Exception:
        if on_error:
            on_error(error_message)
        return False
