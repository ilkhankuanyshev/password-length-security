# Password Length Security — Reproducible Brute-Force Cost Model

Code and data for the paper **"The Impact of Password Length on Security:
A Reproducible Brute-Force Cost Model with Guess-Count Validation."**

One command regenerates every table and figure in the paper: the analytic
model (Section II), the guess-count check on 240 random MD5-hashed passwords
(E2), the measured single-core hashing throughput (E1), the crack-time
projections (E3) and the statistical reporting (E4).

## Quick start

```bash
git clone https://github.com/ilkhankuanyshev/password-length-security.git
cd password-length-security
pip install -r requirements.txt

python run_all.py          # full reproduction (~2-3 min; E1 timing included)
python run_all.py --fast   # keep the committed E1 measurements, redo the rest
python -m pytest tests -q  # unit tests for the model
```

Outputs are written to `data/`, `reports/tables/`, `reports/figures/` and
`reports/environment.md`.

## What is measured and what is projected

This distinction matters and is kept explicit throughout the paper.

| Kind | What | Where |
|---|---|---|
| **Measured here** | Single-core CPU throughput of MD5, SHA-256, bcrypt (cost 5 and 12) and Argon2id, mean ± s.d. of 5 runs | `data/e1_throughput.csv` |
| **Measured here** | Guess counts and wall-clock time of 240 exhaustive MD5 searches (short lengths only) | `data/e2_validation.csv` |
| **Published, not measured by us** | RTX 4090 rates for NTLM, MD5, SHA-256, bcrypt cost 5 (hashcat v6.2.6) | `data/gpu_benchmarks.csv` |
| **Extrapolated** | bcrypt cost-12 GPU rate = cost-5 rate × 2⁻⁷ | `data/gpu_benchmarks.csv` (`kind = extrapolated`) |
| **Projected** | Every GPU crack time and every minimum length L* | `reports/tables/table_ii.csv`, `table_iii.csv` |

The validated regime is MD5 on one CPU core for keyspaces up to about 1.2 × 10⁷.
Everything else is extrapolation from the model and the rates above.

## What each step does

| Step | Script | Paper element | Output |
|---|---|---|---|
| E1 — hashing throughput | `src/e1_throughput.py` | Table I, Fig. 4 | `data/e1_throughput.csv` |
| E2 — guess-count check | `src/e2_validation.py` | Table II, Fig. 2, Sec. III-A | `data/e2_validation.csv` |
| E3 — crack-time projection | `src/e3_projection.py` | Tables III–IV, Fig. 3 | `data/e3_projection.csv`, `reports/tables/table_ii.csv`, `table_iii.csv` |
| E4 — statistics | `src/e4_statistics.py` | Sec. III-A, III-C, III-D | `reports/tables/per_config_errors.csv`, `luds_correction.csv`, `prob_vs_expectation.csv`, `k_sensitivity.csv` |
| Environment | `src/environment.py` | Sec. II-D | `reports/environment.md` |
| Analytic model | `src/model.py` | Eqs. (1)–(5) | imported by all |
| Figures | `src/figures.py` | Fig. 2–4 | `reports/figures/*.{pdf,png}` |
| LaTeX tables | `src/tables.py` | Tables I, III, IV | `reports/tables/*.tex` |

(The CSV files `table_ii.csv` and `table_iii.csv` keep their original names;
in the revised paper they are Tables III and IV, because the per-configuration
error table was inserted as Table II.)

## Model summary

```
N        = |Σ|^L                          keyspace
E[G]     = (N + 1) / 2                    expected guesses
E[T]     = (N + 1) / (2 k R)              expected time, k devices at rate R
L*       = ceil( log(2 k R T*) / log|Σ| ) minimum length for E[T] >= T*
P(T<=t)  = t k R / N                      success probability grows linearly
L*(ε)    = ceil( log(k R T* / ε) / log|Σ| ) minimum length for P(T<=T*) <= ε
```

Time conversions use a 365-day year. A LUDS composition rule (at least one
uppercase, lowercase, digit and symbol) is evaluated on its *compliant*
keyspace, computed by inclusion–exclusion: for L = 8 it is 45.6 % of 95⁸,
i.e. 51.4 bits rather than 52.6.

## Reference results

From the committed reference run (see `reports/environment.md` for the machine):

* E2: all 12 configurations within the 95 % sampling interval, |z| ≤ 1.46;
  mean absolute percentage error 7.2 % over the 8 configurations with
  N ≥ 1000 and 9.2 % over all 12.
* Log–log regression of observed on predicted guesses: slope 1.010 ± 0.015.
* With K = 20 trials the design can only detect deviations above about 25 %,
  so E2 is a consistency check, not a high-power test.
* 12 lowercase characters outlast 8 unrestricted printable characters by ×14,
  and a compliant LUDS-8 password by ×31.

## Reproducibility notes

* **Deterministic parts.** E2 guess counts (seed 42), E3 and E4 are
  bit-for-bit reproducible on any machine.
* **Hardware-dependent parts.** E1 rates and E2 wall-clock times depend on
  the CPU and vary by a few percent between runs. The committed CSVs are the
  reference run reported in the paper; `python run_all.py --fast` keeps them.
  If you rerun E1 on your own machine, expect different absolute numbers with
  the same ordering and orders of magnitude.
* **GPU rates are not reproduced here.** They come from a single public
  benchmark (hashcat v6.2.6, one RTX 4090, NVIDIA driver 522.25, CUDA 11.8,
  October 2022): <https://gist.github.com/Chick3nman/32e662a5bb63bc4f51b847bb422222fd>.
  The hashcat mode of each rate is listed in `data/gpu_benchmarks.csv`.
* **Timing scope.** E1 times include candidate generation and ASCII encoding,
  i.e. the full per-guess cost, not the raw hash primitive alone.
* **Environment.** `requirements.txt` pins the versions used for the
  reference run.

## Scope and limits

The model describes uniformly random passwords under exhaustive search, which
is an upper bound on real strength: human-chosen passwords fall much sooner to
dictionary and model-based guessing. The attack code here is a deliberately
simple single-threaded teaching implementation used to check the guess-count
expectation on tiny keyspaces; it is not an optimised cracker.

## Layout

```
.
├── run_all.py                 # one-command reproduction
├── requirements.txt           # pinned versions
├── REVIEW_RESPONSE.md         # how each reviewer comment was addressed
├── src/
│   ├── model.py               # Eqs. (1)–(5), unit-tested
│   ├── e1_throughput.py       # E1
│   ├── e2_validation.py       # E2 (Algorithm 1)
│   ├── e3_projection.py       # E3
│   ├── e4_statistics.py       # E4
│   ├── environment.py         # run-environment capture
│   ├── figures.py             # Fig. 2–4
│   └── tables.py              # LaTeX tables
├── data/                      # measurements + published GPU rates
├── reports/                   # generated tables, figures, environment.md
└── tests/test_model.py
```

## License

MIT — see `LICENSE`.
