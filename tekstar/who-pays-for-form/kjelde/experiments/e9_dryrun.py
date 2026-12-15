"""E9: a dry run of the decisive test (section 7.3) in the tile world. For four true states, 200 replicate studies
each; each study fits the strata ledger per tool, and the registered decision rule assigns one of the four outcomes."""
import json, numpy as np
from tw import *
import ledger

strata = ledger.strata; Kf = K.astype(float)
def fit_se(counts, logbase, groups):
    g = ledger.fit_tilt(counts, logbase, Kf, groups)
    lw = logbase - g * Kf; w = np.exp(lw - lw.max()); G = groups.max() + 1
    Ns = np.bincount(groups, weights=counts, minlength=G)
    Zs = np.bincount(groups, weights=w, minlength=G); Zs = np.where(Zs > 0, Zs, 1)
    m1 = np.bincount(groups, weights=w * Kf, minlength=G) / Zs; m2 = np.bincount(groups, weights=w * Kf ** 2, minlength=G) / Zs
    info = (Ns * (m2 - m1 ** 2)).sum()
    return g, 1 / np.sqrt(info)

def mu_stamp_biased(weights):
    mu = np.zeros(NT); wsum = sum(weights.values())
    for p in prog:
        mu[p["fix"]] += weights.get(p["name"], 1.0) / wsum * 0.5 ** p["o"]
    return mu / mu.sum()
W_BIAS = {p["name"]: 1.0 for p in prog}; W_BIAS["mirror_v"] = 3.0; W_BIAS["mirror_hv"] = 3.0
STATES = {
    "none":    dict(label="no ingression", gamma=0.0, bias=False),
    "g05":     dict(label="ingression, γ = 0.05", gamma=0.05, bias=False),
    "g10":     dict(label="ingression, γ = 0.1", gamma=0.1, bias=False),
    "misdecl": dict(label="no ingression; stamp grammar mis-declared", gamma=0.0, bias=True),
}
Z90, Z95 = 1.6449, 1.96; BOUND = 0.05

def study(state, N, sig, g):
    st = STATES[state]; out = {}
    for tool in ("stamp", "stitch"):
        mu_true = mu_stamp_biased(W_BIAS) if (tool == "stamp" and st["bias"]) else MU[tool]
        P = gibbs(mu_true, Phi(COST[tool])) * np.exp(-st["gamma"] * K); P /= P.sum()
        n = g.multinomial(N, P).astype(float)
        ac, aL, aS = np.array([A_COST, A_L, A_SYM]) * np.exp(sig * g.normal(size=3))
        lb = np.log(MU[tool]) - (ac * COST[tool] + aL * lamL)          # declared grammar, measured weights
        out[tool] = fit_se(n, lb, strata)
    (g1, s1), (g2, s2) = out["stamp"], out["stitch"]
    rej1, rej2 = g1 - Z90 * s1 > 0, g2 - Z90 * s2 > 0                    # one-sided 5 %
    agree = abs(g1 - g2) < Z95 * np.hypot(s1, s2)
    wp = np.array([1 / s1 ** 2, 1 / s2 ** 2]); gp = (wp @ [g1, g2]) / wp.sum(); sp = 1 / np.sqrt(wp.sum())
    equiv = (gp - Z90 * sp > -BOUND) and (gp + Z90 * sp < BOUND)
    if rej1 and rej2 and agree: o = 1
    elif equiv: o = 2
    elif rej1 or rej2: o = 3
    else: o = 4
    # amended rule 3: a residual of either sign in one tool (two-sided 90 % interval excludes zero), or disagreement
    two1, two2 = abs(g1) > Z90 * s1, abs(g2) > Z90 * s2
    if rej1 and rej2 and agree: oa = 1
    elif equiv: oa = 2
    elif two1 or two2: oa = 3
    else: oa = 4
    return dict(g=(g1, g2), s=(s1, s2), pooled=(gp, sp), outcome=o, outcome_amended=oa)

if __name__ == "__main__":
    RES = {}; ALL = {}
    for N in (8000, 2000):
        gR = np.random.default_rng(9000 + N)
        for state in STATES:
            reps = [study(state, N, 0.1, gR) for _ in range(200)]
            oc = np.bincount([r["outcome"] for r in reps], minlength=5)[1:] / len(reps)
            oca = np.bincount([r["outcome_amended"] for r in reps], minlength=5)[1:] / len(reps)
            RES[f"N{N}_{state}"] = dict(outcome_shares={str(i + 1): round(float(v), 3) for i, v in enumerate(oc)},
                                        outcome_shares_amended={str(i + 1): round(float(v), 3) for i, v in enumerate(oca)},
                                        mean_gamma_stamp=round(float(np.mean([r["g"][0] for r in reps])), 4),
                                        mean_gamma_stitch=round(float(np.mean([r["g"][1] for r in reps])), 4),
                                        mean_halfwidth90=round(float(np.mean([Z90 * r["s"][1] for r in reps])), 4))
            ALL[f"N{N}_{state}"] = reps
    np.save("e9_all.npy", np.array(ALL, dtype=object), allow_pickle=True)
    json.dump(RES, open("e9.json", "w"), indent=1)
    print(json.dumps(RES, indent=1))
