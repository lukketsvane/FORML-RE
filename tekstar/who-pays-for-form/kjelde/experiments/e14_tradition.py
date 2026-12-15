"""E14: tradition as a payer. The workshop of E11, with each band's provenance tracked (made with the stamp tool or
the stitch tool, as tool marks would show). After the swap the residual is estimated three ways in windows of six
generations: against the stitch tool's ledger (as in E11); against a ledger that books tradition, a mixture of the
two tools' ledgers weighted by the measured share of old-tool bands; and on new-tool bands alone."""
import json, numpy as np
from tw import *
from ledger import fit_tilt
from e11_workshop import N, T, SW, WIN, CDF, PHI, LOGB, Kf

def run(gamma=0.0, p_remake=0.5, p_copy=0.5, seed=0):
    g = np.random.default_rng(seed)
    x = np.zeros(N, np.int64); old = np.zeros(N, bool); H, O = [x.copy()], [old.copy()]
    for t in range(1, T + 1):
        tool = "stamp" if t <= SW else "stitch"
        if t == SW + 1: old[:] = True
        j = (np.arange(N) + g.choice([-1, 1], N)) % N
        cp = g.random(N) < p_copy
        x = np.where(cp, x[j], x); old = np.where(cp, old[j], old)
        y = np.searchsorted(CDF[tool], g.random(N)).clip(0, NT - 1)
        lw = -(PHI[tool][y] - PHI[tool][x]) - gamma * (Kf[y] - Kf[x])
        acc = (g.random(N) < p_remake) & (np.log(g.random(N)) < lw)
        x = np.where(acc, y, x); old = np.where(acc, False, old)
        H.append(x.copy()); O.append(old.copy())
    return np.array(H), np.array(O)

LP = {t: np.exp(LOGB[t] - np.nanmax(LOGB[t][np.isfinite(LOGB[t])])) for t in LOGB}
LP = {t: np.where(np.isfinite(LOGB[t]), LP[t], 0.0) for t in LP}
LP = {t: LP[t] / LP[t].sum() for t in LP}
ZERO = np.zeros(NT, int)
from scipy.optimize import minimize_scalar
def fit_mix(c, w):
    """gamma for a corpus that is a mixture of the two tools' tilted ledgers, weight w on the old tool."""
    def nll(gm):
        a = LP["stamp"] * np.exp(-gm * Kf); b = LP["stitch"] * np.exp(-gm * Kf)
        q = w * a / a.sum() + (1 - w) * b / b.sum()
        m = c > 0
        return -(c[m] * np.log(q[m])).sum()
    return minimize_scalar(nll, bounds=(-1, 1.5), method="bounded", options=dict(xatol=1e-6)).x

def windows(Hs, Os):
    out = []
    for w0 in range(SW + 1, T + 1, WIN):
        sl = Hs[:, w0:w0 + WIN, :].ravel(); ol = Os[:, w0:w0 + WIN, :].ravel()
        c_all = np.bincount(sl, minlength=NT).astype(float)
        c_new = np.bincount(sl[~ol], minlength=NT).astype(float)
        w = ol.mean()
        with np.errstate(divide="ignore"):
            lmix = np.log(w * LP["stamp"] + (1 - w) * LP["stitch"])
        g_naive = fit_tilt(c_all, LOGB["stitch"], Kf, ZERO)
        g_mix = fit_mix(c_all, w)
        g_new = fit_tilt(c_new, LOGB["stitch"], Kf, ZERO) if c_new.sum() > 200 else np.nan
        out.append((w0 + WIN / 2 - 0.5 - SW, w, g_naive, g_mix, g_new))
    return np.array(out)

if __name__ == "__main__":
    RES, SAVE = {}, {}
    for name, kw in (("lively", dict(p_remake=0.5)), ("tradition", dict(p_remake=0.1)), ("ingression", dict(p_remake=0.5, gamma=0.2))):
        runs = [run(seed=1000 + r, **kw) for r in range(40)]
        Hs = np.array([r[0] for r in runs]); Os = np.array([r[1] for r in runs])
        W_ = windows(Hs, Os); SAVE[name] = W_; SAVE[name + '_H0'] = Hs[0]; SAVE[name + '_O0'] = Os[0]
        SAVE[name + '_old'] = Os[:, SW:, :].mean(axis=(0, 2))
        first = W_[:10]
        RES[name] = dict(old_share_first=round(float(W_[0, 1]), 3), old_share_w5=round(float(W_[4, 1]), 3),
                         naive_first=round(float(W_[0, 2]), 3), mix_first=round(float(W_[0, 3]), 3), new_first=round(float(W_[0, 4]), 3),
                         naive_mean10=round(float(first[:, 2].mean()), 3), mix_mean10=round(float(first[:, 3].mean()), 3),
                         new_mean10=round(float(np.nanmean(first[:, 4])), 3),
                         mix_maxabs10=round(float(np.abs(first[:, 3] - (0.2 if name == "ingression" else 0)).max()), 3),
                         late_mix=round(float(W_[-5:, 3].mean()), 3))
        print(name, RES[name], flush=True)
    np.savez("e14.npz", **SAVE); json.dump(RES, open("e14.json", "w"), indent=1)
