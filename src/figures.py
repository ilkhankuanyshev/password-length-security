"""Generate Figures 2-4 as vector PDF and 300-DPI PNG (Section III).

  Figure 2 -- observed vs predicted guesses (model validation, E2).
  Figure 3 -- projected crack time vs length for four alphabets (E3).
  Figure 4 -- measured single-core throughput per hash scheme (E1).

Run e1/e2/e3 first so the CSVs exist in data/ and reports/tables/.
"""
from __future__ import annotations
import csv
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HOUR = 3600.0
YEAR = 365 * 24 * HOUR


def _save(fig, out_dir, name):
    os.makedirs(out_dir, exist_ok=True)
    fig.savefig(os.path.join(out_dir, f"{name}.pdf"), bbox_inches="tight")
    fig.savefig(os.path.join(out_dir, f"{name}.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def _read(path):
    with open(path) as fh:
        return list(csv.DictReader(fh))


def figure2(data_dir, out_dir):
    rows = _read(os.path.join(data_dir, "e2_validation.csv"))
    fig, ax = plt.subplots(figsize=(5, 4))
    for alpha, marker, label in [("lowercase", "o", "lowercase, L = 1-5"),
                                 ("digits", "s", "digits, L = 1-7")]:
        pts = [r for r in rows if r["alphabet"] == alpha]
        ax.scatter([float(r["expected_guesses"]) for r in pts],
                   [float(r["observed_mean_guesses"]) for r in pts],
                   marker=marker, label=label, zorder=3)
    lim = [1, 1e8]
    ax.plot(lim, lim, "k--", linewidth=1, label="y = x", zorder=2)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xlabel("Predicted guesses  E[G]")
    ax.set_ylabel("Observed mean guesses")
    ax.legend(frameon=False, fontsize=8)
    ax.set_title("Model validation (240 random MD5 passwords)", fontsize=9)
    _save(fig, out_dir, "fig2_validation")


def figure3(data_dir, out_dir):
    rows = _read(os.path.join(data_dir, "e3_projection.csv"))
    L = [int(r["length"]) for r in rows]
    fig, ax = plt.subplots(figsize=(5.5, 4))
    series = [("digits_md5_seconds", "digits (|S|=10)", "-"),
              ("lowercase_md5_seconds", "lowercase (26)", "-"),
              ("alphanumeric_md5_seconds", "alphanumeric (62)", "-"),
              ("printable_md5_seconds", "printable (95)", "-"),
              ("lowercase_bcrypt12_seconds", "lowercase, bcrypt-12", "--")]
    for col, label, style in series:
        y = [math.log10(float(r[col])) for r in rows]
        ax.plot(L, y, style, marker=".", label=label)
    ax.axhline(math.log10(HOUR), color="grey", linewidth=0.6)
    ax.axhline(math.log10(YEAR), color="grey", linewidth=0.6)
    ax.text(4, math.log10(HOUR) + 0.2, "1 hour", fontsize=7, color="grey")
    ax.text(4, math.log10(YEAR) + 0.2, "1 year", fontsize=7, color="grey")
    ax.set_xlabel("Password length  L")
    ax.set_ylabel(r"$\log_{10}$ E[T] (seconds)")
    ax.set_title("Projected crack time, one RTX 4090", fontsize=9)
    ax.legend(frameon=False, fontsize=8)
    _save(fig, out_dir, "fig3_length")


def figure4(data_dir, out_dir):
    rows = _read(os.path.join(data_dir, "e1_throughput.csv"))
    labels = [f"{r['scheme']}\n{r['parameters']}".replace(" -", "")
              for r in rows]
    rates = [float(r["cpu_hashes_per_sec"]) for r in rows]
    fig, ax = plt.subplots(figsize=(5.5, 4))
    bars = ax.bar(range(len(rates)), rates)
    ax.set_yscale("log")
    ax.set_xticks(range(len(rates)))
    ax.set_xticklabels([r["scheme"] for r in rows], fontsize=8)
    ax.set_ylabel("Hashes per second (log)")
    ax.set_title("Measured single-core throughput (E1)", fontsize=9)
    for b, v in zip(bars, rates):
        ax.text(b.get_x() + b.get_width() / 2, v * 1.3, f"{v:.1e}",
                ha="center", fontsize=7)
    _save(fig, out_dir, "fig4_throughput")


def run(data_dir, out_dir):
    figure2(data_dir, out_dir)
    figure3(data_dir, out_dir)
    if os.path.exists(os.path.join(data_dir, "e1_throughput.csv")):
        figure4(data_dir, out_dir)
    print(f"  figures written to {out_dir}")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    run(os.path.join(here, "..", "data"),
        os.path.join(here, "..", "reports", "figures"))
