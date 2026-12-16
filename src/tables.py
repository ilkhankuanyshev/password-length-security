"""Render the CSV tables as LaTeX booktabs fragments (Tables I-III).

Produces .tex files under reports/tables/ that can be \\input into the
manuscript so the numbers in the paper always match the computed data.
"""
from __future__ import annotations
import csv
import os


def _read(path):
    with open(path) as fh:
        return list(csv.DictReader(fh))


def table_ii_tex(tables_dir):
    rows = _read(os.path.join(tables_dir, "table_ii.csv"))
    lines = [r"\begin{tabular}{lrrrrr}", r"\toprule",
             r"Policy & $|\Sigma|$ & $L$ & $H$ (bits) & MD5 & bcrypt-12 \\",
             r"\midrule"]
    for r in rows:
        lines.append(f"{r['policy']} & {r['alphabet_size']} & {r['length']} "
                     f"& {r['entropy_bits']} & {r['md5_human']} "
                     f"& {r['bcrypt12_human']} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    _write(os.path.join(tables_dir, "table_ii.tex"), lines)


def table_iii_tex(tables_dir):
    rows = _read(os.path.join(tables_dir, "table_iii.csv"))
    lines = [r"\begin{tabular}{lcccc}", r"\toprule",
             r"Hash & Digits & Lowercase & Alphanum. & Printable \\",
             r"\midrule"]
    for r in rows:
        lines.append(f"{r['hash']} & {r['digits_1yr']}/{r['digits_100yr']} "
                     f"& {r['lowercase_1yr']}/{r['lowercase_100yr']} "
                     f"& {r['alphanumeric_1yr']}/{r['alphanumeric_100yr']} "
                     f"& {r['printable_1yr']}/{r['printable_100yr']} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    _write(os.path.join(tables_dir, "table_iii.tex"), lines)


def table_i_tex(data_dir, tables_dir):
    path = os.path.join(data_dir, "e1_throughput.csv")
    if not os.path.exists(path):
        return
    rows = _read(path)
    lines = [r"\begin{tabular}{llr}", r"\toprule",
             r"Scheme & Parameters & CPU (H/s) \\", r"\midrule"]
    for r in rows:
        lines.append(f"{r['scheme']} & {r['parameters']} "
                     f"& {float(r['cpu_hashes_per_sec']):.3g} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    _write(os.path.join(tables_dir, "table_i.tex"), lines)


def _write(path, lines):
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"  wrote {os.path.basename(path)}")


def run(data_dir, tables_dir):
    table_i_tex(data_dir, tables_dir)
    table_ii_tex(tables_dir)
    table_iii_tex(tables_dir)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    run(os.path.join(here, "..", "data"),
        os.path.join(here, "..", "reports", "tables"))
