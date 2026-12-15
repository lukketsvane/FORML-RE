"""Innstigande sinn: to prøver Levin sjølv peikar på.
I1 Klumpete eller jamt: har formrommet til skipa fleire toppar (Silverman-prøva for talet på modar), og ligg dei likt i aust og vest?
I2 Gratis lunsj i tal: ligg proporsjonen lengd/høgd tettare ved heile forhold (2, 3, 4 …) enn ei glatt fordeling spår?"""
import json
from felles import *
from scipy.stats import gaussian_kde

RNG = np.random.default_rng(SEED + 11)

def aspekt(i, R=256):
    m = rast(i, R); ys, xs = np.nonzero(m)
    if len(xs) < 30: return np.nan
    P = np.c_[xs, ys].astype(np.float64); c = P.mean(0); ev, V = np.linalg.eigh(np.cov((P - c).T))
    u, v = (P - c) @ V[:, 1], (P - c) @ V[:, 0]
    return (u.max() - u.min() + 1) / (v.max() - v.min() + 1)

# ---------- I1: Silverman ----------
def modar(x, h, grid):
    d = np.exp(-0.5 * ((grid[:, None] - x[None]) / h) ** 2).sum(1); s = np.sign(np.diff(d))
    return int(((s[:-1] > 0) & (s[1:] < 0)).sum())
def kritisk_h(x, k, grid):
    lo, hi = 1e-4 * np.std(x), 3 * np.std(x)
    for _ in range(40):
        mid = np.sqrt(lo * hi)
        if modar(x, mid, grid) > k: lo = mid
        else: hi = mid
    return hi
def silverman(x, k=1, B=300, trim=0.005):
    """einskilde ytterpunkt tvingar fram ein ekstra topp, så 0,5 % i kvar hale er tekne bort"""
    x = np.asarray(x, float); a, b = np.quantile(x, [trim, 1 - trim]); x = x[(x >= a) & (x <= b)]; grid = np.linspace(x.min() - np.std(x), x.max() + np.std(x), 600)
    h = kritisk_h(x, k, grid); n = len(x); s2 = np.var(x); over = 0
    for _ in range(B):
        y = RNG.choice(x, n) ; y = y.mean() + (y - y.mean() + h * RNG.standard_normal(n)) / np.sqrt(1 + h * h / s2)
        over += modar(y, h, grid) > k
    return h, over / B

# ---------- I2: heile forhold ----------
def heile(a, d=0.1, lo=1.5, hi=6.5, h=0.12, B=1000):
    """del av figurane innan ±d frå eit heilt forhold, mot det ei glatta fordeling (kde i log, bandbreidd h) spår"""
    a = a[(a > lo) & (a < hi)]; obs = lambda v: np.mean(np.abs(v - np.round(v)) < d)
    la = np.log(a); kde = gaussian_kde(la, bw_method=h / la.std(ddof=1))
    g = np.linspace(np.log(lo), np.log(hi), 4000); p = kde(g); p /= p.sum(); r = np.exp(g)
    forv = float(p[np.abs(r - np.round(r)) < d].sum()) / float(p.sum())
    o = obs(a); bs = [obs(RNG.choice(a, len(a))) for _ in range(B)]
    fase = (a - np.floor(a))                                                      # 0 = heilt forhold
    return dict(n=int(len(a)), observert=float(o), glatt=forv, ratio=float(o / forv), ki=[float(np.percentile(bs, 5) / forv), float(np.percentile(bs, 95) / forv)]), fase, a

if __name__ == '__main__':
    z = np.load(CACHE / 'skip.npz', allow_pickle=True); kap, rho, sid = z['kap'].astype(float), z['rho'].astype(float), z['ids']
    lo_ = lon[sid]; W, E = lo_ < 12, lo_ > 16
    # aspekt utan kravet om 2,2 for skipa, og for andre slag
    KL = {'skip': np.where((cls == 'bronze_age_ship') & keep & (med == 'bw_tracing'))[0], 'steinalderbåt': np.where((cls == 'stone_age_boat') & keep)[0],
          'menneske': np.where((cls == 'anthropomorph') & keep)[0], 'firfotingar': np.where((cls == 'quadruped_other') & keep)[0], 'elg': np.where((cls == 'elk_moose') & keep)[0]}
    ASP = {k: np.array([aspekt(i) for i in v]) for k, v in KL.items()}; ASP = {k: v[np.isfinite(v)] for k, v in ASP.items()}
    R = dict(I1={}, I2={})
    for nm, x in [('kjolboge', kap), ('stamnreising', rho), ('log_aspekt_skip', np.log(ASP['skip'][ASP['skip'] > 1.2]))]:
        R['I1'][nm] = {}
        for k in (1, 2):
            h, p = silverman(x, k); R['I1'][nm][f'k{k}'] = dict(h=float(h), p=float(p))
        print(nm, R['I1'][nm], flush=True)
    for nm, x in [('kjolboge', kap), ('stamnreising', rho)]:
        for reg, m in (('vest', W), ('aust', E)):
            h, p = silverman(x[m], 1); R['I1'][f'{nm}_{reg}'] = dict(h=float(h), p=float(p), median=float(np.median(x[m])))
    for k, a in ASP.items():
        r, f, aa = heile(a); R['I2'][k] = r; print(k, r, flush=True)
    print(json.dumps(R['I1'], indent=0))
    json.dump(R, open(UT / 'i_resultat.json', 'w'), indent=1, ensure_ascii=False)
    np.savez_compressed(CACHE / 'i_aspekt.npz', **{k: v for k, v in ASP.items()})
