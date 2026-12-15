"""E12: robustness of the decisive test. The registered rule (amended, section 7.3) run in tile worlds whose true
selection strength and agent weights differ from the defaults: beta x care for symmetry, and motor-cost weight x
legibility weight. 100 studies per state and cell, 8,000 forms per tool, measurement error 0.1 on the weights."""
import json, numpy as np
from tw import *
import ledger
from e9_dryrun import fit_se, Z90, Z95, BOUND
strata = ledger.strata; Kf = K.astype(float)

def study(gamma, beta, ac0, aL0, aS0, N, sig, g):
    out = {}
    for tool in ("stamp", "stitch"):
        P = gibbs(MU[tool], Phi(COST[tool], ac0, aL0, aS0), beta) * np.exp(-gamma * K); P /= P.sum()
        n = g.multinomial(N, P).astype(float)
        ac, aL = np.array([ac0, aL0]) * np.exp(sig * g.normal(size=2))
        with np.errstate(divide="ignore"):
            lb = np.log(MU[tool]) - beta * (ac * COST[tool] + aL * lamL)
        out[tool] = fit_se(n, lb, strata)
    (g1, s1), (g2, s2) = out["stamp"], out["stitch"]
    rej1, rej2 = g1 - Z90 * s1 > 0, g2 - Z90 * s2 > 0
    agree = abs(g1 - g2) < Z95 * np.hypot(s1, s2)
    wp = np.array([1 / s1 ** 2, 1 / s2 ** 2]); gp = (wp @ [g1, g2]) / wp.sum(); sp = 1 / np.sqrt(wp.sum())
    equiv = (gp - Z90 * sp > -BOUND) and (gp + Z90 * sp < BOUND)
    if rej1 and rej2 and agree: return 1
    if equiv: return 2
    if abs(g1) > Z90 * s1 or abs(g2) > Z90 * s2: return 3
    return 4

def cell(beta, ac, aL, aS, reps=100, N=8000, sig=0.1, seed=0):
    g = np.random.default_rng(seed)
    o0 = np.array([study(0.0, beta, ac, aL, aS, N, sig, g) for _ in range(reps)])
    o1 = np.array([study(0.1, beta, ac, aL, aS, N, sig, g) for _ in range(reps)])
    return dict(null_eq=float((o0 == 2).mean()), null_claim=float((o0 == 1).mean()), null_o3=float((o0 == 3).mean()),
                g_found=float((o1 == 1).mean()), g_closed=float((o1 == 2).mean()))

if __name__ == "__main__":
    BETAS = [0.25, 0.5, 1, 2, 4, 8]; CARE = [0.1, 0.2, 0.4, 0.8, 1.6, 3.2]
    ACOST = [0.075, 0.15, 0.3, 0.6, 1.2, 2.4]; AL = [0.5, 1, 2, 4, 8, 16]
    RES = {"A": {}, "B": {}}
    k = 0
    for b in BETAS:
        for a in CARE:
            RES["A"][f"{b}_{a}"] = cell(b, A_COST, A_L, a, seed=k); k += 1
        print("A", b, flush=True)
    for c in ACOST:
        for l in AL:
            RES["B"][f"{c}_{l}"] = cell(1.0, c, l, A_SYM, seed=k); k += 1
        print("B", c, flush=True)
    RES["grid"] = dict(BETAS=BETAS, CARE=CARE, ACOST=ACOST, AL=AL)
    json.dump(RES, open("e12.json", "w"), indent=1)
