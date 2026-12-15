"""S7: tala til rapporten. Breidda på tradisjonen i kopifeil (c = varians i berget / varians mellom to registratorar) for fleire mål,
Weber-kontroll (variasjonskoeffisientar), samanlikning med heile korpuset, og kor godt posisjon og storleik stemmer."""
import sys, pickle, json, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *
from d1_annan_baat import blur, REF
from s4_maal import kr
from s6_kvar import utval, prof2
from s2_par import raa
P = pickle.load(open(CACHE / 's4_skipspar.pkl', 'rb')); rows = pickle.load(open(CACHE / 's3_figurpar.pkl', 'rb'))
z = np.load(CACHE / 'skip.npz'); Xs = z['X'].astype(np.float32)
def boot(o, f, nbs=1000, seed=0):
    berg = np.array([raa(site[p['a']]) or site[p['a']] for p in o]); ub = np.unique(berg); idx = {b: np.nonzero(berg == b)[0] for b in ub}; rng = np.random.default_rng(SEED + 400 + seed)
    v0 = f(np.arange(len(o))); bs = np.array([f(np.concatenate([idx[b] for b in rng.choice(ub, len(ub))])) for _ in range(nbs)])
    return float(v0), [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
R = {}
for nm, slag in (('uavhengig', ('uavhengig',)), ('uavhengig+uklar', ('uavhengig', 'uklar')), ('same teikning', ('same teikning',))):
    o = utval(slag); A = np.array([prof2(p['xa']) for p in o]); B = np.array([prof2(p['xb']) for p in o]); n = len(o)
    MA = np.array([p['ma'] for p in o]); MB = np.array([p['mb'] for p in o])
    SA = np.array([blur(p['xa'])[::2, ::2].ravel() for p in o]); SB = np.array([blur(p['xb'])[::2, ::2].ravel() for p in o])
    def c_prof(k):
        a, b = A[k], B[k]; vr = np.nansum(np.nanmean((a - b) ** 2, 0)) / 2; vt = np.nansum(np.nanmean((a - np.nanmean(a, 0)) * (b - np.nanmean(b, 0)), 0)); return vt / vr
    def c_skalar(j):
        def f(k):
            a, b = MA[k, j], MB[k, j]; return np.mean((a - a.mean()) * (b - b.mean())) / (np.mean((a - b) ** 2) / 2)
        return f
    def c_sil(k):
        a, b = SA[k], SB[k]; vr = ((a - b) ** 2).sum(1).mean() / 2; vt = ((a - a.mean(0)) * (b - b.mean(0))).sum(1).mean(); return vt / vr
    r = dict(n=n, berg=len(set(raa(site[p['a']]) or site[p['a']] for p in o)), arkpar=len(set((p['sa'], p['sb']) for p in o)))
    for key, f in (('profil', c_prof), ('kjolboge', c_skalar(0)), ('stamnreising', c_skalar(1)), ('silhuett', c_sil)):
        v, ki = boot(o, f); r['c_' + key] = dict(c=v, ki=ki, del_berg=v / (1 + v), del_berg_ki=[ki[0] / (1 + ki[0]), ki[1] / (1 + ki[1])])
    # Weber-kontroll: toppprofilen, variasjonskoeffisientar
    a, b = A[:, 0], B[:, 0]; mu = (np.nanmean(a, 0) + np.nanmean(b, 0)) / 2; vr = np.nanmean((a - b) ** 2, 0) / 2; vt = np.nanmean((a - np.nanmean(a, 0)) * (b - np.nanmean(b, 0)), 0)
    ok = (vt > 0) & (mu > 0.01); r['weber'] = dict(r_raa=float(np.corrcoef(np.log(vr[ok]), np.log(vt[ok]))[0, 1]), r_cv=float(np.corrcoef(np.log(vr[ok] / mu[ok] ** 2), np.log(vt[ok] / mu[ok] ** 2))[0, 1]), n=int(ok.sum()))
    # korpus mot utval: profilvarians i alt
    if nm == 'uavhengig':
        C = np.array([prof2(x) for x in Xs[::3]]); r['korpus_var'] = float(np.nansum(np.nanvar(C, 0))); r['utval_var'] = float(np.nansum((np.nanvar(A, 0) + np.nanvar(B, 0)) / 2))
    R[nm] = r
    print(nm, 'n', n, 'berg', r['berg'], '|', {k[2:]: (round(v['c'], 2), [round(x, 2) for x in v['ki']]) for k, v in r.items() if k.startswith('c_')}, '| Weber r rå', round(r['weber']['r_raa'], 2), 'r CV', round(r['weber']['r_cv'], 2))
print('profilvarians: korpus', round(R['uavhengig']['korpus_var'], 4), 'utval', round(R['uavhengig']['utval_var'], 4))
# posisjon og storleik
ind = [r for r in rows if r['slag'] == 'uavhengig']; sm = [r for r in rows if r['slag'] == 'same teikning']
def storleik(rr):
    by = collections.defaultdict(list)
    for r in rr: by[(r['sa'], r['sb'])].append(r)
    res = []
    for v in by.values():
        sk = {}
        for s in SCENES[v[0]['sa']]['members']: sk[int(s[0])] = s[1]
        for s in SCENES[v[0]['sb']]['members']: sk[int(s[0])] = s[1]
        lr = np.array([np.log(sk[r['b']] / sk[r['a']]) for r in v]); res += list(lr - np.median(lr))
    return np.array(res)
R['geometri'] = dict(rest_median_uavh=float(np.median([r['rest'] for r in ind])), rest_median_same=float(np.median([r['rest'] for r in sm])), storleik_sd_uavh=float(np.std(storleik(ind))), storleik_mad_uavh=float(np.median(np.abs(storleik(ind)))),
                     storleik_sd_same=float(np.std(storleik(sm))), n_uavh=len(ind), n_same=len(sm))
print('geometri', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in R['geometri'].items()})
json.dump(R, open(UT / 's7_resultat.json', 'w'), indent=1, ensure_ascii=False)
