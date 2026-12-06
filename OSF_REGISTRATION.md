# QuantGuard: A Measurement-Driven Research Framework for Post-Quantum Cryptographic Transition

---

**Registration DOI:** [10.17605/OSF.IO/W4S7Y](https://doi.org/10.17605/OSF.IO/W4S7Y)
**Registration Type:** OSF Preregistration (retrospective)
**Registry:** OSF Registries
**Date Created:** Dec 3, 2026, 9:22 AM
**Date Registered:** Dec 3, 2026, 9:22 AM
**License:** CC-By Attribution 4.0 International
**Contributor:** Samir Baladi

---

## Data / Analytic Code / Materials / Papers / Supplements

The following files were attached to this registration:

- `QuantGuard_Research_Paper_v0.1.0.pdf`
- `README.md`
- `PROJECT_STATUS.md`
- `Appendix_A_Reproducibility.md`
- `Appendix_C_Discrepancy_Register.md`
- `results.json`
- `model.json`

---

## Overview

### Research questions or hypotheses

**RQ1 (security).** What does a hybrid combiner actually guarantee, and what does it leave open?

**RQ2 (cost).** What is the marginal CPU, byte, and latency cost of X25519MLKEM768 in a real TLS 1.3 handshake, relative to X25519 and to pure ML-KEM-768?

**RQ3 (deployability).** Which negotiation and wire-size effects (HelloRetryRequest, ClientHello size, TCP initial window, certificate chains) decide whether that cost is paid in extra round trips?

**RQ4 (governance).** How should urgency and sequencing be decided, and what architecture keeps the next algorithm change cheap?

### Foreknowledge of data or evidence

**Analyses in this plan have been conducted already.** At least some of the analyses described in this analysis plan have been conducted by the authors making this a retrospective registration.

### Explanation of foreknowledge and managing unintended influences

This is a **retrospective registration** of a completed working draft (QuantGuard v0.1.0, December 2026). All measurements and analyses reported in the paper have been conducted. The registration serves as a timestamped archival record, not as a pre-registration of planned analyses.

**What was measured (already conducted):**
- Study A: ML-KEM primitive costs (liboqs `speed_kem`, two 3-second runs)
- Study B: 30,000 full TLS 1.3 handshakes per group (X25519, ML-KEM-768, X25519MLKEM768), 3 rounds each
- Study C: 3,000 handshakes × 6 negotiation scenarios
- Study D: Analytical wire-size + TCP-flight model

**What was computed (already conducted):**
- Percentile bootstrap (4,000 resamples, seed 20261203)
- Mann-Whitney U test (probability of superiority)
- Mosca margin for 5 synthetic data classes
- Capacity planning from measured deltas

**What was cited (from literature):**
- FIPS 203, FIPS 204, FIPS 205
- RFC 6928, RFC 7748, RFC 8446, RFC 10024
- NIST IR 8547
- 44 references (Appendix B)

**Transparency measures taken:**
- Evidentiary labels [M] / [A] / [I] / [C] on every table and figure
- Discrepancy register (Appendix C) documenting 12 departures from the supplied draft
- Reproducibility confirmed: diff = 0.00 across all 9 medians
- Raw data archived in `measurements/` (2.2 MB, 38 files)
- All 53 validation tests passing
- Code available at https://github.com/gitdeeper16/QuantGuard

**What this registration does NOT claim:**
- Peer review
- Independent replication
- Network-level latency measurements
- ML-DSA authentication by measurement

---

## Research Design

### Study type

**Simulation study:** Using existing or synthetic data to assess performance of a model, mimic operation of an existing or proposed system, or predict possible outcomes in a controlled context. This may include demonstration of methods, many varieties of modeling, prediction of policy impacts, simulating behavior or outcomes in a population, and other designs.

### Intention for causal interpretation

**No causal relationship inferred:** This study is not intended to inform a causal relationship.

### Blinding of experimental treatments

**No blinding is involved.**

### Additional blinding during research or analysis

No blinding applicable. This is a measurement study, not a randomized experiment.

### Study design

**QuantGuard is a measurement study with four sub-studies (A–D), not a randomized experiment.**

**Study A — ML-KEM primitives (isolated)**
- Design: Repeated measures (two 3-second runs per parameter set)
- Units: ML-KEM-512, ML-KEM-768, ML-KEM-1024
- Outcome: mean CPU µs per operation (keygen, encaps, decaps)
- Comparison: X25519 shared-secret derivation (OpenSSL speed)

**Study B — Full TLS 1.3 handshake CPU (main comparison)**
- Design: 3 groups × 3 rounds × 10,000 handshakes = 30,000 per group
- Groups: X25519 (classical), ML-KEM-768 (pure PQ), X25519MLKEM768 (hybrid)
- Groups rotated between rounds to control for host drift
- Warm-up: 200 handshakes discarded per run
- Between-subject: groups (not within-subject)
- Outcome: median CPU µs per handshake (client, server, total)
- Statistics: percentile bootstrap (4,000 resamples, seed 20261203), Mann-Whitney U (probability of superiority)

**Study C — Negotiation scenarios**
- Design: 6 scenarios × 3,000 handshakes each
- Scenarios:
  - A: hybrid both sides (3 flights)
  - B: hybrid client, X25519 server (HRR → 5 flights)
  - C: hybrid-or-X25519 client, X25519 server (3 flights)
  - D: both support hybrid (3 flights)
  - E: classical only (3 flights)
  - F: failure case (no overlap)
- Outcome: negotiated group, flight count, HRR presence

**Study D — Analytical wire-size + TCP-flight model**
- Design: Analytical (no measurement)
- Inputs: FIPS 203 (ML-KEM sizes), FIPS 204 (ML-DSA sizes), RFC 7748 (X25519), RFC 6928 (TCP initial window = 10 segments)
- Outputs: server flight size for ML-DSA-44/65/87 × 1/2 certs, rounds needed under initial window of 10 and 3 segments
- Latency model: LAN / WAN / SAT profiles with measured CPU + computed flights

**Counterbalancing**
- In Study B, group order rotated between rounds to control for temporal drift on the shared VM.
- No randomization of treatments (not a randomized experiment).

**Measurement environment**
- Cloud VM (KVM), 2 vCPUs, Intel Xeon @ 2.10 GHz, 8 GB RAM, Ubuntu 24.04.5
- OpenSSL 3.0.13 + oqs-provider (commit bad5f86) + liboqs 0.18.0-dev (commit 43f2367)
- In-memory BIOs (no network, no sockets, no kernel)
- Thread-CPU clock around every `SSL_do_handshake` call
- Authentication: self-signed ECDSA P-256 (386 B DER), client verification disabled
- Session tickets and resumption disabled

**Attached:** `PROJECT_STATUS.md`, `README.md`, `QuantGuard_Research_Paper_v0.1.0.pdf`

### Randomization

Not applicable. This is not a randomized study. However, Study B uses **group-order rotation** between rounds (round 1: X25519 → ML-KEM → Hybrid; round 2: ML-KEM → Hybrid → X25519; round 3: Hybrid → X25519 → ML-KEM) to control for temporal drift on the shared VM. This is not randomization of treatments.

---

## Sampling

### Data collection procedures

**QuantGuard is a measurement study of TLS 1.3 handshakes on a single cloud VM, not a study of human subjects or a population sample.**

**Data sources**
- **Primary data (generated):** TLS 1.3 handshakes executed in-memory using OpenSSL 3.0.13 + oqs-provider. No network, no sockets, no kernel involvement.
- **Secondary data (computed):** FIPS 203 (ML-KEM sizes), FIPS 204 (ML-DSA sizes), RFC 7748 (X25519), RFC 6928 (TCP initial window).
- **Tertiary data (cited):** literature on hybrid combiners, NIST standardization, and QKD.

**Measurement environment**
- **Machine:** Cloud VM (KVM), 2 vCPUs, Intel Xeon @ 2.10 GHz, 8 GB RAM, Ubuntu 24.04.5, kernel 6.18.44. Shared host; no CPU pinning or frequency control.
- **TLS stack:** OpenSSL 3.0.13 + oqs-provider (commit bad5f86) + liboqs 0.18.0-dev (commit 43f2367). Release build with runtime CPU-feature dispatch; AVX2 available.
- **Harness:** C program (gcc 13.3, -O2). Creates a TLS 1.3 client and server in one process, joins them with memory BIOs, drives `SSL_do_handshake` alternately. Thread-CPU clock around every call.
- **Authentication:** Self-signed ECDSA P-256 (386 B DER). Client does not verify chain (verification disabled) but still verifies CertificateVerify. Session tickets and resumption disabled.

**Sampling procedure (per study)**

**Study A — ML-KEM primitives:**
- Two 3-second runs of `liboqs speed_kem` per parameter set (ML-KEM-512/768/1024).
- Each run covers several hundred thousand iterations (mean per operation reported).

**Study B — Full handshake CPU (main):**
- 3 rounds × 10,000 handshakes per group = 30,000 per group.
- 3 groups: X25519, ML-KEM-768, X25519MLKEM768.
- Group order rotated between rounds to control for temporal drift.
- 200 warm-up handshakes discarded per run.
- In-memory BIOs (no network).

**Study C — Negotiation scenarios:**
- 6 scenarios × 3,000 handshakes each.
- Scenarios vary group-list asymmetry between client and server.

**Study D — Analytical model:**
- No sampling. Inputs are FIPS 203/204, RFC 7748/6928 sizes.
- Outputs are computed (rounds needed under initial window of 10 and 3 segments).

**Inclusion criteria**
- Handshake completes successfully (both client and server finish).
- TLS 1.3 protocol version.
- No session resumption.
- ECDSA P-256 leaf certificate.

**Exclusion criteria**
- Failed handshakes (incomplete).
- Warm-up runs (first 200 per run).
- Handshakes with session tickets enabled (disabled in config).

**Expected duration**
- Study A: ~10 seconds.
- Study B: ~90 minutes (30,000 × 3 groups × ~60 µs mean + overhead).
- Study C: ~10 minutes (18,000 handshakes).
- Study D: instant (analytical).

**Data location**
- Raw data: `measurements/Study_{A,B,C}_*/raw/` (38 files, 2.2 MB).
- Processed: `measurements/Study_{B,D}_*/processed/` (`results.json`, `model.json`).
- Harness: `harness/` (C source + Makefile).
- Analysis: `analysis/` (Python scripts).
- Repository: https://github.com/gitdeeper16/QuantGuard

### Data collection procedures — File upload

`Appendix_C_Discrepancy_Register.md`, `Appendix_A_Reproducibility.md`

### Sample size

**Study A — ML-KEM primitives:**
- 2 runs × 3 seconds each per parameter set (ML-KEM-512/768/1024).
- Each run: several hundred thousand iterations (exact count in liboqs output).
- No sample-size formula; the 3-second window is the liboqs default.

**Study B — Full handshake CPU (main comparison):**
- 30,000 handshakes per group × 3 groups = **90,000 handshakes**.
- 3 rounds × 10,000 per round per group.
- 200 warm-up handshakes discarded per run (not counted).
- Sample size is **equal across groups** (30,000 each).

**Study C — Negotiation scenarios:**
- 3,000 handshakes per scenario × 6 scenarios = **18,000 handshakes**.
- Equal across scenarios.

**Study D — Analytical model:**
- No sampling. Inputs are **published sizes** (FIPS 203/204, RFC 7748/6928).
- Outputs are **deterministic** (no variance).
- The model is evaluated over 3 network profiles (LAN, WAN, SAT) and 3 certificate configurations (1 or 2 certs, 3 ML-DSA levels).

**Total sample size across studies:** 108,000 handshakes + 2 × 3-second primitive runs + analytical model.

### Sample size rationale

**Study B (main comparison) — 30,000 handshakes per group:**
- **Distribution shape:** CPU times are right-skewed by scheduling noise on a shared VM. Medians and percentile bootstrap are used instead of means.
- **Bootstrap precision:** 4,000 resamples give a 95% CI width of ~3 µs around the +72 µs median difference. Pilot runs with 1,000 handshakes gave CIs too wide to distinguish hybrid from X25519 reliably.
- **Effect size:** The expected delta is ~72 µs; the within-group interquartile range is ~200 µs. To detect a 72 µs shift with reasonable power at n=30,000 per group is conservative.
- **No formal power analysis** was performed because (a) the primary outcome is a median difference, not a mean, and (b) no prior estimate of variance existed. The sample size was chosen empirically: pilot runs showed that at n=10,000 the bootstrap CI stabilized; we tripled it (n=30,000) to be conservative.

**Study A — two 3-second runs:**
- liboqs `speed_kem` default duration. Two runs capture run-to-run variance (reported as range).

**Study C — 3,000 handshakes per scenario:**
- Negotiation is deterministic given the group lists; 3,000 confirms no flakiness and captures CPU time distribution.

**Study D — no sampling:**
- Deterministic model from published sizes.

### Starting and stopping rules

**Study A — ML-KEM primitives:**
- **Starting:** After building liboqs 0.18.0-dev (commit 43f2367) and confirming the binary runs.
- **Stopping:** Fixed duration (3 seconds per run, liboqs default). Two runs per parameter set.

**Study B — Full handshake CPU:**
- **Starting:** After building the harness (`make`), confirming the self-signed cert is generated, and running 200 warm-up handshakes (discarded).
- **Stopping:** Fixed count (10,000 per round per group). Three rounds. Total 30,000 per group.
- **Abort criterion:** If any round produced fewer than 9,500 successful handshakes (i.e., >5% failure), the round would be re-run. This did not occur.

**Study C — Negotiation scenarios:**
- **Starting:** After confirming group lists are set as intended (verified via `openssl s_client -groups`).
- **Stopping:** Fixed count (3,000 per scenario).
- **Abort criterion:** Scenario F (no overlap) is expected to fail; it is counted as a documented failure case, not a sample.

**Study D — Analytical model:**
- **No starting/stopping rules** (deterministic computation).

---

## Variables

### Manipulated variables

**This is a measurement study, not a randomized experiment. There is no random assignment of subjects to treatments. The manipulated factors are controlled experimental conditions, not treatment arms.**

**Factor 1: Key-exchange group (Study B — main comparison)**
- `X25519` (classical)
- `mlkem768` (pure post-quantum)
- `X25519MLKEM768` (hybrid: X25519 + ML-KEM-768)

Each level is configured via `SSL_CTX_set1_groups_list()` on both client and server contexts. Groups are not randomized; they are run in **rotated order** between rounds to control for temporal drift.

**Factor 2: Negotiation asymmetry (Study C)**
- A: hybrid both sides
- B: hybrid client, X25519 server (triggers HRR)
- C: hybrid-or-X25519 client, X25519 server
- D: both support hybrid
- E: classical only
- F: no overlap (failure case)

**Factor 3: ML-KEM parameter set (Study A)**
- ML-KEM-512
- ML-KEM-768
- ML-KEM-1024

**Factor 4: ML-DSA parameter set and certificate chain length (Study D — analytical)**
- ML-DSA-44, ML-DSA-65, ML-DSA-87
- 1 cert, 2 certs
- ECDSA-P256 baseline (1 or 2 certs)

**Controlled (fixed) parameters**
- TLS 1.3 only (min/max proto version set)
- Session tickets disabled
- Session resumption disabled
- Self-signed ECDSA P-256 leaf (386 B DER)
- Client verification disabled (CertificateVerify still checked)
- Memory BIOs (no network, no sockets, no kernel)
- 200 warm-up handshakes discarded per run

### Manipulated variables — File upload

No files selected.

### Measured variables

**Outcome measures (primary):**
- `client_cpu_us` — thread-CPU time on the client side, summed over handshake calls (µs)
- `server_cpu_us` — thread-CPU time on the server side (µs)
- `wall_us` — wall-clock time for the handshake (µs)
- `total_cpu_us` — `client_cpu_us + server_cpu_us` (derived; see Indices)

**Outcome measures (Study C — negotiation):**
- `negotiated_group` — the group selected after negotiation (string)
- `flight_count` — number of flights before application data (3 or 5)
- `hrr_present` — whether HelloRetryRequest was triggered (boolean)
- `hrr_extra_rtt` — extra round trips due to HRR (0 or 1)

**Outcome measures (Study D — analytical):**
- `flight_size_b` — bytes per flight (computed from share sizes + cert chain)
- `rounds_needed_10seg` — rounds needed under 10-segment initial window
- `rounds_needed_3seg` — rounds needed under 3-segment initial window
- `latency_ms` — modeled latency for LAN/WAN/SAT profiles

**Predictors (in the analytical model):**
- `cert_chain_type` — ECDSA / ML-DSA-44 / ML-DSA-65 / ML-DSA-87
- `cert_count` — 1 or 2
- `initial_window_segments` — 10 or 3
- `rtt_ms` — round-trip time (1, 50, 150)
- `bandwidth_mbps` — 1000, 100, 20

**Covariates:**
- `round` — 1, 2, or 3 (for temporal drift in Study B)
- `run_id` — identifies each 3-second liboqs run in Study A

**Variables used for exclusion:**
- `success` — boolean; failed handshakes are excluded
- `warmup` — boolean; first 200 per run are excluded

### Measured variables — File upload

No files selected.

### Indices

**Derived variable 1: `total_cpu_us`**
```

total_cpu_us = client_cpu_us + server_cpu_us

```
The paper reports total handshake CPU cost as the sum of client-side and server-side thread-CPU time. This is the primary outcome for Study B.

**Derived variable 2: `median_diff_us` (hybrid − X25519)**
```

median_diff_us = median(total_cpu_us | group = X25519MLKEM768)
− median(total_cpu_us | group = X25519)

```
Bootstrap CI: percentile bootstrap, 4,000 resamples, seed 20261203.
Reported values:
- Median difference: **+72.39 µs**
- 95% CI: **[71.08, 73.83]** µs
- Probability of superiority (CLES): **0.711**

**Derived variable 3: `wire_overhead_b` (client and server)**
```

client_overhead_b = measured_client_flight_b − (MLKEM768_ek_b + X25519_pk_b)
server_overhead_b = measured_server_flight_b − (MLKEM768_ct_b + X25519_pk_b)

```
Reported values:
- Client overhead: **+1,176 B**
- Server overhead: **+1,087 B**

**Derived variable 4: `rounds_needed` (Study D)**
```

cw = initial_window_segments × MSS          # MSS = 1,448 B (paper)
total = 0
rounds = 0
while total < S:
total += cw
cw *= 2
rounds += 1

```
Where `S` = server flight size (bytes).
Reported values (ML-DSA-65, 2 certs):
- `S = 15,721 B` (computed)
- Under 10-segment window: **2 rounds**
- Under 3-segment window: **3 rounds**

**Derived variable 5: Mosca margin M (synthetic classes)**
```

M = X + Y − Z

```
Where:
- `X` = data confidentiality lifetime (years)
- `Y` = migration time (years)
- `Z` = CRQC arrival time (years)

Reported values (Table 2, paper):
- Class 1 (session tokens): M = -7.8 (Z=10), -12.8 (Z=15), -17.8 (Z=20)
- Class 2 (public web): M = -4.5, -9.5, -14.5
- Class 3 (corporate IP): M = +6.0, +1.0, -4.0
- Class 4 (health records): M = +25.0, +20.0, +15.0
- Class 5 (archived state): M = +48.0, +43.0, +38.0

### Indices — File upload

No files selected.

---

## Analysis Plan

### Statistical models

**QuantGuard uses descriptive statistics, bootstrap confidence intervals, and non-parametric tests. No regression models, ANOVA, or SEM are used.**

**Study A — ML-KEM primitives**
- Model: Descriptive only (mean per operation over several hundred thousand iterations per run).
- Reported: mean µs per operation (keygen, encaps, decaps) for ML-KEM-512/768/1024, with run-to-run range.
- No inference test (the claim is "all three ML-KEM operations together cost less than one X25519 scalar multiplication" — a descriptive comparison).

**Study B — Full handshake CPU (main)**
- Primary outcome: `total_cpu_us = client_cpu_us + server_cpu_us` (derived).
- Summary: median, 5th percentile, 95th percentile, 99th percentile, per-round medians.
- Between-group comparison: median difference between hybrid (X25519MLKEM768) and X25519.
- CI method: percentile bootstrap, 4,000 resamples, seed 20261203, 2.5/97.5 percentiles.
- Effect size: Mann-Whitney U, reported as probability of superiority (CLES = U / (n1 × n2)).
- No model with interactions, no subgroup analyses, no pairwise contrasts beyond hybrid vs. X25519 and ML-KEM vs. X25519.

**Study C — Negotiation scenarios**
- Model: Descriptive only.
- Reported per scenario: negotiated group, flight count (3 or 5), HRR presence.
- No inference test (negotiation is deterministic given group lists).

**Study D — Analytical model**
- Model: Deterministic computation (no statistical model).
- Wire-size: S = base + (cert chain) + overhead, computed from FIPS 203/204, RFC 7748/6928 sizes.
- Rounds needed: recursive doubling of congestion window (initial 10 or 3 segments, MSS = 1,448 B).
- Latency model: T = 2·RTT + extra_RTT·RTT + serialization delay, per network profile (LAN / WAN / SAT).

**Controls and assumption checks**
- **Positive control:** X25519 handshake is expected to be faster than hybrid; if not, the harness or environment is suspect.
- **Negative control:** pure ML-KEM-768 is expected to be cheaper than both X25519 and hybrid; this is checked.
- **Manipulation check:** negotiated group is verified post-handshake; if the negotiated group differs from the intended group, the handshake is logged and excluded.
- **Assumption tests:** none (non-parametric methods used; no normality assumption).

### Statistical models — File upload

No files selected.

### Transformations

**Minimal transformations are applied.**

**Categorical variables**
- `group` ∈ {X25519, mlkem768, X25519MLKEM768}: kept as strings, no dummy coding (no regression).
- `scenario` ∈ {A, B, C, D, E, F}: kept as labels.
- `cert_chain_type` ∈ {ECDSA, ML-DSA-44, ML-DSA-65, ML-DSA-87}: kept as labels.

**Continuous variables**
- `client_cpu_us`, `server_cpu_us`, `wall_us`: kept in µs (no centering, no scaling). Medians and percentiles are computed on the raw values.
- `total_cpu_us`: derived as `client_cpu_us + server_cpu_us` (no further transformation).
- `flight_size_b`: kept in bytes (no log transform).
- `latency_ms`: kept in ms.

**Derived variables (already described in Variables section)**
- `total_cpu_us` = client + server.
- `median_diff_us` = median(hybrid) − median(X25519).
- `wire_overhead_b` = measured flight − share size.
- `rounds_needed` = recursive doubling from initial window.
- `M` = X + Y − Z (Mosca margin).

**Filtering**
- Outliers are **not removed**. Medians and percentiles are robust to right-skew; the 99th percentile is reported to make the tail visible.
- Handshakes that fail (incomplete, unexpected negotiated group) are excluded at the source (not transformed).

### Inference criteria

**Significance threshold**
- **α = 0.05** for all inferential tests (two-sided).
- **Two-tailed** Mann-Whitney U test (alternative = "two-sided") for hybrid vs. X25519.

**Reported statistics**
- **Median difference** (µs), with 95% percentile bootstrap CI (4,000 resamples, seed 20261203).
- **Mann-Whitney U p-value** (for completeness; with n=30,000 per group, p is expected to be very small).
- **Probability of superiority (CLES)** = U / (n1 × n2), interpreted as the probability that a random hybrid handshake costs more than a random X25519 handshake.
- **Per-round medians** reported alongside pooled medians to make temporal drift visible.

**Multiple comparisons**
- Only **two** primary comparisons are tested (hybrid vs. X25519, ML-KEM vs. X25519).
- No formal correction is applied. The paper reports both comparisons and per-round medians so the reader can judge.
- Study C and Study D are descriptive; no multiple comparisons.

**Effect size interpretation**
- CLES is interpreted as an effect size: 0.5 = no difference, 0.71 = hybrid tends to be slower, 0.29 = hybrid tends to be faster.
- Reported CLES: **0.711** (hybrid vs. X25519).

**Decision criteria**
- **Confirmatory claim (hybrid adds CPU):** confirmed if median difference > 0 AND 95% bootstrap CI excludes 0.
- **Descriptive claim (negotiation behavior):** no inference; the negotiated group and flight count are deterministic.

### Data inclusion and exclusion

**Inclusion criteria**
- TLS 1.3 handshake completes successfully (both client and server finish).
- Negotiated group matches the configured group (for Study B).
- Handshake occurs after the 200-handshake warm-up window.

**Exclusion criteria**
- Failed handshakes (incomplete).
- Handshakes where the negotiated group differs from the configured group.
- Warm-up handshakes (first 200 per run).
- Session resumption handshakes (resumption disabled in config, so none expected).

**Outliers**
- **No outliers removed.** CPU distributions are right-skewed; medians and percentiles are reported instead of means.
- The 99th percentile is reported to make the tail visible.
- Violin plots in the paper are clipped at the 99th percentile for visualization only; the underlying statistics use the full data.

**Missing data**
- **No missing data** in the sense of participant non-response. Every handshake either completes or fails.
- Failed handshakes are excluded (not treated as missing).

**Study A**
- All iterations reported by liboqs `speed_kem` are used; no exclusion.

**Study C**
- Scenario F (no overlap) is a documented failure case, not a sample. It is reported as "no handshake possible" and excluded from flight-count statistics.

**Study D**
- No data exclusion (deterministic computation).

### Missing data

**There is no missing data in the conventional sense.**

- Every handshake either completes (and is recorded) or fails (and is excluded).
- There is no participant dropout, no non-response, no partial survey.
- Failed handshakes (if any) are documented in the raw logs and excluded from analysis.
- The paper reports the count of completed handshakes per group (30,000 each).
- No imputation is performed.

**If a future replication produces failed handshakes:**
- The failure count and reason will be reported.
- The failed handshakes will be excluded from the main analysis.
- A sensitivity analysis including failures will be reported if the failure rate exceeds 1%.

### Other planned analysis

**Exploratory analyses (reported but not pre-registered as confirmatory)**
- **Per-round medians** for each group (to make temporal drift visible).
- **99th percentile** for each group (tail behavior).
- **Mann-Whitney U** for ML-KEM-768 vs. X25519 (secondary comparison).
- **Wire overhead decomposition**: separating TLS record overhead from certificate chain bytes.

**Sensitivity checks**
- **Run-to-run variance** in Study A (reported as range across two 3-second runs).
- **Group-order rotation check** in Study B: per-round medians are compared across rounds to detect drift.

**Replication package**
- The full harness, raw data, analysis scripts, and processed results are archived at:
  - GitHub: https://github.com/gitdeeper16/QuantGuard
  - Zenodo: 10.5281/zenodo.24766430
  - Figshare: 10.6084/m9.figshare.35203780
- 53 validation tests confirm internal consistency of the reported numbers.

**Reproducibility confirmation**
- Re-running `analysis/analyze_study_b.py` reproduces `results.json` with **diff = 0.00** across all 9 medians (client, server, total × 3 groups).
- Bootstrap CI [71.08, 73.83] matches paper [71, 74].
- CLES 0.711 matches paper 0.71.

---

## Other

### Context and additional information

**QuantGuard is a measurement-driven research framework for post-quantum cryptographic transition, not a randomized experiment or a study of human subjects. This registration serves as a timestamped archival record of a completed working draft (v0.1.0, December 2026).**

**What this registration is**
- A **retrospective registration** of a completed research paper.
- A **timestamped record** of the measurements, figures, and reproducibility claims.
- A **persistent identifier** (OSF DOI) alongside Zenodo (10.5281/zenodo.24766430) and Figshare (10.6084/m9.figshare.35203780).

**What this registration is not**
- Not a preregistration (the analyses are already complete).
- Not a peer-reviewed publication.
- Not an independent replication (the measurements were conducted once, on a single VM).
- Not an operational deployment (no production system exists).

**Research context**
Classical public-key cryptography (RSA, ECC, finite-field DH) is broken by Shor's algorithm on a sufficiently large fault-tolerant quantum computer. The **harvest-now-decrypt-later (HNDL)** threat makes this urgent today: adversaries record encrypted traffic and decrypt it once a CRQC exists. **Hybrid key exchange** — combining a classical primitive (X25519) with a post-quantum KEM (ML-KEM-768) — is the deployed response, standardized as TLS group `X25519MLKEM768` in RFC 10024.

QuantGuard studies **what hybrid actually guarantees** (a minimum bound, not a sum), **what it costs** (CPU, bytes, flights — measured, not estimated), **how to deploy it safely** (crypto-agile architecture, negotiation behavior), and **when to migrate** (Mosca margin, data-class prioritization).

**Key methodological commitments**
1. **Evidentiary labels** on every table and figure: [M] measured, [A] analytical, [I] illustrative, [C] cited. A reader can tell what was done here from what was cited.
2. **Discrepancy register** (Appendix C): every departure from the supplied draft is documented, with the reason.
3. **Reproducibility**: raw data (2.2 MB, 38 files) and analysis scripts are archived. Re-running the analysis reproduces the reported medians with diff = 0.00.
4. **Validation**: 53 tests confirm internal consistency (Tables 4 and 5 of the paper).
5. **Non-claims**: no peer review, no independent replication, no network-level measurements, no ML-DSA authentication by measurement.

**Key findings (v0.1.0)**
1. **Corrected hybrid bound**: Adv_Hyb ≤ min{Adv_cl, Adv_pq} + Adv_KDF. The supplied draft's sum bound is vacuous when one component fails — the exact case the argument is about.
2. **Hybrid cost measured**: +72 µs median total CPU per handshake vs. X25519 (+12%), 95% bootstrap interval 71–74 µs.
3. **Wire overhead**: +1,176 B (client), +1,087 B (server) per flight.
4. **No extra round trip** with ECDSA leaf under 10-segment initial window.
5. **HelloRetryRequest penalty**: 5 flights instead of 3 (+1 RTT) when client offers hybrid and server supports only X25519.
6. **ML-DSA-65 two-cert chain**: 15.7 kB server flight — above the 14.5 kB initial window.
7. **15–28% latency penalty claim not reproduced** (was in supplied draft).
8. **Mosca margin ranking robust** for classes 4–5 (exposed for all Z in sweep) and 1–2 (never exposed); class 3 is Z-sensitive.

**Repository and artifacts**
- **GitHub**: https://github.com/gitdeeper16/QuantGuard
- **Zenodo DOI**: 10.5281/zenodo.24766430
- **Figshare DOI**: 10.6084/m9.figshare.35203780
- **License**: CC-BY-4.0
- **Contact**: Samir Baladi (gitdeeper@gmail.com), ORCID 0009-0003-8903-0029

**Reuse and citation**
If you use QuantGuard, please cite the paper and this registration. The BibTeX entry is in `AUTHORS.md`, and the CFF file is `CITATION.cff`.

**Acknowledgments**
The author thanks the open-source community behind OpenSSL, liboqs, and oqs-provider, whose tools made the measurements possible.

---

## Metadata

### Contributors

Samir Baladi

### Resource type

No resource type

### Description

QuantGuard is a measurement-driven research framework for assessing, monitoring, and protecting systems against quantum-computing threats, with a focus on the post-quantum transition of key establishment in TLS 1.3.

**What exists in v0.1.0:**
- Research paper (working draft): a corrected hybrid-security bound (min-combiner, Eq. 4), a reproducible measurement study of 30,000 TLS 1.3 handshakes per group, an analytical wire-size model, two case studies (Mosca margin + capacity planning), and 15 generated figures.
- 53 validation tests — all passing — covering Studies A–D.
- Reproducibility confirmed: re-running `analyze_study_b.py` reproduces `results.json` with diff = 0.00 across all 9 medians. Bootstrap CI [71.08, 73.83] matches paper [71, 74]. CLES 0.711 matches paper 0.71.

**What does not exist:**
- Peer review
- Independent replication
- Network-level latency measurements
- ML-DSA authentication by measurement

**Key findings:**
1. Corrected hybrid bound: Adv_Hyb ≤ min{Adv_cl, Adv_pq} + Adv_KDF
2. Hybrid cost measured: +72 µs median total CPU per handshake vs. X25519 (+12%)
3. Wire overhead: +1,176 B (client), +1,087 B (server)
4. No extra round trip with ECDSA leaf under 10-segment window
5. HelloRetryRequest penalty: 5 flights instead of 3 (+1 RTT)
6. ML-DSA-65 two-cert chain: 15.7 kB server flight (above 14.5 kB)
7. 15–28% latency penalty claim not reproduced
8. Mosca margin ranking robust for classes 4–5 and 1–2

**Repository:** https://github.com/gitdeeper16/QuantGuard
**Zenodo DOI:** 10.5281/zenodo.24766430
**Figshare DOI:** 10.6084/m9.figshare.35203780
**License:** CC-BY-4.0

### Registration Type

OSF Preregistration (retrospective)

### Registry

OSF Registries

### Date Created

Dec 3, 2026, 9:22 AM

### Date registered

Dec 3, 2026, 9:22 AM

### Subjects

- Engineering
- Software Engineering
- Physics
- Computer Sciences
- Quantum Physics
- Computer Engineering
- Physical Sciences and Mathematics
- Digital Communications and Networking

### Tags

- crypto-agility
- Cryptographic Bill of Materials
- Handshake Overhead
- Harvest Now Decrypt Later
- HKDF
- hybrid key exchange
- IND-CCA2 Security
- measurement study
- ML-KEM
- Module-LWE
- Mosca margin
- Network Latency / RTT
- NIST FIPS 203 / 204 / 205
- NIST IR 8547
- post-quantum cryptography
- quantum-safe transition
- reproducibility
- TLS 1.3
- X25519

### Affiliated Institutions

No affiliated institutions

### Funder Names

No information

### Language

No language

### License

CC-By Attribution 4.0 International

### Registration DOI

10.17605/OSF.IO/W4S7Y

---

## Citations

### APA

Baladi, S. (2026, December 3). QuantGuard: A Measurement-Driven Research Framework for Post-Quantum Cryptographic Transition. OSF. https://doi.org/10.17605/OSF.IO/W4S7Y

### MLA

Baladi, Samir. "QuantGuard: A Measurement-Driven Research Framework for Post-Quantum Cryptographic Transition." OSF, 3 Dec. 2026. Web.

### Chicago

Baladi, Samir. 2026. "QuantGuard: A Measurement-Driven Research Framework for Post-Quantum Cryptographic Transition." OSF. December 3. doi:10.17605/OSF.IO/W4S7Y.

### BibTeX

```bibtex
@misc{baladi2026quantguard_osf,
  author       = {Baladi, Samir},
  title        = {{QuantGuard: A Measurement-Driven Research Framework for Post-Quantum Cryptographic Transition}},
  year         = {2026},
  month        = dec,
  day          = {3},
  publisher    = {OSF},
  doi          = {10.17605/OSF.IO/W4S7Y},
  url          = {https://doi.org/10.17605/OSF.IO/W4S7Y},
  note         = {OSF Preregistration (retrospective)}
}
```

---

Source: Center for Open Science · OSF Registries
Retrieved: 2026-12-03
