"""E1 -- measured single-core hashing throughput (Section III-B, Table I).

Each scheme hashes a batch of sequential candidates; we report the mean
hashes-per-second over three runs. MD5/SHA-256 are measured over many
iterations, bcrypt/Argon2id over far fewer because they are slow by design.

Absolute numbers depend on the CPU, so they will differ from the paper's
Intel Xeon 2.1 GHz figures; the ordering and the orders of magnitude are
the reproducible part.
"""
from __future__ import annotations
import csv
import hashlib
import os
import time

import bcrypt
from argon2 import PasswordHasher
from argon2.low_level import Type

SEED_TEXT = "candidate"


def _rate(hash_fn, iterations: int) -> float:
    start = time.perf_counter()
    for i in range(iterations):
        hash_fn(f"{SEED_TEXT}{i}".encode("ascii"))
    elapsed = time.perf_counter() - start
    return iterations / elapsed


def measure_md5(iterations: int = 500_000) -> float:
    return _rate(lambda b: hashlib.md5(b).digest(), iterations)


def measure_sha256(iterations: int = 500_000) -> float:
    return _rate(lambda b: hashlib.sha256(b).digest(), iterations)


def measure_bcrypt(cost: int, iterations: int = 20) -> float:
    salt = bcrypt.gensalt(rounds=cost)
    return _rate(lambda b: bcrypt.hashpw(b[:72], salt), iterations)


def measure_argon2id(iterations: int = 20) -> float:
    ph = PasswordHasher(time_cost=2, memory_cost=19 * 1024, parallelism=1,
                        hash_len=32, type=Type.ID)
    return _rate(lambda b: ph.hash(b), iterations)


def run(output_csv: str, runs: int = 3) -> list[dict]:
    schemes = [
        ("MD5", "-", measure_md5),
        ("SHA-256", "-", measure_sha256),
        ("bcrypt", "cost 5", lambda: measure_bcrypt(5)),
        ("bcrypt", "cost 12", lambda: measure_bcrypt(12, iterations=5)),
        ("Argon2id", "t=2, 19 MiB", measure_argon2id),
    ]
    rows = []
    for name, params, fn in schemes:
        samples = [fn() for _ in range(runs)]
        mean = sum(samples) / runs
        sd = (sum((s - mean) ** 2 for s in samples) / runs) ** 0.5
        rows.append({"scheme": name, "parameters": params,
                     "cpu_hashes_per_sec": mean, "cpu_sd": sd})
        print(f"  {name:9s} {params:12s}  {mean:12.1f} H/s  (sd {sd:.1f})")

    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    with open(output_csv, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"  wrote {output_csv}")
    return rows


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    run(os.path.join(here, "..", "data", "e1_throughput.csv"))
