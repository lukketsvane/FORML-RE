"""S5: T46 avgjord med naturleg eksperiment. Same berg, to uavhengige kalkeringar.
SF: same figur, to registratorar.  SR: ulike figurar, same kalkering.  CR: ulike figurar, kvar si kalkering av same berg.
BG: figurar på berg meir enn 10 km unna. Ulikskap: RMS mellom glatta, retta omriss (som U1). Forhold mot BG, bootstrap over berg."""
import sys, pickle, collections, json; sys.path.insert(0, '/home/claude/utf')
from felles import *
from e0_skip import plasser, opprett, W, H
from d1_annan_baat import blur, REF
from s2_par import raa
rows = pickle.load(open(CACHE / 's3_figurpar.pkl', 'rb'))
_C = {}
def rett1(i):
    if i not in _C:
        r = opprett(i)
        if r is None: _C[i] = None
        else:
            P = [plasser(c) for c in (r[0], r[0][:, ::-1], r[0][::-1, :], r[0][::-1, ::-1])]
            sc = [(blur(p) * REF).sum() / (np.linalg.norm(blur(p)) * np.linalg.norm(REF) + 1e-9) for p in P]; _C[i] = cv2.GaussianBlur(P[int(np.argmax(sc))], (0, 0), 1.5)
    return _C[i]
def D(a, b): return float(np.sqrt(((a - b) ** 2).mean()))
def geo(n):
    s = SCENES[n]; ii = np.array([int(m[0]) for m in s['members']]); z = np.array([m[2] + 50 * m[1] + 1j * (m[3] + 50 * m[1]) for m in s['members']]); L = np.array([92 * m[1] for m in s['members']]); return ii, z, L
def kjor(slag=('uavhengig',), berre_skip=False, seed=0, eitt_skip=False):
    rng = np.random.default_rng(SEED + 200 + seed)
    def ok(i): return (not berre_skip or cls[i] == 'bronze_age_ship') and rett1(i) is not None
    z = np.load(CACHE / 'skip.npz'); pool = z['ids']; PB = np.array([cv2.GaussianBlur(x.astype(np.float32), (0, 0), 1.5) for x in z['X']]); pla, plo = lat[pool], lon[pool]
    by = collections.defaultdict(list)
    for r in rows:
        if r['slag'] in slag: by[(r['sa'], r['sb'])].append(r)
    rec = []                                        # (berg, type, D)
    for (sa, sb), v in by.items():
        ia, za, La = geo(sa); ib, zb, Lb = geo(sb); a = np.array([za[list(ia).index(r['a'])] for r in v]); b = np.array([zb[list(ib).index(r['b'])] for r in v])
        am, bm = a.mean(), b.mean(); al = ((b - bm) * np.conj(a - am)).sum() / (np.abs(a - am) ** 2).sum(); be = bm - al * am
        berg = raa(SCENES[sa]['site']) or SCENES[sa]['site']
        for r in v:
            if eitt_skip: med_ = rett1(r['a']) is not None and rett1(r['b']) is not None and (cls[r['a']] == 'bronze_age_ship' or cls[r['b']] == 'bronze_age_ship') and all(cls[x] in ('bronze_age_ship', 'unclassified_motif') for x in (r['a'], r['b']))
            else: med_ = ok(r['a']) and ok(r['b'])
            if med_: rec.append((berg, 'SF', D(rett1(r['a']), rett1(r['b']))))
        A = [k for k in range(len(ia)) if ok(int(ia[k]))]; B = [k for k in range(len(ib)) if ok(int(ib[k]))]
        for (ii, zz, S_) in ((ia, za, A), (ib, zb, B)):
            for x in range(len(S_)):
                for y in range(x + 1, len(S_)):
                    if abs(zz[S_[x]] - zz[S_[y]]) > 1e-6: rec.append((berg, 'SR', D(rett1(int(ii[S_[x]])), rett1(int(ii[S_[y]])))))
        for x in A:
            for y in B:
                if abs(al * za[x] + be - zb[y]) > 0.6 * max(abs(al) * La[x], Lb[y]): rec.append((berg, 'CR', D(rett1(int(ia[x])), rett1(int(ib[y])))))
        for (ii, S_) in ((ia, A), (ib, B)):
            for x in S_:
                i = int(ii[x]); far = np.nonzero(hav(lat[i], lon[i], pla, plo) > 10)[0]
                for k in rng.choice(far, 12, replace=False): rec.append((berg, 'BG', D(rett1(i), PB[k])))
    bg = np.array([r[0] for r in rec]); ty = np.array([r[1] for r in rec]); d = np.array([r[2] for r in rec]); ub = np.unique(bg)
    def forhold(sel):
        out = {}
        for t in ('SF', 'SR', 'CR'):
            out[t] = d[sel & (ty == t)].mean() / d[sel & (ty == 'BG')].mean() if (sel & (ty == t)).any() else np.nan
        return out
    f0 = forhold(np.ones(len(d), bool)); idx = {b: np.nonzero(bg == b)[0] for b in ub}; bs = collections.defaultdict(list)
    for _ in range(1000):
        k = np.concatenate([idx[b] for b in rng.choice(ub, len(ub))]); m = np.zeros(len(d), bool)
        dd, tt = d[k], ty[k]
        for t in ('SF', 'SR', 'CR'):
            if (tt == t).any(): bs[t].append(dd[tt == t].mean() / dd[tt == 'BG'].mean())
        if (tt == 'CR').any() and (tt == 'SR').any(): bs['CR/SR'].append(dd[tt == 'CR'].mean() / dd[tt == 'SR'].mean())
    res = {t: dict(forhold=float(f0[t]), ki=[float(np.percentile(bs[t], 2.5)), float(np.percentile(bs[t], 97.5))], n=int((ty == t).sum())) for t in ('SF', 'SR', 'CR')}
    res['CR/SR'] = dict(forhold=float(d[ty == 'CR'].mean() / d[ty == 'SR'].mean()), ki=[float(np.percentile(bs['CR/SR'], 2.5)), float(np.percentile(bs['CR/SR'], 97.5))])
    res['berg'] = int(len(ub)); res['arkpar'] = len(by); return res
if __name__ == '__main__':
    R = {}
    for nm, kw in (('uavhengig, skipsliknande', dict()), ('uavhengig, merkte skip', dict(berre_skip=True)), ('uavhengig+uklar, skipsliknande', dict(slag=('uavhengig', 'uklar'))), ('same teikning, skipsliknande', dict(slag=('same teikning',))),
                   ('uavhengig, skip', dict(berre_skip=True, eitt_skip=True)), ('uavhengig+uklar, skip', dict(slag=('uavhengig', 'uklar'), berre_skip=True, eitt_skip=True)), ('same teikning, skip', dict(slag=('same teikning',), berre_skip=True, eitt_skip=True))):
        R[nm] = r = kjor(**kw); print(nm, '| berg', r['berg'], 'arkpar', r['arkpar'])
        for t in ('SF', 'SR', 'CR', 'CR/SR'): print(f"   {t}: {r[t]['forhold']:.3f} ({r[t]['ki'][0]:.3f} til {r[t]['ki'][1]:.3f})" + (f"  n {r[t]['n']}" if 'n' in r[t] else ''))
    json.dump(R, open(UT / 's5_resultat.json', 'w'), indent=1, ensure_ascii=False)
