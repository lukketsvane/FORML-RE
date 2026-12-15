"""A2: allometri innan ark. log(mål i arkpikslar) mot log(skipslengd i arkpikslar), med arket som fast effekt. Bootstrap over ark."""
import sys, json; sys.path.insert(0, '/home/claude/utf')
from felles import *
z = np.load(CACHE / 'skip.npz'); ids = z['ids']; A = np.load(CACHE / 'a1_takt.npy'); L, w, n, d, j, hh = A.T
ar = ark[ids]; r = reg[ids]; boh = np.array(['Bohuslän' in x for x in r])
def gamma(y, x, g, nb=1000, seed=0):
    """helling innan gruppe (fast effekt), bootstrap over grupper"""
    ug, inv = np.unique(g, return_inverse=True); cnt = np.bincount(inv); keep_ = cnt[inv] >= 2; y, x, inv = y[keep_], x[keep_], inv[keep_]
    ug2, inv = np.unique(inv, return_inverse=True); G = len(ug2)
    xm = np.bincount(inv, x) / np.bincount(inv); ym = np.bincount(inv, y) / np.bincount(inv); xc, yc = x - xm[inv], y - ym[inv]
    sxy = np.bincount(inv, xc * yc, G); sxx = np.bincount(inv, xc * xc, G); g0 = sxy.sum() / sxx.sum()
    rng = np.random.default_rng(SEED + seed); bs = []
    for _ in range(nb):
        k = rng.integers(G, size=G); bs.append(sxy[k].sum() / sxx[k].sum())
    return dict(gamma=float(g0), ki=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n=int(len(y)), ark=int(G), spenn=float(np.exp(np.percentile(xc, 95) - np.percentile(xc, 5))))
R = {}
okd = np.isfinite(d) & (j >= 0.6) & (L > 0) & (ar >= 0); okw = np.isfinite(w) & (L > 0) & (ar >= 0)
for nm, m in (('alle', np.ones(len(ids), bool)), ('Bohuslän', boh), ('utanfor Bohuslän', ~boh)):
    R[nm] = dict(takt=gamma(np.log((d * L)[okd & m]), np.log(L[okd & m]), ar[okd & m]),
                 strekar=gamma(np.log(n[okd & m]), np.log(L[okd & m]), ar[okd & m]),
                 strek=gamma(np.log((w * L)[okw & m]), np.log(L[okw & m]), ar[okw & m]),
                 hogd=gamma(np.log((hh * L)[okw & m & (hh > 0)]), np.log(L[okw & m & (hh > 0)]), ar[okw & m & (hh > 0)]))
    print(nm)
    for k, v in R[nm].items(): print(f"   {k:8s} γ = {v['gamma']:.2f} ({v['ki'][0]:.2f} til {v['ki'][1]:.2f})  n {v['n']} ark {v['ark']}  spenn i lengd innan ark ×{v['spenn']:.1f}")
json.dump(R, open(UT / 'a2_resultat.json', 'w'), indent=1, ensure_ascii=False)
