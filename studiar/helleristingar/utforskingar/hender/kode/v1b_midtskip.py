"""V1b: ligg snittskipet ulikt i landskapa? Skilnaden i snitt frå Bohuslän for fire mål (topp og botn midt på skipet, kjølboge,
stamnreising), med bootstrap over berg. Til samanlikning: like mange tilfeldige berg frå Bohuslän, og spreiinga mellom sokn i Bohuslän."""
import sys, json, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *
from s2_par import raa
from s6_kvar import prof2
from d1_annan_baat import maal
z = np.load(CACHE / 'skip.npz'); X = z['X'].astype(np.float32); ids = z['ids']
def landskap(r):
    if 'Bohuslän' in r: return 'Bohuslän'
    if r.startswith(('Södermanlands', 'Uppsala', 'Stockholms', 'Västmanlands')): return 'Mälardalen'
    if r.startswith('Östergötlands'): return 'Östergötland'
    if r == 'Østfold': return 'Østfold'
    if r.startswith(('Kalmar', 'Blekinge', 'Skåne', 'Gotlands')): return 'Søraust'
    return 'anna'
LS = np.array([landskap(r) for r in reg[ids]]); berg = np.array([raa(s) or s for s in site[ids]]); sokn = np.array([r.split(' — ')[1] if ' — ' in r else r for r in reg[ids]])
arkiv = np.array([SCENES[a]['source_id'].split(':')[0] if ':' in SCENES[a]['source_id'] else SCENES[a]['source_id'][:6] for a in ark[ids]])
Pf = np.array([prof2(x) for x in X]); u = (np.arange(32) + 0.5) / 32; mid = (u > 0.3) & (u < 0.7)
KR = np.array([maal(x)[:2] for x in X])
M = {'topp midt': np.nanmean(Pf[:, 0, mid], 1), 'botn midt': np.nanmean(Pf[:, 1, mid], 1), 'kjolboge': KR[:, 0], 'stamnreising': KR[:, 1]}
ok = LS != 'anna'; SD = {m: float(np.nanstd(v[ok])) for m, v in M.items()}
rng = np.random.default_rng(SEED + 950); NB = 2000
bb = np.unique(berg[LS == 'Bohuslän']); idx_b = {b: np.nonzero(berg == b)[0] for b in np.unique(berg)}
def snitt(v, bergliste): k = np.concatenate([idx_b[b] for b in bergliste]); return np.nanmean(v[k])
R = {'sd': SD, 'landskap': {}, 'sokn_bohuslan': {}}
for L in ('Mälardalen', 'Östergötland', 'Søraust', 'Østfold'):
    bl = np.unique(berg[LS == L]); out = dict(n=int((LS == L).sum()), berg=int(bl.size), arkiv=dict(collections.Counter(arkiv[LS == L])))
    for m, v in M.items():
        d0 = snitt(v, bl) - snitt(v, bb)
        bs = [snitt(v, rng.choice(bl, bl.size)) - snitt(v, rng.choice(bb, bb.size)) for _ in range(NB)]
        # null: like mange tilfeldige Bohuslän-berg som landskapet har, mot resten av Bohuslän
        nl = []
        for _ in range(NB):
            t = rng.choice(bb, bl.size, replace=False); rest = np.setdiff1d(bb, t); nl.append(snitt(v, t) - snitt(v, rest))
        nl = np.array(nl); out[m] = dict(d=float(d0), ki=np.percentile(bs, [2.5, 97.5]).tolist(), d_sd=float(d0 / SD[m]),
                                         null95=np.percentile(np.abs(nl), 95).tolist(), p=float((np.abs(nl) >= abs(d0)).mean()))
    R['landskap'][L] = out
    print(L, out['n'], 'skip', out['berg'], 'berg', out['arkiv'], ' | '.join(f"{m} {out[m]['d']:+.4f} ({out[m]['ki'][0]:+.4f}–{out[m]['ki'][1]:+.4f}) = {out[m]['d_sd']:+.2f} sd, null95 ±{out[m]['null95']:.4f}, p {out[m]['p']:.3f}" for m in M), flush=True)
# sokn i Bohuslän med minst 40 skip: snitt av toppen midt på skipet
c = collections.Counter(sokn[LS == 'Bohuslän'])
for s, nn in sorted(c.items(), key=lambda t: -t[1]):
    if nn < 40: continue
    k = (LS == 'Bohuslän') & (sokn == s); R['sokn_bohuslan'][s] = dict(n=int(nn), berg=int(np.unique(berg[k]).size), **{m: float(np.nanmean(M[m][k])) for m in M})
R['bohuslan'] = {m: float(np.nanmean(M[m][LS == 'Bohuslän'])) for m in M}
tm = [v['topp midt'] for v in R['sokn_bohuslan'].values()]; print('sokn (≥40 skip):', len(tm), 'topp midt frå', round(min(tm), 4), 'til', round(max(tm), 4), '| Bohuslän', round(R['bohuslan']['topp midt'], 4), '| sd mellom skip', round(SD['topp midt'], 4))
json.dump(R, open(UT / 'v1b_resultat.json', 'w'), indent=1, ensure_ascii=False)
