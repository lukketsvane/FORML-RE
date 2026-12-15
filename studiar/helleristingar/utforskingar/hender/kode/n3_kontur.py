"""N3: kva er skiftet midt på skipet? Del skip med dobbel kontur (skroget teikna som to liner med eit rom imellom), målt i
dei midtre kolonnane av det oppretta skipet. Same registratorar (Broström og Ihrestam) i tre landskap, og alle. Bootstrap over berg."""
import sys, json, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *
from s2_par import raa
from s6_kvar import prof2
META = json.load(open(CACHE / 'shfa_meta.json'))
def landskap(r):
    if 'Bohuslän' in r: return 'Bohuslän'
    if r.startswith(('Södermanlands', 'Uppsala', 'Stockholms', 'Västmanlands')): return 'Mälardalen'
    if r.startswith('Östergötlands'): return 'Östergötland'
    if r == 'Østfold': return 'Østfold'
    if r.startswith(('Kalmar', 'Blekinge', 'Skåne', 'Gotlands')): return 'Søraust'
    return 'anna'
z = np.load(CACHE / 'skip.npz'); X = z['X'].astype(np.float32); ids = z['ids']
src = np.array([SCENES[a]['source_id'] for a in ark[ids]]); AU = np.array([(META[s].get('author') or META[s].get('creator')) if s in META else 'anna' for s in src])
LS = np.array([landskap(r) for r in reg[ids]]); berg = np.array([raa(s) or s for s in site[ids]])
def dobbel(x, gap=3):
    """del av dei midtre kolonnane (0,3–0,7) der skroget har to liner med minst `gap` pikslar tomt imellom"""
    ink = x > 0.5; W = x.shape[1]; c = np.arange(int(0.3 * W), int(0.7 * W)); n = 0; t = 0
    for j in c:
        col = ink[:, j]
        if not col.any(): continue
        t += 1; r = np.nonzero(col)[0]; brot = np.diff(r) > gap; n += brot.any()
    return n / max(t, 1)
D = np.array([dobbel(x) for x in X]); DK = D > 0.5
Pf = np.array([prof2(x) for x in X]); u = (np.arange(32) + 0.5) / 32; TM = np.nanmean(Pf[:, 0, (u > 0.3) & (u < 0.7)], 1)
rng = np.random.default_rng(SEED + 997)
def del_ki(k, v):
    bb = np.unique(berg[k]); ix = {b: np.nonzero(k & (berg == b))[0] for b in bb}; bs = [np.nanmean(v[np.concatenate([ix[b] for b in rng.choice(bb, bb.size)])]) for _ in range(2000)]
    return dict(v=float(np.nanmean(v[k])), ki=np.percentile(bs, [2.5, 97.5]).tolist(), n=int(k.sum()), berg=int(bb.size))
BI = 'Broström, Sven-Gunnar och Ihrestam, Kenneth'; R = {'grupper': {}}
for nm, k in [('alle, Bohuslän', LS == 'Bohuslän'), ('alle, Mälardalen', LS == 'Mälardalen'), ('alle, Östergötland', LS == 'Östergötland'), ('alle, Søraust', LS == 'Søraust'), ('alle, Østfold', LS == 'Østfold'),
              ('Broström og Ihrestam, Bohuslän', (AU == BI) & (LS == 'Bohuslän')), ('Broström og Ihrestam, Mälardalen', (AU == BI) & (LS == 'Mälardalen')), ('Broström og Ihrestam, Östergötland', (AU == BI) & (LS == 'Östergötland')),
              ('Kjellén, Mälardalen', (AU == 'Kjellén, Einar') & (LS == 'Mälardalen'))]:
    R['grupper'][nm] = dict(dobbel=del_ki(k, DK.astype(float)), topp_midt=del_ki(k, TM))
    g = R['grupper'][nm]; print(f"{nm:38s} dobbel kontur {100 * g['dobbel']['v']:4.0f} % ({100 * g['dobbel']['ki'][0]:.0f}–{100 * g['dobbel']['ki'][1]:.0f}) | topp midt {100 * g['topp_midt']['v']:.1f} cm | n {g['dobbel']['n']} berg {g['dobbel']['berg']}")
# forklarar dobbel kontur skiftet? toppen midt på for skip med og utan dobbel kontur, Broström og Ihrestam
for L in ('Bohuslän', 'Mälardalen', 'Östergötland'):
    for dk in (False, True):
        k = (AU == BI) & (LS == L) & (DK == dk); R['grupper'][f'Broström og Ihrestam, {L}, {"dobbel" if dk else "enkel"}'] = dict(topp_midt=del_ki(k, TM) if k.sum() > 3 else None, n=int(k.sum()))
        if k.sum() > 3: print(f'  B&I {L:12s} {"dobbel" if dk else "enkel "} n {k.sum():4d} topp midt {100 * np.nanmean(TM[k]):.1f} cm')
R['D'] = D.tolist()
# snittprofilen og døme, Broström og Ihrestam
R['snittprofil'] = {L: np.nanmean(Pf[(AU == BI) & (LS == L)], 0).tolist() for L in ('Bohuslän', 'Mälardalen', 'Östergötland')}
from d1_annan_baat import blur, REF
lik = np.array([float((blur(x) * REF).sum() / (np.linalg.norm(blur(x)) * np.linalg.norm(REF))) for x in X])
R['eksempel'] = {}
for nm, krit in (('enkel', D < 0.05), ('dobbel', D > 0.95)):
    k = np.nonzero((AU == BI) & krit & (cls[ids] == 'bronze_age_ship'))[0]; k = k[np.argsort(-lik[k])][:12]; R['eksempel'][nm] = [int(i) for i in k]
json.dump(R, open(UT / 'n3_resultat.json', 'w'), indent=1, ensure_ascii=False)
