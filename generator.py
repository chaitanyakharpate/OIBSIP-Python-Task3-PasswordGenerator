"""Cryptographically secure password generation using the secrets module."""

import secrets
from typing import NamedTuple

from constants import (
    AMBIGUOUS_CHARACTERS,
    DIGITS,
    LOWERCASE,
    SYMBOLS,
    UPPERCASE,
)
from utils import validate_character_types, validate_password_length


class PasswordOptions(NamedTuple):
    """Configuration for password generation."""

    length: int
    use_upper: bool
    use_lower: bool
    use_digits: bool
    use_symbols: bool
    exclude_ambiguous: bool


class PasswordGenerationError(Exception):
    """Raised when password generation cannot proceed."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def _filter_ambiguous(char_pool: str) -> str:
    """Remove ambiguous characters from a character pool."""
    return "".join(c for c in char_pool if c not in AMBIGUOUS_CHARACTERS)


def _build_pool(base: str, exclude_ambiguous: bool) -> str:
    """Build a character pool, optionally excluding ambiguous characters."""
    if exclude_ambiguous:
        filtered = _filter_ambiguous(base)
        if not filtered:
            raise PasswordGenerationError(
                "No characters remain after excluding ambiguous characters."
            )
        return filtered
    return base


def _get_active_pools(options: PasswordOptions) -> list[tuple[str, str]]:
    """
    Return list of (label, pool) for each selected character type.

    Raises:
        PasswordGenerationError: If any selected pool becomes empty.
    """
    pools: list[tuple[str, str]] = []

    if options.use_upper:
        pool = _build_pool(UPPERCASE, options.exclude_ambiguous)
        pools.append(("upper", pool))
    if options.use_lower:
        pool = _build_pool(LOWERCASE, options.exclude_ambiguous)
        pools.append(("lower", pool))
    if options.use_digits:
        pool = _build_pool(DIGITS, options.exclude_ambiguous)
        pools.append(("digits", pool))
    if options.use_symbols:
        pool = _build_pool(SYMBOLS, options.exclude_ambiguous)
        pools.append(("symbols", pool))

    if not pools:
        raise PasswordGenerationError("No character types selected.")

    return pools


def generate_password(options: PasswordOptions) -> str:
    """
    Generate a cryptographically secure password.

    Guarantees at least one character from every selected category.
    Uses secrets module exclusively — never random.

    Args:
        options: Password generation configuration.

    Returns:
        A secure random password string.

    Raises:
        PasswordGenerationError: On invalid options or empty character pools.
    """
    validate_password_length(options.length)
    validate_character_types(
        options.use_upper,
        options.use_lower,
        options.use_digits,
        options.use_symbols,
    )

    active_pools = _get_active_pools(options)

    if options.length < len(active_pools):
        raise PasswordGenerationError(
            "Password length is too short for the number of selected character types."
        )

    password_chars: list[str] = [secrets.choice(pool) for _, pool in active_pools]

    combined_pool = "".join(pool for _, pool in active_pools)
    remaining = options.length - len(password_chars)
    password_chars.extend(secrets.choice(combined_pool) for _ in range(remaining))

    for i in range(len(password_chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        password_chars[i], password_chars[j] = password_chars[j], password_chars[i]

    return "".join(password_chars)


def get_combined_pool_size(options: PasswordOptions) -> int:
    """Calculate the size of the combined character pool for entropy estimation."""
    active_pools = _get_active_pools(options)
    return len("".join(pool for _, pool in active_pools))
