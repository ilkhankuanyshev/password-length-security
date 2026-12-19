# Response to peer review (paper P998)

Three anonymous reviews were received (two "major revision", one "minor
revision"). This file maps each comment to the change made in the paper and in
this repository. R1, R2, R3 are the three reviewers; M = major, m = minor.

## Summary of the revision

1. **Title and framing.** "An Empirically Validated Brute-Force Cost Model"
   became "A Reproducible Brute-Force Cost Model with Guess-Count Validation".
   E2 is now described as a consistency check of the guess-count model and the
   sampler, and every GPU, slow-hash and long-length number is labelled a
   projection.
2. **Statistics.** Per-configuration errors and z-scores for all 12
   configurations, a slope test, and the minimal detectable deviation of the
   K = 20 design replace the bare R² claim.
3. **Inputs.** NTLM is documented in Table I with its source and hashcat mode;
   the bcrypt cost-12 GPU rate is marked as extrapolated; k = 8 is justified and
   a sensitivity analysis over k is reported.
4. **Model.** A success-probability target L*(ε) is added, and the LUDS
   baseline uses its compliant keyspace (51.4 bits instead of 52.6).
5. **Reproducibility.** Public repository, pinned versions, captured
   environment, raw CSVs, five runs with standard deviations.

## Not done, and why

These suggestions were not carried out; the paper now states the limitation
instead of claiming more than was measured.

* **No independent GPU measurement and no second benchmark.** We have no GPU
  hardware. All GPU rates remain a single published source and are labelled as
  projections (R1-M1, R1-M2, R2-M3, R3-M1, R3-M3).
* **No timing with an optimised cracker.** R2-M1 offered two options; we took
  the reframing option rather than adding new attack measurements.
* **K was not increased and no equivalence test was added.** We report the
  minimal detectable deviation (about 25 %) and call the result a
  non-rejection (R2-M1 b, c).
* **Argon2id is not added to the projections.** We have no attacker-side rate,
  so the conclusion was softened instead (R2-M4).
* **No guessing-model evaluation on real password corpora.** Left as future
  work; recommendations are now stated as conditional (R3-M5).

## Reviewer 1

| Comment | Change |
|---|---|
| M1 — validation covers only MD5 and short lengths | Sec. I and III-A separate the guess-count check from the throughput projections; Sec. III-A ends by stating the validated regime (MD5, one core, N ≤ 1.2 × 10⁷). |
| M2 — bcrypt-12 GPU rate derived; NTLM unexplained | Table I has an NTLM row with rate, source and mode, and a † footnote marking bcrypt-12 as extrapolated; Sec. III-D gives the sensitivity to a factor-of-two error. `data/gpu_benchmarks.csv` has `hashcat_mode` and `kind` columns. |
| M3 — R² = 0.999 overstated | Sec. III-A reports n = 12, the regression slope with 95 % CI, and states that it is a consistency check on the log scale. |
| M4 — code only on request | Public repository; Sec. IV-A "Reproducibility". |
| m1 — Algorithm 1 collisions | Comment added: targets assumed to have distinct hashes; none observed. |
| m2 — Table of policy times mixes measured and projected | Caption and footnote state that all values are projections. |
| m3 — minimum-length table: NTLM and cell meaning | Caption defines the three values per cell; footnote cites the source. |

## Reviewer 2

| Comment | Change |
|---|---|
| M1 — E2 tests the implementation; low power | Title, abstract, Sec. II-D and III-A reframed; relative SE (13 %) and minimal detectable deviation (25 %) reported. `e4_statistics.design_power`. |
| M2 — fit statistics inflate agreement | Abstract states the N ≥ 10³ restriction and the log scale; new Table II lists APE and z for all 12 configurations (9.2 % over all 12); slope 1.010 ± 0.015 for guesses and 0.998 ± 0.017 for time; ±1.96 SE error bars in Fig. 2. `e4_statistics.per_config_table`, `log_log_regression`. |
| M3 — one benchmark; NTLM; k = 8 | NTLM in Table I; k = 8 justified in Sec. II-D; L* for k = 1, 8, 10², 10⁴ in Sec. III-D. `e4_statistics.k_sensitivity`. No second benchmark (see above). |
| M4 — Argon2id claims | Conclusion now recommends "slow hashing such as bcrypt" and says the memory-hard effect was not measured; parameters t = 2, m = 19 MiB, p = 1 and argon2-cffi 25.1.0 reported. |
| M5 — expectation vs success probability | Eq. (5) L*(ε) added with the explanation that P(T ≤ t) is linear; third value in each cell of the minimum-length table (ε = 1 %). `model.min_length_prob`, `model.success_probability`. |
| M6 — LUDS keyspace overestimated | Compliant keyspace by inclusion–exclusion: 45.6 % of 95⁸, 51.4 bits, 2.6 h under MD5; advantage of 12 lowercase is ×31 (×14 against unrestricted printable). `model.luds_compliant_keyspace`. |
| M7 — reproducibility | Exact environment in Sec. II-D and `reports/environment.md`; five runs with s.d. in Table I; pinned `requirements.txt`. |
| M8 — novelty | Gap and contributions rewritten; Sec. II-B states that the ×\|Σ\| scaling is an identity; Sec. III-E states what is and is not new. |
| m1 — reference [14] URL | Correct `gist.github.com` URL, typeset with `\url` (xurl), no inserted spaces. |
| m2 — Fig. 4 ticks and error bars | Tick at every decade; s.d. given numerically in Table I; caption explains the bars are below 3 % of each mean. |
| m3 — passphrase word list | EFF long list named and cited; words counted; attacker knows the list. |
| m4 — "(expected time)" in headers | Columns are now headed E[T]. |
| m5 — "weakest choice" | Now "the smallest alphabet they permit". |
| m6 — SHA extensions | Test CPU reports the `sha_ni` flag; stated in Sec. II-D and III-D. |
| m7 — multi-target attacks | Stated as out of scope in Sec. II-A. |
| m8 — Var(G) | Exact (N² − 1)/12 given, approximation error noted. |
| m9 — year length | 365 days, stated in Sec. II-D and the table caption; boundary case 5.997 noted. |
| m10 — Fig. 3 labels | Larger reference-line labels; legend moved above the plot; line markers added. |

## Reviewer 3

| Comment | Change |
|---|---|
| M1 — evidence does not validate the projections | Same as R1-M1 and R2-M1; abstract and conclusion narrowed. |
| M2 — measurement protocol | Environment, library versions, Argon2 parallelism, timed region and run-level dispersion reported; raw values in `data/e1_throughput.csv` (mean, s.d., min, max). |
| M3 — comparability of rates; arithmetic | Hash modes, driver and units in `data/gpu_benchmarks.csv`; arithmetic is `src/e3_projection.py`; four rounding slips in the bcrypt-12 column of the policy table were corrected (1.1 × 10⁶, 1.8 × 10¹⁰, 5.3 × 10¹⁷, 3.1 × 10⁸ yr). |
| M4 — bounding the inference | Same as R2-M1 and R2-M2. |
| M5 — conditional scope of recommendations | Each recommendation in Sec. III-C, III-E and IV-B is stated as conditional on uniformly random passwords and the projected rates. |
| m1 — references [4] and [14] | Both checked against the publisher pages; [14] carries driver, CUDA version and month. |
| m2 — Fig. 4 vs Table I | Caption says CPU only, GPU rates not shown. |
| m3 — passphrase construction | Defined in Sec. II-D (uniform, independent, known list). |

## Numbers that changed

| Item | Before | After | Reason |
|---|---|---|---|
| LUDS-8 entropy | 52.6 bits | 51.4 bits | compliant keyspace |
| LUDS-8 under MD5, one GPU | 5.6 h | 2.6 h | compliant keyspace |
| 12 lowercase vs LUDS-8 | ×14 | ×31 | compliant keyspace (×14 still holds against unrestricted printable) |
| Table I CPU rates | single means, 3 runs | mean ± s.d., 5 runs, reference run in this repository | reproducibility |
| bcrypt-12 column, four entries | 1.0e6, 1.9e10, 5.2e17, 3.2e8 yr | 1.1e6, 1.8e10, 5.3e17, 3.1e8 yr | rounding slips |
| Paper length | 4 pages | 5 pages | added table, equation and caveats |
