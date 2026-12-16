"""E3 -- crack-time projections and policy tables (Sections III-C, III-D).

Combines the analytic model (Eq. 3-4) with the published RTX 4090 hashcat
rates in data/gpu_benchmarks.csv to produce:

  * Table II  -- expected time for one RTX 4090 to crack a random password
                 under seven policies, for MD5 and bcrypt cost 12.
  * Table III -- minimum length L* for E[T] >= 1 yr / 100 yr against
                 eight RTX 4090 GPUs, per hash and alphabet.
  * the projection curves plotted in Figure 3 (lengths 4-20).

The NTLM row of Table III uses the NTLM GPU rate (-m 1000), which is why
NTLM appears here even though it is not part of the CPU measurement E1.
"""
from __future__ import annotations
import csv
import os

from model import (ALPHABETS, YEAR, HOUR, DAY, entropy_bits,
                   expected_time_seconds, min_length, humanize_seconds)


def load_gpu_rates(path: str) -> dict[str, float]:
    rates = {}
    with open(path) as fh:
        for row in csv.DictReader(fh):
            rates[row["scheme"]] = float(row["gpu_hashes_per_sec"])
    return rates


# Policies for Table II: (label, alphabet_size, length, effective_alphabet_for_bits)
# The passphrase uses a 7776-word list (EFF large wordlist), 5 words.
POLICIES = [
    ("8 digits", 10, 8),
    ("8 lowercase (NIST MFA)", 26, 8),
    ("8 LUDS (legacy)", 95, 8),
    ("12 lowercase", 26, 12),
    ("15 lowercase (NIST)", 26, 15),
    ("16 alphanumeric", 62, 16),
    ("5-word passphrase", 7776, 5),
]


def table_ii(gpu_rates: dict[str, float], out_csv: str) -> list[dict]:
    md5 = gpu_rates["MD5"]
    bcrypt12 = gpu_rates["bcrypt-12"]
    rows = []
    for label, size, length in POLICIES:
        bits = entropy_bits(size, length)
        t_md5 = expected_time_seconds(size, length, md5, devices=1)
        t_bcrypt = expected_time_seconds(size, length, bcrypt12, devices=1)
        rows.append({
            "policy": label, "alphabet_size": size, "length": length,
            "entropy_bits": round(bits, 1),
            "md5_seconds": t_md5, "md5_human": humanize_seconds(t_md5),
            "bcrypt12_seconds": t_bcrypt, "bcrypt12_human": humanize_seconds(t_bcrypt),
        })
        print(f"  {label:26s} H={bits:5.1f}b  "
              f"MD5 {humanize_seconds(t_md5):>10s}  bcrypt12 {humanize_seconds(t_bcrypt):>10s}")
    _write(out_csv, rows)
    return rows


def table_iii(gpu_rates: dict[str, float], out_csv: str, devices: int = 8) -> list[dict]:
    hashes = {
        "NTLM": gpu_rates["NTLM"],
        "MD5": gpu_rates["MD5"],
        "SHA-256": gpu_rates["SHA-256"],
        "bcrypt-5": gpu_rates["bcrypt-5"],
        "bcrypt-12": gpu_rates["bcrypt-12"],
    }
    rows = []
    for hash_name, rate in hashes.items():
        row = {"hash": hash_name}
        line = f"  {hash_name:9s} "
        for alpha_name, size in ALPHABETS.items():
            l1 = min_length(size, rate, YEAR, devices)
            l100 = min_length(size, rate, 100 * YEAR, devices)
            row[f"{alpha_name}_1yr"] = l1
            row[f"{alpha_name}_100yr"] = l100
            line += f" {alpha_name[:5]}={l1}/{l100}"
        rows.append(row)
        print(line)
    _write(out_csv, rows)
    return rows


def projection_curves(gpu_rates: dict[str, float], out_csv: str) -> list[dict]:
    """E[T] for lengths 4-20, four alphabets under MD5, plus lowercase/bcrypt-12."""
    md5 = gpu_rates["MD5"]
    bcrypt12 = gpu_rates["bcrypt-12"]
    rows = []
    for length in range(4, 21):
        row = {"length": length}
        for name, size in ALPHABETS.items():
            row[f"{name}_md5_seconds"] = expected_time_seconds(size, length, md5)
        row["lowercase_bcrypt12_seconds"] = expected_time_seconds(26, length, bcrypt12)
        rows.append(row)
    _write(out_csv, rows)
    print(f"  projection curves for L=4..20 -> {out_csv}")
    return rows


def _write(path: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def run(data_dir: str) -> None:
    gpu_rates = load_gpu_rates(os.path.join(data_dir, "gpu_benchmarks.csv"))
    print("Table II (one RTX 4090):")
    table_ii(gpu_rates, os.path.join(data_dir, "..", "reports", "tables", "table_ii.csv"))
    print("\nTable III (L* vs 8 RTX 4090, 1yr/100yr):")
    table_iii(gpu_rates, os.path.join(data_dir, "..", "reports", "tables", "table_iii.csv"))
    print("\nProjection curves:")
    projection_curves(gpu_rates, os.path.join(data_dir, "e3_projection.csv"))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    run(os.path.join(here, "..", "data"))
