# Password Length Security — Reproducible Brute-Force Cost Model

Code and data for the paper **"The Impact of Password Length on Security:
An Empirically Validated Brute-Force Cost Model."**

The repository reproduces every table and figure in the paper from scratch:
the analytic model (Section II), the empirical validation on 240 random
MD5-hashed passwords (E2), the measured single-core hashing throughput (E1),
and the RTX 4090 crack-time projections (E3).

## Quick start

```bash
git clone https://github.com/<your-username>/password-length-security.git
cd password-length-security
pip install -r requirements.txt

python run_all.py          # full reproduction (~1–2 min; E1 timing included)
python run_all.py --fast   # skip the slow bcrypt/Argon2 throughput timing
```

Outputs are written to `data/`, `reports/tables/`, and `reports/figures/`.

## What each experiment does

| Experiment | Script | Paper element | Output |
|---|---|---|---|
| E1 — hashing throughput | `src/e1_throughput.py` | Table I, Fig. 4 | `data/e1_throughput.csv` |
| E2 — model validation | `src/e2_validation.py` | Fig. 2, Section III-A | `data/e2_validation.csv` |
| E3 — crack-time projection | `src/e3_projection.py` | Tables II–III, Fig. 3 | `data/e3_projection.csv`, `reports/tables/*.csv` |
| Analytic model | `src/model.py` | Eqs. (1)–(4) | imported by all |
| Figures | `src/figures.py` | Fig. 2–4 | `reports/figures/*.{pdf,png}` |
| LaTeX tables | `src/tables.py` | Tables I–III | `reports/tables/*.tex` |

## Reproducibility notes

* **Deterministic parts.** E2 fixes the RNG seed at 42 and E3 is pure
  arithmetic, so both are bit-for-bit reproducible. On this reference run
  E2 gives a mean absolute percentage error of **7.2 %** (max 16.7 % at five
  digits) with all `|z| ≤ 1.46`, matching the paper.
* **Hardware-dependent parts.** E1 measures wall-clock hashing speed, so the
  absolute H/s values depend on your CPU and will differ from the paper's
  Intel Xeon 2.1 GHz figures. Only the ordering and orders of magnitude are
  meant to reproduce. The GPU rates in `data/gpu_benchmarks.csv` are the
  published hashcat v6.2.6 RTX 4090 benchmark, not measured locally.
* **NTLM.** NTLM appears only in Table III (it uses the published NTLM GPU
  rate). It is intentionally not part of the CPU throughput measurement E1.

## Layout

```
.
├── run_all.py                 # one-command reproduction
├── requirements.txt
├── src/
│   ├── model.py               # Eqs. (1)–(4), unit-tested
│   ├── e1_throughput.py       # E1
│   ├── e2_validation.py       # E2 (Algorithm 1)
│   ├── e3_projection.py       # E3
│   ├── figures.py             # Fig. 2–4
│   └── tables.py              # Tables I–III as LaTeX
├── data/
│   └── gpu_benchmarks.csv     # published RTX 4090 hashcat rates (input)
├── reports/
│   ├── figures/               # generated PDF + 300-DPI PNG
│   └── tables/                # generated CSV + .tex
└── tests/
    └── test_model.py          # pytest unit tests for the model
```

## Tests

```bash
python -m pytest tests/ -q
```

## Environment

Python 3.11+ with the packages in `requirements.txt`
(`bcrypt`, `argon2-cffi`, `matplotlib`, `numpy`, `pytest`). MD5, SHA-256 and
the model use only the standard library.

## License

MIT — see `LICENSE`.
