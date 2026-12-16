"""Analytic brute-force cost model.

Implements the closed-form expressions from Section II of the paper:

    N = |Sigma|^L                       search space size      (Eq. 1)
    H = L * log2(|Sigma|)               entropy in bits        (Eq. 1)
    E[G] = (N + 1) / 2                   expected guess index   (Eq. 2)
    E[T] = (N + 1) / (2 * k * R)         expected time-to-crack (Eq. 3)
    L*  = ceil(log(2 k R T*) / log|S|)   minimum length         (Eq. 4)

All functions are pure and unit-tested in tests/test_model.py.
"""
from __future__ import annotations
import math

# Standard alphabets used throughout the study.
ALPHABETS = {
    "digits": 10,
    "lowercase": 26,
    "alphanumeric": 62,
    "printable": 95,
}


def keyspace(alphabet_size: int, length: int) -> int:
    """Number of candidate passwords N = |Sigma|^L (Eq. 1)."""
    return alphabet_size ** length


def entropy_bits(alphabet_size: int, length: int) -> float:
    """Shannon entropy H = L * log2(|Sigma|) of a uniform password (Eq. 1)."""
    return length * math.log2(alphabet_size)


def expected_guesses(alphabet_size: int, length: int) -> float:
    """Expected index of the correct guess, E[G] = (N + 1) / 2 (Eq. 2)."""
    return (keyspace(alphabet_size, length) + 1) / 2.0


def expected_time_seconds(alphabet_size: int, length: int,
                          hash_rate: float, devices: int = 1) -> float:
    """Expected time-to-crack in seconds, E[T] = (N + 1) / (2 k R) (Eq. 3).

    hash_rate R is in hashes per second, devices k is the number of
    identical attack devices.
    """
    return expected_guesses(alphabet_size, length) / (devices * hash_rate)


def min_length(alphabet_size: int, hash_rate: float, target_seconds: float,
               devices: int = 1) -> int:
    """Smallest length L* keeping E[T] >= target_seconds (Eq. 4)."""
    numerator = math.log(2 * devices * hash_rate * target_seconds)
    return math.ceil(numerator / math.log(alphabet_size))


# Convenient time constants (seconds).
SECOND = 1.0
HOUR = 3600.0
DAY = 24 * HOUR
YEAR = 365.0 * DAY


def humanize_seconds(seconds: float) -> str:
    """Render a duration as a compact human-readable string."""
    if seconds < 1e-3:
        return f"{seconds * 1e6:.1f} us"
    if seconds < 1.0:
        return f"{seconds * 1e3:.1f} ms"
    if seconds < 60:
        return f"{seconds:.1f} s"
    if seconds < HOUR:
        return f"{seconds / 60:.1f} min"
    if seconds < DAY:
        return f"{seconds / HOUR:.1f} h"
    if seconds < YEAR:
        return f"{seconds / DAY:.1f} d"
    years = seconds / YEAR
    if years < 1e3:
        return f"{years:.1f} yr"
    return f"{years:.1e} yr"
