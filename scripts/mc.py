"""Illustrative Monte Carlo [I] and bootstrap. The populations are synthetic draws from stated priors; nothing here is scan data."""
import json, sys, numpy as np
sys.path.insert(0, "/home/claude/cc")
from chronocert.sectors import SECTORS
SEED = 20261205; NBOOT = 4000
ZG = np.arange(5.0, 15.01, 0.25)
SIG_Y, SIG_X = 0.35, 0.40
CHAIN_T = np.array([3.0, 5.0, 10.0]); CHAIN_P = np.array([0.15, 0.60, 0.25])   # weakest-link years [I]
def population(sec, n, rng):
    s = SECTORS[sec]
    y = s.y_data * np.exp(rng.normal(0, SIG_Y, n)); x = s.x_mig * np.exp(rng.normal(0, SIG_X, n))
    t = rng.choice(CHAIN_T, n, p=CHAIN_P)
    return y, x, t
def rates(y, x, t, z):
    h = (y + x) > z; i = (t + x) > z
    return h.mean(), i.mean(), (h | i).mean()
def curves(n, seed):
    rng = np.random.default_rng(seed); out = {}
    for sec in SECTORS:
        y, x, t = population(sec, n, rng)
        out[sec] = np.array([rates(y, x, t, z) for z in ZG])
    return out
res = {"seed": SEED, "nboot": NBOOT, "z_grid": ZG.tolist(), "priors": {"sigma_y_log": SIG_Y, "sigma_x_log": SIG_X, "chain_T_years": CHAIN_T.tolist(), "chain_T_prob": CHAIN_P.tolist()}}
# 1. deterministic baseline table (profile values)
det = {}
for z in range(5, 16):
    det[str(z)] = sorted([n for n, s in SECTORS.items() if s.y_data + s.x_mig > z])
res["deterministic_hndl_exposed"] = det
# 2. curves (mean over 10 seeds, n=10,000 per sector)
N = 10000; seeds = list(range(1, 11)); allc = [curves(N, SEED + k) for k in seeds]
res["curves_mean"] = {sec: np.mean([c[sec] for c in allc], axis=0).tolist() for sec in SECTORS}   # columns: hndl, identity(chain), any
# 3. bootstrap CI at Z = 8 for one population, 4000 resamples
iz = int(np.where(np.isclose(ZG, 8.0))[0][0]); rng = np.random.default_rng(SEED); boot = {}
for sec in SECTORS:
    y, x, t = population(sec, N, np.random.default_rng(SEED + 1))
    e = ((y + x) > 8) | ((t + x) > 8); idx = rng.integers(0, N, (NBOOT, N)); b = e[idx].mean(axis=1) * 100
    boot[sec] = {"rate": float(e.mean() * 100), "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5))}
res["bootstrap_z8_n10000"] = boot
# 4. seed stability: rate at Z=8 per sector per seed
per = {sec: [float(c[sec][iz, 2] * 100) for c in allc] for sec in SECTORS}
res["seed_rates_z8"] = per
# ranking by area under the 'any' curve over Z in [5,15]; agreement across seeds
area = [{sec: float(np.trapezoid(c[sec][:, 2], ZG)) for sec in SECTORS} for c in allc]
rank = [tuple(sorted(a, key=lambda s: -a[s])) for a in area]
res["rank_per_seed"] = [list(r) for r in rank]; res["rank_identical_across_seeds"] = len(set(rank)) == 1
# 5. CI width versus sample size (single sector with a rate near the sensitive region), 4000 resamples
cw = {}
for n in (300, 1000, 1667, 5000, 10000, 20000):
    sec = "financial"; y, x, t = population(sec, n, np.random.default_rng(SEED + 7)); e = ((y + x) > 13.0)  # z = 13 puts the rate near 50%
    idx = np.random.default_rng(SEED).integers(0, n, (NBOOT, n)); b = e[idx].mean(axis=1) * 100
    cw[str(n)] = {"rate": float(e.mean() * 100), "width_pp": float(np.percentile(b, 97.5) - np.percentile(b, 2.5)), "binomial_width_pp": float(2 * 1.96 * 100 * np.sqrt(e.mean() * (1 - e.mean()) / n))}
res["ci_width_vs_n"] = cw
res["n_for_2pp_at_p05"] = int(np.ceil((2 * 1.96 * 0.5 / 0.02) ** 2))
# 6. healthcare vs e-commerce difference, bootstrap p
yh, xh, th = population("healthcare", N, np.random.default_rng(SEED + 1)); ye, xe, te = population("e-commerce", N, np.random.default_rng(SEED + 1))
eh = ((yh + xh) > 8) | ((th + xh) > 8); ee = ((ye + xe) > 8) | ((te + xe) > 8)
rr = np.random.default_rng(SEED); d = [eh[rr.integers(0, N, N)].mean() - ee[rr.integers(0, N, N)].mean() for _ in range(NBOOT)]
res["healthcare_minus_ecommerce_pp"] = {"diff": float((eh.mean() - ee.mean()) * 100), "lo": float(np.percentile(d, 2.5) * 100), "hi": float(np.percentile(d, 97.5) * 100), "p_lt": 1.0 / NBOOT}
json.dump(res, open("/home/claude/cc/out/mc.json", "w"), indent=1)
print(json.dumps({k: res[k] for k in ("deterministic_hndl_exposed", "bootstrap_z8_n10000", "rank_identical_across_seeds", "ci_width_vs_n", "n_for_2pp_at_p05", "healthcare_minus_ecommerce_pp")}, indent=1)); print(per)
