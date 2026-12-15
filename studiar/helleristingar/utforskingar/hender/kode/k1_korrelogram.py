"""K1: kor langt rekk ei form? Korrelasjonen mellom formavvika til to ulike skip, mot avstanden mellom dei:
frå naboskip på same ark til tusen kilometer. Retta for registratoren med feilvariansen frå dobbeltregistreringane (S3).
Mål: kjølboge, stamnreising, profil (64 høgder) og silhuett. Klyngebootstrap over sokn (skip) og berg (dobbeltregistreringar)."""
import sys, pickle, json, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *
from s2_par import raa
from d1_annan_baat import maal, blur, REF, rett
from s6_kvar import prof2

MAAL = ['kjolboge', 'stamnreising', 'profil', 'silhuett']
def trekk(x):
    """dei fire måla for eitt oppretta skip (96 x 160)"""
    k, r = maal(x)[:2]; p = prof2(x).ravel(); return np.array([k]), np.array([r]), p, blur(x)[::2, ::2].ravel()

z = np.load(CACHE / 'skip.npz'); X = z['X'].astype(np.float32); ids = z['ids']; n = len(ids)
T = [np.array(v, np.float64) for v in zip(*[trekk(x) for x in X])]                      # fire matriser (n, dim)
MU = [np.nanmean(t, 0) for t in T]; T = [np.where(np.isfinite(t), t, m) for t, m in zip(T, MU)]
VAR = [float(((t - m) ** 2).mean(0).sum()) for t, m in zip(T, MU)]                      # samla varians i korpuset
Z = [(t - m) / np.sqrt(v) for t, m, v in zip(T, MU, VAR)]

# ---------- kven er kvar ----------
kilde = np.array([SCENES[a]['source_id'] for a in ark[ids]])
pos = np.zeros((n, 3))
for k, i in enumerate(ids):
    m = next(m for m in SCENES[ark[i]]['members'] if int(m[0]) == i); pos[k] = (m[2] + 50 * m[1], m[3] + 50 * m[1], 92 * m[1])
berg = np.array([raa(s) or s for s in site[ids]]); sokn = np.array([r.split(' — ')[1] if ' — ' in r else r for r in reg[ids]])
la, lo = lat[ids], lon[ids]
us, si = np.unique(sokn, return_inverse=True); ub, bi = np.unique(berg, return_inverse=True); uk, ki = np.unique(kilde, return_inverse=True)
Lmed = np.array([np.median(pos[ki == k, 2]) for k in range(len(uk))])[ki]
print('skip', n, '| ark', len(uk), '| berg', len(ub), '| sokn', len(us))

# ---------- klassar ----------
I, J = np.triu_indices(n, 1)
same_ark = ki[I] == ki[J]; same_berg = bi[I] == bi[J]
d_ark = np.hypot(pos[I, 0] - pos[J, 0], pos[I, 1] - pos[J, 1]) / Lmed[I]
km = hav(la[I], lo[I], la[J], lo[J])
ARK_K = [(0.3, 1), (1, 2), (2, 4), (4, 8), (8, 1e9)]; KM_K = [(0, 0.3), (0.3, 1), (1, 3), (3, 10), (10, 30), (30, 100), (100, 300), (300, 1e9)]
NAMN = [f'ark {a}–{b}' for a, b in ARK_K] + ['same berg, anna ark'] + [f'km {a}–{b}' for a, b in KM_K]
kl = np.full(len(I), -1, np.int16)
for c, (a, b) in enumerate(ARK_K): kl[same_ark & (d_ark >= a) & (d_ark < b)] = c
kl[~same_ark & same_berg] = len(ARK_K)
for c, (a, b) in enumerate(KM_K): kl[~same_ark & ~same_berg & (km >= a) & (km < b)] = len(ARK_K) + 1 + c
NK = len(NAMN)
# kjende dobbeltregistreringar ut av «same berg, anna ark» og dei kortaste avstandane: same figur to gonger er ikkje to skip
par_kjend = set()
for a, b, k, pairs, al, be in pickle.load(open(CACHE / 's2_par.pkl', 'rb'))['res']:
    for p, q in pairs: par_kjend.add((min(p, q), max(p, q)))
kjend = np.array([(min(a, b), max(a, b)) in par_kjend for a, b in zip(ids[I[kl == len(ARK_K)]], ids[J[kl == len(ARK_K)]])])
print('same berg, anna ark:', int((kl == len(ARK_K)).sum()), 'par; av dei geometrisk para (mogleg same figur):', int(kjend.sum()))
w = np.nonzero(kl == len(ARK_K))[0]; kl[w[kjend]] = -1

def klassesum(g, enh):
    """sum og tal per klasse og par av einingar (øvre trekant), for klyngebootstrap"""
    P = enh.max() + 1; a = np.minimum(enh[I], enh[J]); b = np.maximum(enh[I], enh[J]); ok = kl >= 0
    key = (kl[ok].astype(np.int64) * P + a[ok]) * P + b[ok]
    return np.bincount(key, g[ok], NK * P * P).reshape(NK, P, P), np.bincount(key, None, NK * P * P).reshape(NK, P, P)
def boot(S, N, nb=2000, seed=0):
    P = S.shape[1]; rng = np.random.default_rng(SEED + 500 + seed); di = np.arange(P); out = np.zeros((nb, NK))
    Sd, Nd = S[:, di, di], N[:, di, di]; So, No = S.copy(), N.copy(); So[:, di, di] = 0; No[:, di, di] = 0
    for b in range(nb):
        w_ = np.bincount(rng.integers(0, P, P), minlength=P).astype(float)
        out[b] = (np.einsum('p,cpq,q->c', w_, So, w_) + Sd @ w_) / np.maximum(np.einsum('p,cpq,q->c', w_, No, w_) + Nd @ w_, 1)
    return out

R = dict(n=n, ark=len(uk), berg=len(ub), sokn=len(us), klassar=NAMN, varians={m: v for m, v in zip(MAAL, VAR)}, obs={}, par=None)
BO = {}
for m, zz in zip(MAAL, Z):
    g = np.einsum('ij,ij->i', zz[I], zz[J]) if zz.shape[1] < 100 else (zz @ zz.T)[I, J]
    S, N = klassesum(g, si); r0 = S.sum((1, 2)) / np.maximum(N.sum((1, 2)), 1); bs = boot(S, N); BO[m] = bs
    Sb, Nb = klassesum(g, bi) if False else (None, None)
    R['obs'][m] = dict(r=r0.tolist(), ki=np.percentile(bs, [2.5, 97.5], 0).T.tolist())
    if R['par'] is None: R['par'] = N.sum((1, 2)).astype(int).tolist()
    print(m.ljust(13), ' '.join(f'{v:+.3f}' for v in r0))
print('par per klasse', dict(zip(NAMN, R['par'])))

# ---------- registratoren: feilvarians frå dobbeltregistreringane, same røyrleidning som korpuset ----------
rows = pickle.load(open(CACHE / 's3_figurpar.pkl', 'rb'))
alle = sorted({r['a'] for r in rows} | {r['b'] for r in rows}); rr = rett(alle, 2.2); Xr = {int(i): x for i, x in zip(rr['ids'], rr['X'])}
c_lab = np.array([float((blur(x) * REF).sum() / (np.linalg.norm(blur(x)) * np.linalg.norm(REF))) for x in X[::7]]); terskel = float(np.percentile(c_lab, 10))
def SK(i): return int(cls[i] == 'bronze_age_ship')
def UK(i): return cls[i] in ('bronze_age_ship', 'unclassified_motif')             # ikkje merkt som eit anna motiv
def skipslik(i): return cls[i] == 'bronze_age_ship' or float((blur(Xr[i]) * REF).sum() / (np.linalg.norm(blur(Xr[i])) * np.linalg.norm(REF))) > terskel
def feil(slag, krav):
    o = [r for r in rows if r['slag'] in slag and r['a'] in Xr and r['b'] in Xr and krav(r)]
    if len(o) < 8: return None
    A = [np.array(v, np.float64) for v in zip(*[trekk(Xr[r['a']]) for r in o])]; B = [np.array(v, np.float64) for v in zip(*[trekk(Xr[r['b']]) for r in o])]
    A = [np.where(np.isfinite(t), t, m) for t, m in zip(A, MU)]; B = [np.where(np.isfinite(t), t, m) for t, m in zip(B, MU)]
    bg = np.array([raa(site[r['a']]) or site[r['a']] for r in o]); ug = np.unique(bg); ix_ = {b: np.nonzero(bg == b)[0] for b in ug}
    ap = np.array([hash((r['sa'], r['sb'])) for r in o])
    ut = dict(n=len(o), berg=len(ug), arkpar=len(set(ap)))
    rng = np.random.default_rng(SEED + 600); gi = np.unique(bg, return_inverse=True)[1]; G_ = gi.max() + 1
    W_ = np.array([np.bincount(rng.integers(0, G_, G_), minlength=G_) for _ in range(2000)], float)      # vekter per berg
    for m, a, b, v, mu in zip(MAAL, A, B, VAR, MU):
        d = a - b; e_i = (d ** 2).sum(1) / 2 / v                                               # feilvarians per par, del av korpusvariansen
        # registratorstil: kryssprodukt av differansane til to ulike figurar i same arkpar (sum og tal per arkpar)
        num = np.zeros(G_); den = np.zeros(G_)
        for u in np.unique(ap):
            q = np.nonzero(ap == u)[0]
            if len(q) > 1: s_ = d[q].sum(0); num[gi[q[0]]] += ((s_ ** 2).sum() - (d[q] ** 2).sum()) / 2 / v; den[gi[q[0]]] += len(q) * (len(q) - 1)
        Eb = np.bincount(gi, e_i, G_); Nb = np.bincount(gi, None, G_)
        bf = (W_ @ Eb) / (W_ @ Nb); bst = (W_ @ num) / np.maximum(W_ @ den, 1)
        def rel(k):
            cv = ((a[k] - a[k].mean(0)) * (b[k] - b[k].mean(0))).mean(0).sum(); va = (a[k].var(0).sum() + b[k].var(0).sum()) / 2; return cv / va, va / v
        r0 = rel(np.arange(len(o))); rb = np.array([rel(np.concatenate([ix_[x] for x in rng.choice(ug, len(ug))]))[0] for _ in range(1000)])
        ut[m] = dict(feil=float(e_i.mean()), feil_ki=np.percentile(bf, [2.5, 97.5]).tolist(), rel_par=float(r0[0]), rel_par_ki=np.percentile(rb, [2.5, 97.5]).tolist(),
                     stil=float(num.sum() / max(den.sum(), 1)), stil_ki=np.percentile(bst, [2.5, 97.5]).tolist(), stil_par=int(den.sum() // 2), utvalsvarians=float(r0[1]), boot_feil=bf.tolist(), boot_stil=bst.tolist())
    return ut
R['registrator'] = {}
for nm, slag in (('uavhengig', ('uavhengig',)), ('uavhengig+uklar', ('uavhengig', 'uklar')), ('same teikning', ('same teikning',))):
    for kn, krav in (('skip', lambda r: SK(r['a']) + SK(r['b']) >= 1 and UK(r['a']) and UK(r['b'])), ('langstrekte', lambda r: UK(r['a']) and UK(r['b'])), ('båe merkte', lambda r: SK(r['a']) + SK(r['b']) == 2)):
        f = feil(slag, krav)
        if f is None: continue
        R['registrator'][f'{nm} / {kn}'] = f
        print(f'{nm} / {kn}: par {f["n"]}, berg {f["berg"]}, arkpar {f["arkpar"]}')
        for m in MAAL: print(f'    {m.ljust(13)} feildel {f[m]["feil"]:.2f} ({f[m]["feil_ki"][0]:.2f}–{f[m]["feil_ki"][1]:.2f}) | rel i paret {f[m]["rel_par"]:.2f} ({f[m]["rel_par_ki"][0]:.2f}–{f[m]["rel_par_ki"][1]:.2f}) | stil {f[m]["stil"]:+.3f} ({f[m]["stil_ki"][0]:+.3f}–{f[m]["stil_ki"][1]:+.3f}) | utvalsvarians/korpus {f[m]["utvalsvarians"]:.2f}')
pickle.dump(dict(BO=BO, R=R), open(CACHE / 'k1_boot.pkl', 'wb'))
for v in R['registrator'].values():
    for m in MAAL: v[m].pop('boot_feil'); v[m].pop('boot_stil')
json.dump(R, open(UT / 'k1_resultat.json', 'w'), indent=1, ensure_ascii=False)
