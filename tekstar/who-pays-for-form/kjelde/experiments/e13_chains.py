"""E13: forms made in chains are not independent. Each tool's corpus of 8,000 forms comes from M chains of makers;
in each step a maker keeps the band it has (a copy) or, with probability p, proposes a new band from the tool's
grammar, accepted by the landscape and agents (Metropolis-Hastings, started from the exact distribution, so every
chain is stationary). The registered rule (amended, section 7.3) is applied with the naive standard errors, which
assume independent forms, and with standard errors from a jackknife over chains."""
import json, numpy as np
from scipy import stats
from tw import *
import ledger
from e9_dryrun import fit_se, Z90, Z95, BOUND
strata = ledger.strata; Kf = K.astype(float)
CDF = {t: np.cumsum(MU[t]) / MU[t].sum() for t in MU}
PHI = {t: Phi(COST[t]) for t in MU}

def target(tool, gamma):
    P = gibbs(MU[tool], PHI[tool]) * np.exp(-gamma * K); return P / P.sum()

def chains(tool, gamma, M, n, p, g):
    P = target(tool, gamma); cP = np.cumsum(P)
    x = np.searchsorted(cP, g.random(M)).clip(0, NT - 1)
    out = np.empty((M, n), np.int64)
    for t in range(n):
        y = np.searchsorted(CDF[tool], g.random(M)).clip(0, NT - 1)
        lw = -(PHI[tool][y] - PHI[tool][x]) - gamma * (Kf[y] - Kf[x])
        acc = (g.random(M) < p) & (np.log(g.random(M)) < lw)
        x = np.where(acc, y, x); out[:, t] = x
    return out

def fit_tool(F, tool, sig, g, G=20):
    ac, aL = np.array([A_COST, A_L]) * np.exp(sig * g.normal(size=2))
    lb = np.log(MU[tool]) - (ac * COST[tool] + aL * lamL)
    tot = np.bincount(F.ravel(), minlength=NT).astype(float)
    gh, s_naive = fit_se(tot, lb, strata)
    M = F.shape[0]; G = min(G, M); grp = np.arange(M) % G
    est = []
    for k in range(G):
        c = tot - np.bincount(F[grp == k].ravel(), minlength=NT)
        est.append(fit_se(c, lb, strata)[0])
    est = np.array(est); s_jk = np.sqrt((G - 1) / G * ((est - est.mean()) ** 2).sum())
    return gh, s_naive, s_jk, G

def decide(g1, s1, g2, s2, z1, z2):
    rej1, rej2 = g1 - z1 * s1 > 0, g2 - z1 * s2 > 0
    agree = abs(g1 - g2) < z2 * np.hypot(s1, s2)
    wp = np.array([1 / s1 ** 2, 1 / s2 ** 2]); gp = (wp @ [g1, g2]) / wp.sum(); sp = 1 / np.sqrt(wp.sum())
    equiv = (gp - z1 * sp > -BOUND) and (gp + z1 * sp < BOUND)
    if rej1 and rej2 and agree: return 1
    if equiv: return 2
    if abs(g1) > z1 * s1 or abs(g2) > z1 * s2: return 3
    return 4

def study(gamma, M, p, g, N=8000, sig=0.1):
    n = N // M; r = {}
    for tool in ("stamp", "stitch"):
        r[tool] = fit_tool(chains(tool, gamma, M, n, p, g), tool, sig, g)
    (g1, n1, j1, G), (g2, n2, j2, _) = r["stamp"], r["stitch"]
    df = G - 1
    o_naive = decide(g1, n1, g2, n2, Z90, Z95)
    o_jk = decide(g1, j1, g2, j2, stats.t.ppf(0.95, df), stats.t.ppf(0.975, df))
    return dict(o_naive=o_naive, o_jk=o_jk, deff=((j1 / n1) ** 2 + (j2 / n2) ** 2) / 2, g=(g1, g2))

if __name__ == "__main__":
    MS = [10, 20, 40, 80, 200, 8000]; PS = [0.5, 0.1]; REPS = 200
    RES = {}
    k = 0
    for p in PS:
        for M in MS:
            for gamma in (0.0, 0.1):
                gR = np.random.default_rng(13000 + k); k += 1
                rs = [study(gamma, M, p, gR) for _ in range(REPS)]
                on = np.bincount([x["o_naive"] for x in rs], minlength=5)[1:] / REPS
                oj = np.bincount([x["o_jk"] for x in rs], minlength=5)[1:] / REPS
                RES[f"p{p}_M{M}_g{gamma}"] = dict(naive=[round(float(v), 3) for v in on], jackknife=[round(float(v), 3) for v in oj],
                                                  deff=round(float(np.median([x["deff"] for x in rs])), 2),
                                                  sd_gamma_stamp=round(float(np.std([x["g"][0] for x in rs])), 4))
                print(p, M, gamma, RES[f"p{p}_M{M}_g{gamma}"], flush=True)
    json.dump(RES, open("e13.json", "w"), indent=1)
