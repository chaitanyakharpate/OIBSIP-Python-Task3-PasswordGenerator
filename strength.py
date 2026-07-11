"""Password strength analysis based on length, diversity, and entropy."""

import math
from dataclasses import dataclass
from typing import Final

from constants import (
    COLOR_STRENGTH_MEDIUM,
    COLOR_STRENGTH_STRONG,
    COLOR_STRENGTH_VERY_STRONG,
    COLOR_STRENGTH_WEAK,
    DIGITS,
    LOWERCASE,
    STRENGTH_MEDIUM,
    STRENGTH_STRONG,
    STRENGTH_VERY_STRONG,
    STRENGTH_WEAK,
    SYMBOLS,
    UPPERCASE,
)


@dataclass(frozen=True)
class StrengthResult:
    """Result of a password strength evaluation."""

    label: str
    score: float
    color: str
    entropy: float
    diversity: int


def _count_character_diversity(password: str) -> int:
    """Count how many character categories appear in the password."""
    categories = 0
    if any(c in UPPERCASE for c in password):
        categories += 1
    if any(c in LOWERCASE for c in password):
        categories += 1
    if any(c in DIGITS for c in password):
        categories += 1
    if any(c in SYMBOLS for c in password):
        categories += 1
    return categories


def _estimate_pool_size(password: str) -> int:
    """Estimate character pool size based on characters present."""
    pool = 0
    if any(c in UPPERCASE for c in password):
        pool += len(UPPERCASE)
    if any(c in LOWERCASE for c in password):
        pool += len(LOWERCASE)
    if any(c in DIGITS for c in password):
        pool += len(DIGITS)
    if any(c in SYMBOLS for c in password):
        pool += len(SYMBOLS)
    return max(pool, 1)


def calculate_entropy(password: str) -> float:
    """
    Estimate password entropy in bits.

    Uses: entropy ≈ length × log₂(pool_size)
    """
    if not password:
        return 0.0
    pool_size = _estimate_pool_size(password)
    return len(password) * math.log2(pool_size)


def _score_from_metrics(length: int, diversity: int, entropy: float) -> float:
    """
    Compute a normalized strength score from 0 to 100.

    Weights length, diversity, and entropy for a balanced assessment.
    """
    length_score: Final[float] = min(length / 32.0, 1.0) * 35.0
    diversity_score: Final[float] = (diversity / 4.0) * 25.0
    entropy_score: Final[float] = min(entropy / 128.0, 1.0) * 40.0
    return min(length_score + diversity_score + entropy_score, 100.0)


def _label_and_color(score: float) -> tuple[str, str]:
    """Map a numeric score to a strength label and display color."""
    if score < 25:
        return STRENGTH_WEAK, COLOR_STRENGTH_WEAK
    if score < 50:
        return STRENGTH_MEDIUM, COLOR_STRENGTH_MEDIUM
    if score < 75:
        return STRENGTH_STRONG, COLOR_STRENGTH_STRONG
    return STRENGTH_VERY_STRONG, COLOR_STRENGTH_VERY_STRONG


def evaluate_strength(password: str) -> StrengthResult:
    """
    Evaluate password strength using length, diversity, and entropy.

    Returns:
        StrengthResult with label, score (0–100), color, entropy, and diversity.
    """
    if not password:
        return StrengthResult(
            label=STRENGTH_WEAK,
            score=0.0,
            color=COLOR_STRENGTH_WEAK,
            entropy=0.0,
            diversity=0,
        )

    diversity = _count_character_diversity(password)
    entropy = calculate_entropy(password)
    score = _score_from_metrics(len(password), diversity, entropy)
    label, color = _label_and_color(score)

    return StrengthResult(
        label=label,
        score=score,
        color=color,
        entropy=entropy,
        diversity=diversity,
    )
