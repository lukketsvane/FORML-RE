import numpy as np
from tw import *
# ---------- E7: the ledger residual test against planted ingression ----------
strata = np.round(pref).astype(int); NONE = np.zeros(NT, int)
TOOLS = {"stamp": (mu_stamp, cost_stamp), "stitch": (mu_stitch, cost_stitch)}
def fit_tilt(counts, logbase, feat, groups, iters=60):
    g, G = 0.0, groups.max() + 1; Ns = np.bincount(groups, weights=counts, minlength=G); S1 = (counts * feat).sum()
    for _ in range(iters):
        lw = logbase - g * feat; w = np.exp(lw - lw.max())
        Zs = np.bincount(groups, weights=w, minlength=G); Zs = np.where(Zs > 0, Zs, 1)
        m1 = np.bincount(groups, weights=w * feat, minlength=G) / Zs; m2 = np.bincount(groups, weights=w * feat ** 2, minlength=G) / Zs
        grad = -S1 + (Ns * m1).sum(); hess = -(Ns * (m2 - m1 ** 2)).sum()
        if hess > -1e-12: break
        step = grad / hess; g -= step
        if abs(step) < 1e-10: break
    return g
def loglik(counts, logbase, feat, g, groups):
    lw = logbase - g * feat; out = (counts * lw).sum()
    for s in np.unique(groups[counts > 0]):
        m = groups == s; mx = lw[m].max(); out -= counts[m].sum() * (mx + np.log(np.exp(lw[m] - mx).sum()))
    return out
CRIT = 2.705543                         # one-sided test at alpha 0.05 (chi-square 1 df, 0.90 quantile)
def test(counts, logbase, groups):
    g = fit_tilt(counts, logbase, K.astype(float), groups)
    if g <= 0: return g, False
    LR = 2 * (loglik(counts, logbase, K.astype(float), g, groups) - loglik(counts, logbase, K.astype(float), 0.0, groups))
    return g, LR > CRIT
def one_rep(gamma, N, sig, g):
    out = {}
    for tool, (mu, cost) in TOOLS.items():
        P = gibbs(mu, Phi(cost)) * np.exp(-gamma * K); P /= P.sum(); n = g.multinomial(N, P).astype(float)
        ac, aL, aS = (np.array([A_COST, A_L, A_SYM]) * np.exp(sig * g.normal(size=3)))
        lb_full = np.log(mu) - (ac * cost + aL * lamL - aS * pref)
        lb_nosym = np.log(mu) - (ac * cost + aL * lamL)
        out[tool] = dict(naive=test(n, np.zeros(NT), NONE), ledger=test(n, lb_full, NONE), strata=test(n, lb_nosym, strata))
    out["two_tool"] = (out["stamp"]["strata"][1] and out["stitch"]["strata"][1])
    return out
def rate(reps, key, tool="stamp"):
    return float(np.mean([r[tool][key][1] for r in reps])) if key != "two_tool" else float(np.mean([r["two_tool"] for r in reps]))
