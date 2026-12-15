"""Plate L, mål: held designaren forma tettare enn stilen (6.3)?"""
import json, re, numpy as np
from sklearn.metrics import pairwise_distances
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, X = z['ids'], z['X']
d = META.set_index('id').loc[ids].reset_index()
aar = d.aar.values.astype(float); mus = d.museum.fillna('').values; grp = d.gruppe.fillna('-').values
UKJ = {'', 'ukjent', 'unknown', 'ikkje registrert', 'anonymous', 'unknown maker'}
SUFF = {'senior', 'junior', 'jr', 'sr', 'family', 'sir', 'the', 'elder', 'younger'}
def nokkel(s):
    if not isinstance(s, str) or s.strip().lower() in UKJ: return None
    s = re.sub(r'\(.*?\)', ' ', s).replace("'", ' ')
    if ',' in s:
        etter, fore = s.split(',', 1)
    else:
        t = [w for w in s.split() if w.lower().strip('.') not in SUFF]
        if not t: return None
        etter, fore = t[-1], ' '.join(t[:-1])
    fore = [w for w in fore.replace('.', ' ').split() if w.lower() not in SUFF]
    return (etter.strip().lower(), fore[0][0].lower() if fore else '')
d['dk'] = d.designar.map(lambda v: ' '.join(nokkel(v)) if nokkel(v) else None)
D = pairwise_distances(X)
def spreiing(ix):
    ix = np.asarray(ix); a = aar[ix]
    M = D[np.ix_(ix, ix)]; ok = (a[:, None] != a[None, :]) & np.triu(np.ones((len(ix),) * 2, bool), 1)
    return M[ok].mean() if ok.any() else np.nan
rng = np.random.default_rng(SEED)
rad = []
dkv = d.dk.values
for k, g in d.groupby('dk'):
    ix = g.index.values
    if len(ix) < 5: continue
    s_d = spreiing(ix)
    if np.isnan(s_d): continue
    kand = []
    for i in ix:
        c = np.where((dkv != k) & (grp == grp[i]) & (np.abs(aar - aar[i]) <= 20) & (mus == mus[i]))[0]
        kand.append(c)
    bruk = [j for j, c in enumerate(kand) if len(c) > 0]
    if len(bruk) < 5: continue
    nl = []
    for _ in range(500):
        s = [rng.choice(kand[j]) for j in bruk]
        nl.append(spreiing(s))
    nl = np.array(nl); nl = nl[~np.isnan(nl)]
    rad.append(dict(dk=k, namn=g.designar.iloc[0], n=len(ix), n_samanlikna=len(bruk), spreiing=float(s_d),
                    null=float(nl.mean()), forhold=float(s_d / nl.mean()), p_lag=float(np.mean(nl <= s_d)),
                    aar_fraa=float(aar[ix].min()), aar_til=float(aar[ix].max())))
R = pd.DataFrame(rad).sort_values('forhold')
R.to_csv(UT / 'l_designarar.csv', index=False)
med = float(R.forhold.median()); under = float((R.forhold < 1).mean())
res = dict(designarar=len(R), median_forhold=med, del_under_1=under, held=bool(med <= 0.85 and under >= 0.75))
json.dump(res, open(FIG / 'l_resultat.json', 'w'), indent=1, ensure_ascii=False)
print(R[['namn', 'n', 'n_samanlikna', 'forhold', 'p_lag', 'aar_fraa', 'aar_til']].to_string()); print(res)
