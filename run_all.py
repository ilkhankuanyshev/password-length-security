"""Reproduce the whole study end to end.

    python run_all.py            # full run (E1 throughput can take ~1-2 min)
    python run_all.py --fast     # skip E1 bcrypt/argon2 throughput timing

Outputs:
    data/e1_throughput.csv, e2_validation.csv, e3_projection.csv
    reports/environment.md
    reports/tables/table_i|ii|iii.csv and .tex
    reports/tables/per_config_errors.csv, luds_correction.csv,
        prob_vs_expectation.csv, k_sensitivity.csv
    reports/figures/fig2|fig3|fig4 .pdf/.png
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))

import e1_throughput
import e2_validation
import e3_projection
import e4_statistics
import environment
import figures
import tables

DATA = os.path.join(HERE, "data")
REPORTS = os.path.join(HERE, "reports")
TABLES = os.path.join(HERE, "reports", "tables")
FIGS = os.path.join(HERE, "reports", "figures")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fast", action="store_true",
                        help="skip the slow E1 throughput measurement")
    args = parser.parse_args()

    if not args.fast:
        print("[E1] measuring single-core throughput ...")
        e1_throughput.run(os.path.join(DATA, "e1_throughput.csv"))
    else:
        print("[E1] skipped (--fast)")

    print("\n[E2] validating model on 240 MD5 attacks ...")
    e2_validation.run(os.path.join(DATA, "e2_validation.csv"))

    print("\n[E3] projecting crack times and building tables ...")
    e3_projection.run(DATA)

    print("\n[E4] statistical reporting (per-config, regression, LUDS, k) ...")
    e4_statistics.run(DATA, TABLES)

    print("\n[env] capturing run environment ...")
    environment.run(os.path.join(REPORTS, "environment.md"))

    print("\n[tables] rendering LaTeX fragments ...")
    tables.run(DATA, TABLES)

    print("\n[figures] rendering PDF/PNG ...")
    figures.run(DATA, FIGS)

    print("\nDone. See data/, reports/ and reports/tables|figures/.")


if __name__ == "__main__":
    main()
