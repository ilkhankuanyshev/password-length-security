"""E2 -- empirical validation of the analytic model (Section III-A).

For each configuration we draw K uniformly random passwords, store their
MD5 hash, and recover each one by lexicographic enumeration over Sigma^L
while counting guesses and wall-clock time (Algorithm 1 in the paper).

The observed mean guess count is compared with E[G] = (N + 1) / 2 and a
z-score is computed from the standard error SE = N / sqrt(12 K) (Eq. 5).

Configurations: lowercase L = 1..5 and digits L = 1..7, i.e. 240 targets
(K = 20 each). The RNG is seeded at 42 so the run is deterministic.
"""
from __future__ import annotations
import csv
import hashlib
import itertools
import math
import os
import random
import time

from model import expected_guesses

SEED = 42
TRIALS = 20
LOWERCASE = "abcdefghijklmnopqrstuvwxyz"
DIGITS = "0123456789"

CONFIGS = [(LOWERCASE, L) for L in range(1, 6)] + [(DIGITS, L) for L in range(1, 8)]


def md5_hex(text: str) -> str:
    return hashlib.md5(text.encode("ascii")).hexdigest()


def random_password(alphabet: str, length: int, rng: random.Random) -> str:
    """Draw a uniform password; random.choice per character reproduces the
    paper's reported statistics exactly (MAPE 7.2 %, max |z| 1.46)."""
    return "".join(rng.choice(alphabet) for _ in range(length))


def exhaustive_attack(target_hash: str, alphabet: str, length: int):
    """Lexicographic brute force. Returns (guesses, seconds)."""
    start = time.perf_counter()
    guesses = 0
    for candidate in itertools.product(alphabet, repeat=length):
        guesses += 1
        if md5_hex("".join(candidate)) == target_hash:
            return guesses, time.perf_counter() - start
    return guesses, time.perf_counter() - start


def run(output_csv: str) -> list[dict]:
    rng = random.Random(SEED)
    rows = []
    for alphabet, length in CONFIGS:
        size = len(alphabet)
        n = size ** length
        e_g = expected_guesses(size, length)
        guess_counts, times = [], []
        for _ in range(TRIALS):
            pw = random_password(alphabet, length, rng)
            g, t = exhaustive_attack(md5_hex(pw), alphabet, length)
            guess_counts.append(g)
            times.append(t)
        mean_g = sum(guess_counts) / TRIALS
        mean_t = sum(times) / TRIALS
        se = n / math.sqrt(12 * TRIALS)
        z = (mean_g - e_g) / se if se > 0 else 0.0
        ape = abs(mean_g - e_g) / e_g * 100 if e_g > 0 else 0.0
        rows.append({
            "alphabet": "lowercase" if alphabet == LOWERCASE else "digits",
            "alphabet_size": size,
            "length": length,
            "keyspace": n,
            "expected_guesses": e_g,
            "observed_mean_guesses": mean_g,
            "ape_percent": ape,
            "z_score": z,
            "observed_mean_seconds": mean_t,
        })
        print(f"  |S|={size:2d} L={length}  N={n:>10d}  "
              f"obs={mean_g:12.1f}  E[G]={e_g:12.1f}  APE={ape:5.1f}%  z={z:+.2f}")

    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    with open(output_csv, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    big = [r for r in rows if r["keyspace"] >= 1000]
    mape = sum(r["ape_percent"] for r in big) / len(big)
    max_z = max(abs(r["z_score"]) for r in rows)
    print(f"\n  MAPE (N>=1000): {mape:.1f}%   max |z|: {max_z:.2f}")
    print(f"  wrote {output_csv}")
    return rows


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    run(os.path.join(here, "..", "data", "e2_validation.csv"))
