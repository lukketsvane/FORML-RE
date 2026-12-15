"""D2: kor stor skilnad kunne testen ha sett? (a) demping: kor mykje gnidinga krympar κ og ρ, (b) minste påvisbare skilnad i gnidingane,
(c) kor mange nordlege berg med strekkalkering som trengst, (d) dei sju strekkalkerte nordbåtane som pilot."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from scipy.stats import chi2, ncx2
from l_modell import SP
from d1_annan_baat import rett
from d1_samanlikn import dmean
G = pickle.load(open(CACHE / 'd1_grupper.pkl', 'rb')); t = 2.2
def F(g): return np.c_[G[(g, t)]['kap'], G[(g, t)]['rho']] / SP
def iqr(a): return np.subtract(*np.percentile(a, [75, 25], axis=0))
R = {}
# (a) demping
for g in ['S gn', 'S rti']:
    R[f'demping {g}'] = (iqr(F(g)) / iqr(F('S bw'))).tolist(); print('demping', g, np.round(R[f'demping {g}'], 2))
# varianskomponentar: kovarians av bergsnitt og tal figurar per berg
def sitecov(f, s):
    us, inv = np.unique(s, return_inverse=True); n = np.bincount(inv); m = np.array([f[inv == k].mean(0) for k in range(len(us))])
    return m, n
def T2(fa, sa, fb, sb):
    """Hotelling med klyngerobust kovarians (bergsnitt)"""
    ma, na = sitecov(fa, sa); mb, nb = sitecov(fb, sb)
    da = fa.mean(0) - fb.mean(0)
    def V(m, n):
        w = n / n.sum(); mu = (w[:, None] * m).sum(0); r = (m - mu) * w[:, None]; k = len(n); return k / (k - 1) * r.T @ r
    S = V(ma, na) + V(mb, nb); return float(da @ np.linalg.solve(S, da)), da
# (b) minste påvisbare skilnad i gnidingane (N stein mot S gn), 80 % styrke, snitt over 12 retningar
fa, sa, fb, sb = F('N stein'), G[('N stein', t)]['site'], F('S gn'), G[('S gn', t)]['site']
T0, d0 = T2(fa, sa, fb, sb); R['gniding_T2'] = T0; R['gniding_p'] = float(chi2.sf(T0, 2)); print('gniding T2', round(T0, 2), 'p', round(chi2.sf(T0, 2), 3))
rng = np.random.default_rng(SEED + 51)
fab = np.r_[fa, fb]; sab = np.r_[sa, sb]; uab = np.unique(sab); nN = len(np.unique(sa)); Tp = []
for _ in range(500):
    pk = set(rng.choice(uab, nN, replace=False)); m = np.array([x in pk for x in sab]); Tp.append(T2(fab[m], sab[m], fab[~m], sab[~m])[0])
R['gniding_type1_nominell'] = float((np.array(Tp) > chi2.ppf(0.95, 2)).mean()); R['gniding_p_perm'] = float((np.array(Tp) >= T0).mean())
print('gniding: nominell type I', R['gniding_type1_nominell'], 'permutasjons-p', R['gniding_p_perm'])
ang = np.linspace(0, np.pi, 12, endpoint=False); U = np.c_[np.cos(ang), np.sin(ang)]
def styrke(fa, sa, fb, sb, dl, nsim=0):
    out = []
    for u in U:
        T, _ = T2(fa + dl * u, sa, fb, sb); out.append(T)
    return out
crit = chi2.ppf(0.95, 2); critp = float(np.percentile(Tp, 95)); R['gniding_krit_perm'] = critp
dl = np.linspace(0, 0.15, 61); pw = []
for d in dl:
    # forventa styrke: ikkjesentral χ² med λ = T2 ved skift d (utan observert skilnad)
    ps = []
    for u in U:
        _, _ = None, None
        ma, na = sitecov(fa, sa); mb, nb = sitecov(fb, sb)
        def V(m, n):
            w = n / n.sum(); mu = (w[:, None] * m).sum(0); r = (m - mu) * w[:, None]; k = len(n); return k / (k - 1) * r.T @ r
        S = V(ma, na) + V(mb, nb); lam = d * d * u @ np.linalg.solve(S, u); ps.append(ncx2.sf(critp, 2, lam))
    pw.append(np.mean(ps))
pw = np.array(pw); R['gniding_kurve'] = dict(d=dl.tolist(), styrke=pw.tolist())
mde = float(np.interp(0.8, pw, dl)); R['gniding_mde80'] = mde; print('MDE 80 % i gnidingane (målt rom)', round(mde, 3))
dem = np.mean(R['demping S gn']); R['gniding_mde80_sann'] = mde / dem; print('MDE omrekna til kalkeringsrom', round(mde / dem, 3))
# (c) kor mange nordlege berg med strekkalkering: trekk berg frå S bw (figurar per berg som N stein), skift, test mot resten
fbw, sbw = F('S bw'), G[('S bw', t)]['site']; us, inv = np.unique(sbw, return_inverse=True)
fpb = np.bincount(np.unique(G[('N stein', t)]['site'], return_inverse=True)[1])     # figurar per berg i nord
NB = [3, 5, 10, 15, 20, 30, 45, 60, 80]; DL = np.linspace(0, 0.12, 25); P = np.zeros((len(DL), len(NB))); TYPE1 = []
def V(m, n):
    w = n / n.sum(); mu = (w[:, None] * m).sum(0); rr = (m - mu) * w[:, None]; k = len(n); return k / (k - 1) * rr.T @ rr
for j, nb in enumerate(NB):
    T = np.zeros((400, len(DL)))
    for r in range(400):
        ks = rng.choice(len(us), nb, replace=False); idx = []
        for k in ks:
            ii = np.nonzero(inv == k)[0]; idx += list(rng.choice(ii, min(len(ii), int(rng.choice(fpb))), replace=False))
        idx = np.array(idx); rest = np.setdiff1d(np.arange(len(fbw)), idx)
        ma, na = sitecov(fbw[idx], sbw[idx]); mb, nb_ = sitecov(fbw[rest], sbw[rest])
        S = V(ma, na) + V(mb, nb_); base = fbw[idx].mean(0) - fbw[rest].mean(0); u = U[r % len(U)]
        for i, d in enumerate(DL):
            da = base + d * u; T[r, i] = da @ np.linalg.solve(S, da)
    c = np.percentile(T[:, 0], 95); TYPE1.append(float((T[:, 0] > crit).mean()))      # storleikskorrigert kritisk verdi
    P[:, j] = (T > c).mean(0); print('berg', nb, 'nominell type I', TYPE1[-1], 'styrke ved d=0,033/0,06/0,1:', np.round(np.interp([0.033, 0.06, 0.1], DL, P[:, j]), 2))
R['strek'] = dict(type1_nominell=TYPE1, berg=NB, d=DL.tolist(), styrke=P.tolist(), fig_per_berg=float(fpb.mean()))
# (d) dei strekkalkerte nordbåtane
ids = np.where((cls == 'stone_age_boat') & keep & (med == 'bw_tracing'))[0]; r = rett(ids, 2.2)
fn = np.c_[r['kap'], r['rho']] / SP; sn = site[r['ids']]
R['nord_strek'] = dict(n=int(len(fn)), berg=int(len(np.unique(sn))), kap_rho=(fn * SP).tolist(), stader=sn.tolist(),
                       d=dmean(fn * SP, fbw * SP, sn, sbw, rng, 2000))
print('nord strek', R['nord_strek']['n'], R['nord_strek']['berg'], round(R['nord_strek']['d']['d'], 3), np.round(R['nord_strek']['d']['ki'], 3))
pickle.dump(dict(X=r['X'], ids=r['ids']), open(CACHE / 'd2_nordstrek.pkl', 'wb'))
json.dump(R, open(UT / 'd2_resultat.json', 'w'), indent=1, ensure_ascii=False)
