"""Application-wide constants for the Password Generator."""

import string
from typing import Final

# Password constraints
MIN_PASSWORD_LENGTH: Final[int] = 8
MAX_PASSWORD_LENGTH: Final[int] = 128
DEFAULT_PASSWORD_LENGTH: Final[int] = 16
MIN_CHARACTER_TYPES: Final[int] = 2
MAX_HISTORY_SIZE: Final[int] = 5

# Character sets
UPPERCASE: Final[str] = string.ascii_uppercase
LOWERCASE: Final[str] = string.ascii_lowercase
DIGITS: Final[str] = string.digits
SYMBOLS: Final[str] = "!@#$%^&*()-_=+[]{}|;:,.<>?"

# Ambiguous characters to optionally exclude
AMBIGUOUS_CHARACTERS: Final[frozenset[str]] = frozenset({"0", "O", "1", "I", "l"})

# Strength labels
STRENGTH_WEAK: Final[str] = "Weak"
STRENGTH_MEDIUM: Final[str] = "Medium"
STRENGTH_STRONG: Final[str] = "Strong"
STRENGTH_VERY_STRONG: Final[str] = "Very Strong"

# Color palette — modern light theme with accent blue
COLOR_BG: Final[str] = "#F0F2F5"
COLOR_SURFACE: Final[str] = "#FFFFFF"
COLOR_PRIMARY: Final[str] = "#2563EB"
COLOR_PRIMARY_HOVER: Final[str] = "#1D4ED8"
COLOR_SECONDARY: Final[str] = "#64748B"
COLOR_SUCCESS: Final[str] = "#16A34A"
COLOR_WARNING: Final[str] = "#D97706"
COLOR_DANGER: Final[str] = "#DC2626"
COLOR_TEXT: Final[str] = "#1E293B"
COLOR_TEXT_MUTED: Final[str] = "#64748B"
COLOR_BORDER: Final[str] = "#E2E8F0"
COLOR_STRENGTH_WEAK: Final[str] = "#EF4444"
COLOR_STRENGTH_MEDIUM: Final[str] = "#F59E0B"
COLOR_STRENGTH_STRONG: Final[str] = "#22C55E"
COLOR_STRENGTH_VERY_STRONG: Final[str] = "#059669"

# Typography
FONT_FAMILY: Final[str] = "Segoe UI"
FONT_TITLE: Final[tuple[str, int, str]] = (FONT_FAMILY, 22, "bold")
FONT_HEADING: Final[tuple[str, int, str]] = (FONT_FAMILY, 11, "bold")
FONT_BODY: Final[tuple[str, int]] = (FONT_FAMILY, 10)
FONT_MONO: Final[tuple[str, int]] = (FONT_FAMILY, 13)
FONT_SMALL: Final[tuple[str, int]] = (FONT_FAMILY, 9)

# Application metadata
APP_TITLE: Final[str] = "SecurePass — Random Password Generator"
APP_VERSION: Final[str] = "1.0.0"
