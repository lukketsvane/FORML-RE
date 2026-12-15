"""Fliseverda og rekneskapsprøva frå «Who pays for form?» (5.1 og 5.8), utan teiknekode.
Modellen er kopiert frå experiments/tw.py og prøva frå experiments/ledger.py i kjeldepakka til artikkelen."""
import numpy as np

H, W = 3, 4; NC = H * W; NT = 1 << NC
bits = ((np.arange(NT)[:, None] >> np.arange(NC)) & 1).astype(np.int8)
nfill = bits.sum(1); rho = nfill / NC
rr, cc = np.meshgrid(np.arange(H), np.arange(W), indexing="ij")
maps = []
for fr in (0, 1):
    for sg in (1, -1):
        for t in range(W):
            r2 = (H - 1 - rr) if fr else rr
            maps.append(dict(fr=fr, sg=sg, t=t, perm=(r2 * W + (sg * cc + t) % W).ravel()))
inv = np.stack([(bits[:, m["perm"]] == bits).all(1) for m in maps], axis=1)
def mi(fr, sg, t): return next(i for i, m in enumerate(maps) if (m["fr"], m["sg"], m["t"]) == (fr, sg, t))

def orbit_labels(perms):
    par = list(range(NC))
    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for p in perms:
        for i in range(NC):
            a, b = f(i), f(int(p[i]))
            if a != b: par[a] = b
    roots = [f(i) for i in range(NC)]
    lab = {r: k for k, r in enumerate(sorted(set(roots)))}
    return np.array([lab[r] for r in roots])

K = np.array([orbit_labels([maps[m]["perm"] for m in np.flatnonzero(inv[x])]).max() + 1 for x in range(NT)])
pref = np.log2(inv.sum(1))
programs = {"free": [], "mirror_h": [mi(1, 1, 0)], "mirror_v": [mi(0, -1, 0)], "mirror_v_offset": [mi(0, -1, 1)],
            "rotate": [mi(1, -1, 0)], "glide": [mi(1, 1, W // 2)], "half_repeat": [mi(0, 1, W // 2)],
            "mirror_hv": [mi(1, 1, 0), mi(0, -1, 0)]}
prog = []
for name, gens in programs.items():
    lab = orbit_labels([maps[g]["perm"] for g in gens])
    fix = inv[:, gens].all(1) if gens else np.ones(NT, bool)
    prog.append(dict(name=name, lab=lab, o=lab.max() + 1, fix=fix))
P_S = 1 / len(prog)
mu_stamp = np.zeros(NT); cost_stamp = np.full(NT, np.inf)
for p in prog:
    mu_stamp[p["fix"]] += P_S * 0.5 ** p["o"]
    filled_orbits = np.array([len(set(p["lab"][bits[x] == 1])) for x in range(NT)])
    cost_stamp = np.where(p["fix"], np.minimum(cost_stamp, filled_orbits + 1), cost_stamp)
mu_stitch = np.full(NT, 1 / NT); cost_stitch = nfill + 1.0
lamL = ((rho - 0.5) / 0.5) ** 2
A_COST, A_L, A_SYM = 0.3, 2.0, 0.4
def Phi(cost, a_cost=A_COST, a_L=A_L, a_sym=A_SYM): return a_cost * cost + a_L * lamL - a_sym * pref
def gibbs(mu, phi, beta=1.0):
    w = mu * np.exp(-beta * (phi - phi.min())); return w / w.sum()
MU = {"stempel": mu_stamp, "sting": mu_stitch}; COST = {"stempel": cost_stamp, "sting": cost_stitch}

# ---------- rekneskapsprøva (ledger.py): strata på preferanse, einsidig prøve av γ = 0 ----------
strata = np.round(pref).astype(int)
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
def gamma_strata(counts, tool, a_cost=A_COST, a_L=A_L):
    """γ̂ for eitt verktøy: grunnfordeling μ·exp(−kostnad − landskap), smak teken ut med strata."""
    lb = np.log(MU[tool]) - (a_cost * COST[tool] + a_L * lamL)
    return fit_tilt(counts.astype(float), lb, K.astype(float), strata)
