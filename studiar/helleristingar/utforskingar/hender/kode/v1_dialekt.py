"""V1: kven eig forma? Varianskomponentar for skipsforma etter hierarkiet landskap > sokn > berg > ark > skip, pluss registratoren.
Parvise korrelasjonar av formavvik etter fínaste delte eining; komponent = skilnaden mellom nivå. Retta for registratorstil (ark) og -feil.
Bootstrap over sokn; permutasjon av landskap mellom sokn."""
import sys, json, io, contextlib, collections; sys.path.insert(0, '/home/claude/utf')
with contextlib.redirect_stdout(io.StringIO()):
    import k1_korrelogram as k
from felles import *
I, J, ids, Z, MAAL, n = k.I, k.J, k.ids, k.Z, k.MAAL, k.n
K1 = json.load(open(UT / 'k1_resultat.json')); REG = K1['registrator']; UA, UU = 'uavhengig / skip', 'uavhengig+uklar / skip'
def landskap(r):
    if 'Bohuslän' in r: return 'Bohuslän'
    if r.startswith(('Södermanlands', 'Uppsala', 'Stockholms', 'Västmanlands')): return 'Mälardalen'
    if r.startswith('Östergötlands'): return 'Östergötland'
    if r == 'Østfold': return 'Østfold'
    if r.startswith(('Kalmar', 'Blekinge', 'Skåne', 'Gotlands')): return 'Søraust'
    return 'anna'
LS = np.array([landskap(r) for r in reg[ids]]); SO = np.array([LS[q] + ' / ' + (r.split(' — ')[1] if ' — ' in r else r) for q, r in enumerate(reg[ids])])
print(collections.Counter(LS)); ok_ = LS != 'anna'
ul, li = np.unique(LS, return_inverse=True); us, si = np.unique(SO, return_inverse=True); bi, ki = k.bi, k.ki
# klasse etter fínaste delte eining
same_ark = ki[I] == ki[J]; same_berg = bi[I] == bi[J]; same_sokn = si[I] == si[J]; same_land = li[I] == li[J]
inn = ok_[I] & ok_[J]
kj = set()
import pickle
for a, b, kk, pairs, al, be in pickle.load(open(CACHE / 's2_par.pkl', 'rb'))['res']:
    for p, q in pairs: kj.add((min(p, q), max(p, q)))
ia, ja = ids[I], ids[J]; kjend = np.array([(min(a, b), max(a, b)) in kj for a, b in zip(ia, ja)]) if False else None
KL = np.full(len(I), -1, np.int8)
KL[inn & ~same_land] = 0; KL[inn & same_land & ~same_sokn] = 1; KL[inn & same_sokn & ~same_berg] = 2; KL[inn & same_berg & ~same_ark] = 3; KL[inn & same_ark] = 4
w3 = np.nonzero(KL == 3)[0]; dup = np.array([(min(a, b), max(a, b)) in kj for a, b in zip(ia[w3], ja[w3])]); KL[w3[dup]] = -1
NAMN = ['ulikt landskap', 'same landskap, anna sokn', 'same sokn, anna berg', 'same berg, anna ark', 'same ark']
print({nm: int((KL == c).sum()) for c, nm in enumerate(NAMN)}, 'dublettar tekne ut', int(dup.sum()))
P = us.size
def summer(g):
    a = np.minimum(si[I], si[J]); b = np.maximum(si[I], si[J]); m = KL >= 0; key = (KL[m].astype(np.int64) * P + a[m]) * P + b[m]
    return np.bincount(key, g[m], 5 * P * P).reshape(5, P, P), np.bincount(key, None, 5 * P * P).reshape(5, P, P)
def r_av(S, N, w=None):
    if w is None: return S.sum((1, 2)) / np.maximum(N.sum((1, 2)), 1)
    return np.einsum('p,cpq,q->c', w, S, w) / np.maximum(np.einsum('p,cpq,q->c', w, N, w), 1)
def komp(r, e, stil):
    """delar av observert varians: landskap, sokn, berg, hand (ark minus registratorstil), skipet sjølv, registrator"""
    land = r[1] - r[0]; sokn = r[2] - r[1]; berg = r[3] - r[2]; hand = r[4] - r[3] - stil; skip = 1 - e - (r[4] - r[0]) + 0.0
    return np.array([land, sokn, berg, hand, skip, e, stil, r[0]])
R = {'n': int(ok_.sum()), 'landskap': {l: int((LS == l).sum()) for l in ul}, 'klassar': NAMN, 'par': {}, 'mål': {}}
rng = np.random.default_rng(SEED + 900); land_av_sokn = np.array([li[np.nonzero(si == s)[0][0]] for s in range(P)])
for m, zz in zip(MAAL[1:], Z[1:]):
    g = np.einsum('ij,ij->i', zz[I], zz[J]) if zz.shape[1] < 100 else (zz @ zz.T)[I, J]
    S, N = summer(g); r0 = r_av(S, N); R['par'] = {nm: int(v) for nm, v in zip(NAMN, N.sum((1, 2)))}
    out = {}
    for kilde in (UU, UA):
        e = REG[kilde][m]['feil']; st = max(REG[kilde][m]['stil'], 0.0); c0 = komp(r0, e, st)
        bs = []; eb = np.array(REG[kilde][m].get('boot_feil', [e]))
        for b in range(1000):
            w = np.bincount(rng.integers(0, P, P), minlength=P).astype(float); rb = r_av(S, N, w)
            bs.append(komp(rb, e, st))
        bs = np.array(bs); out[kilde] = dict(komp=c0.tolist(), ki=np.percentile(bs, [2.5, 97.5], 0).T.tolist(), retta=(c0[:5] / (1 - e)).tolist(),
                                            retta_ki=(np.percentile(bs[:, :5], [2.5, 97.5], 0).T / (1 - e)).tolist())
    # permutasjon: landskap stokka mellom sokn (sokn held saman)
    null = []
    for b in range(1000):
        lp = rng.permutation(land_av_sokn); L2 = lp[si]; sl = (L2[I] == L2[J]) & ~same_sokn & (KL >= 0); dl = (L2[I] != L2[J]) & (KL >= 0)
        null.append(g[sl].mean() - g[dl].mean())
    null = np.array(null); obs = r0[1] - r0[0]
    out['landskap_perm'] = dict(obs=float(obs), null95=float(np.percentile(null, 95)), p=float((null >= obs).mean()))
    out['r'] = r0.tolist(); R['mål'][m] = out
    c = out[UU]
    print(f"{m:13s} r etter klasse {np.round(r0, 4)} | delar (uklare med): landskap {c['komp'][0]:+.3f} sokn {c['komp'][1]:+.3f} berg {c['komp'][2]:+.3f} hand {c['komp'][3]:+.3f} skip {c['komp'][4]:.3f} reg {c['komp'][5]:.3f}"
          f" | landskap KI {np.round(c['ki'][0], 3)} perm p {out['landskap_perm']['p']:.3f} (null95 {out['landskap_perm']['null95']:.4f})")
# snittskipet per landskap: profil (topp og botn) i retta skip
from s6_kvar import prof2
Pf = np.array([prof2(x) for x in k.X]); R['snittprofil'] = {l: np.nanmean(Pf[LS == l], 0).tolist() for l in ul if l != 'anna'}
R['sd_profil'] = np.nanstd(Pf[ok_], 0).tolist()
# avstand mellom landskapssnitt i einingar av sd mellom skip (profil, snitt over punkt)
sd = np.nanstd(Pf[ok_], 0)
for a in ul:
    if a in ('anna', 'Bohuslän'): continue
    d = np.nanmean(np.abs(np.array(R['snittprofil'][a]) - np.array(R['snittprofil']['Bohuslän'])) / sd); print(f'snittprofil {a} mot Bohuslän: {d:.3f} sd i snitt per punkt')
json.dump(R, open(UT / 'v1_resultat.json', 'w'), indent=1, ensure_ascii=False)
