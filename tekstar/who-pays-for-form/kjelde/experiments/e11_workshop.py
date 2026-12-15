"""E11: the decisive test as a film. A workshop of N makers copies neighbours' bands and remakes them with the
current tool, by Metropolis-Hastings with proposals drawn from the tool's grammar and acceptance by the landscape
and the agents (and a planted tilt exp(-gamma K) where ingression is planted). Stamp tool for the first half,
stitch tool for the second. Mean K per generation is compared with the exact ledger prediction for each tool, and
the ledger residual gamma-hat is estimated in windows of generations."""
import json, numpy as np
from tw import *
from ledger import fit_tilt

N, T, SW, WIN, RUNS = 32, 240, 120, 6, 40
CDF = {t: np.cumsum(MU[t]) / MU[t].sum() for t in MU}
PHI = {t: Phi(COST[t]) for t in MU}
LOGB = {}
with np.errstate(divide="ignore"):
    for t in MU: LOGB[t] = np.log(MU[t]) - PHI[t]
Kf = K.astype(float)

def predicted(tool, gamma):
    P = gibbs(MU[tool], PHI[tool]) * np.exp(-gamma * K); P /= P.sum(); return float((P * K).sum())

def run(gamma=0.0, p_remake=0.5, p_copy=0.5, seed=0, beta=1.0):
    g = np.random.default_rng(seed)
    x = np.zeros(N, np.int64); hist = [x.copy()]
    for t in range(1, T + 1):
        tool = "stamp" if t <= SW else "stitch"
        j = (np.arange(N) + g.choice([-1, 1], N)) % N
        x = np.where(g.random(N) < p_copy, x[j], x)
        y = np.searchsorted(CDF[tool], g.random(N)).clip(0, NT - 1)
        lw = -beta * (PHI[tool][y] - PHI[tool][x]) - gamma * (Kf[y] - Kf[x])
        acc = (g.random(N) < p_remake) & (np.log(g.random(N)) < lw)
        x = np.where(acc, y, x); hist.append(x.copy())
    return np.array(hist)

def window_gamma(H):
    """H: runs x (T+1) x N. Pooled full-ledger estimate of gamma in windows of WIN generations, with the
    current tool's terms; standard error by run-level jackknife."""
    out = []
    for w0 in range(1, T + 1, WIN):
        tool = "stamp" if w0 <= SW else "stitch"
        sl = H[:, w0:w0 + WIN, :]
        est = []
        tot = np.bincount(sl.ravel(), minlength=NT).astype(float)
        gall = fit_tilt(tot, LOGB[tool], Kf, np.zeros(NT, int))
        for r in range(0, H.shape[0], 4):                 # grouped jackknife over 10 groups of 4 runs
            c = tot - np.bincount(sl[r:r + 4].ravel(), minlength=NT)
            est.append(fit_tilt(c, LOGB[tool], Kf, np.zeros(NT, int)))
        est = np.array(est); G = len(est)
        se = np.sqrt((G - 1) / G * ((est - est.mean()) ** 2).sum())
        out.append((w0 + WIN / 2 - 0.5, gall, se))
    return np.array(out)

if __name__ == "__main__":
    COND = {"lively": dict(gamma=0.0, p_remake=0.5), "tradition": dict(gamma=0.0, p_remake=0.1),
            "ingression": dict(gamma=0.2, p_remake=0.5)}
    RES, SAVE = {}, {}
    for name, kw in COND.items():
        H = np.array([run(seed=1000 + r, **kw) for r in range(RUNS)])
        mk = Kf[H].mean(axis=(0, 2))
        wg = window_gamma(H)
        ps, pt = predicted("stamp", kw["gamma"]), predicted("stitch", kw["gamma"])
        half = ps + 0.5 * (pt - ps)
        lag = int(np.argmax(mk[SW:] >= half))
        eq_s = wg[(wg[:, 0] > SW - 40) & (wg[:, 0] < SW)]; eq_t = wg[wg[:, 0] > T - 40]
        post = wg[(wg[:, 0] > SW) & (wg[:, 0] < SW + 60)]
        RES[name] = dict(pred_stamp=round(ps, 3), pred_stitch=round(pt, 3),
                         meanK_stamp_end=round(float(mk[SW - 30:SW].mean()), 3), meanK_stitch_end=round(float(mk[-30:].mean()), 3),
                         lag_half=lag, gamma_stamp_eq=round(float(eq_s[:, 1].mean()), 3), gamma_stitch_eq=round(float(eq_t[:, 1].mean()), 3),
                         gamma_post_max=round(float(post[:, 1].max()), 3), gamma_post_first=round(float(post[0, 1]), 3),
                         windows_post_sig=int(((post[:, 1] - 2 * post[:, 2]) > 0).sum()))
        SAVE[name + "_mk"] = mk; SAVE[name + "_wg"] = wg; SAVE[name + "_ex"] = H[0]
        print(name, RES[name], flush=True)
    np.savez("e11.npz", **SAVE)
    json.dump(RES, open("e11.json", "w"), indent=1)
