"""N1: registratorane med namn. Forfattar og år frå SHFA-katalogen (repoet: database/helleristninger/sources/shfa_full/catalog_all.jsonl,
samla i ut/cache/shfa_meta.json). Fyller arkpar.csv, prøver stemplinga mot namna, og spør om skiftet midt på skipet utanfor Bohuslän
er registratorane: same registrator i fleire landskap, og ulike registratorar i same landskap. Bootstrap over berg."""
import sys, json, csv, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *
from s2_par import raa
from s6_kvar import prof2
from d1_annan_baat import maal
def landskap(r):
    if 'Bohuslän' in r: return 'Bohuslän'
    if r.startswith(('Södermanlands', 'Uppsala', 'Stockholms', 'Västmanlands')): return 'Mälardalen'
    if r.startswith('Östergötlands'): return 'Östergötland'
    if r == 'Østfold': return 'Østfold'
    if r.startswith(('Kalmar', 'Blekinge', 'Skåne', 'Gotlands')): return 'Søraust'
    return 'anna'
KAT = '/mnt/user-data/uploads/petroglyf.iverfinne.no/database/helleristninger/sources/shfa_full/catalog_all.jsonl'
FELT = ('author', 'creator', 'institution', 'collection', 'year', 'date_note', 'documentation_type_en', 'media_type', 'raa_id', 'parish', 'province')
if not (CACHE / 'shfa_meta.json').exists():
    json.dump({r['source_id']: {k: r.get(k) for k in FELT} for r in map(json.loads, open(KAT))}, open(CACHE / 'shfa_meta.json', 'w'), ensure_ascii=False)
META = json.load(open(CACHE / 'shfa_meta.json'))
def forf(s): m = META.get(s); return (m.get('author') or m.get('creator') or '?') if m else None
def aar(s): m = META.get(s); return m.get('year') if m else None
R = {}
# 1) arkpar: fyll namn og år, og prøv stemplinga
rows = list(csv.DictReader(open(UT / 'arkpar.csv')))
tab = collections.Counter()
for r in rows:
    a, b = r['kjelde_a'], r['kjelde_b']; r['registrator_a'], r['aar_a'], r['registrator_b'], r['aar_b'] = forf(a) or '', aar(a) or '', forf(b) or '', aar(b) or ''
    if a in META and b in META:
        n = {k: int(r[k]) for k in ('same_teikning', 'uklar', 'uavhengig')}; slag = max(n, key=n.get)
        ulik = 'ulik registrator' if forf(a) != forf(b) else ('same registrator, anna år' if aar(a) and aar(b) and aar(a) != aar(b) else ('same registrator, same år' if aar(a) and aar(a) == aar(b) else 'same registrator, år ukjent'))
        tab[(slag, ulik)] += 1
with open(UT / 'arkpar.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
R['stempling'] = {f'{a} | {b}': n for (a, b), n in sorted(tab.items())}
print('stempling mot namn:', R['stempling'])
# 2) kven teikna skipa, og toppen midt på skipet etter registrator og landskap
z = np.load(CACHE / 'skip.npz'); X = z['X'].astype(np.float32); ids = z['ids']
src = np.array([SCENES[a]['source_id'] for a in ark[ids]]); AU = np.array([forf(s) or ('unimus' if s.startswith('unimus') else 'anna') for s in src])
LS = np.array([landskap(r) for r in reg[ids]]); berg = np.array([raa(s) or s for s in site[ids]])
Pf = np.array([prof2(x) for x in X]); u = (np.arange(32) + 0.5) / 32; mid = (u > 0.3) & (u < 0.7)
KR = np.array([maal(x)[:2] for x in X])
M = {'topp midt': np.nanmean(Pf[:, 0, mid], 1), 'botn midt': np.nanmean(Pf[:, 1, mid], 1), 'stamnreising': KR[:, 1]}
R['n_med_namn'] = int(sum(s in META for s in src)); R['fordeling'] = {L: collections.Counter(AU[LS == L]).most_common(6) for L in ('Bohuslän', 'Mälardalen', 'Östergötland', 'Søraust', 'Østfold')}
rng = np.random.default_rng(SEED + 990); NB = 2000
def snitt(v, k): return float(np.nanmean(v[k]))
def skilnad(v, ka, kb):
    """snitt(ka) − snitt(kb), bootstrap over berg innan kvar gruppe"""
    ba, bb = np.unique(berg[ka]), np.unique(berg[kb]); ia = {x: np.nonzero(ka & (berg == x))[0] for x in ba}; ib = {x: np.nonzero(kb & (berg == x))[0] for x in bb}
    d0 = snitt(v, ka) - snitt(v, kb); bs = []
    for _ in range(NB):
        a_ = np.concatenate([ia[x] for x in rng.choice(ba, ba.size)]); b_ = np.concatenate([ib[x] for x in rng.choice(bb, bb.size)]); bs.append(np.nanmean(v[a_]) - np.nanmean(v[b_]))
    return dict(d=d0, ki=np.percentile(bs, [2.5, 97.5]).tolist(), n=[int(ka.sum()), int(kb.sum())], berg=[int(ba.size), int(bb.size)])
BI, AT, KJ, NO = 'Broström, Sven-Gunnar och Ihrestam, Kenneth', 'Andersson, Tommy och Toreld, Andreas', 'Kjellén, Einar', 'Nordén, Arthur'
boh = LS == 'Bohuslän'
KONTRAST = {
 'alle: Mälardalen − Bohuslän': (LS == 'Mälardalen', boh), 'alle: Östergötland − Bohuslän': (LS == 'Östergötland', boh),
 'Broström og Ihrestam: Mälardalen − Bohuslän': ((LS == 'Mälardalen') & (AU == BI), boh & (AU == BI)),
 'Broström og Ihrestam: Östergötland − Bohuslän': ((LS == 'Östergötland') & (AU == BI), boh & (AU == BI)),
 'Mälardalen: Kjellén − Broström og Ihrestam': ((LS == 'Mälardalen') & (AU == KJ), (LS == 'Mälardalen') & (AU == BI)),
 'Östergötland: Nordén − Broström og Ihrestam': ((LS == 'Östergötland') & (AU == NO), (LS == 'Östergötland') & (AU == BI)),
 'Bohuslän: Broström og Ihrestam − Andersson og Toreld': (boh & (AU == BI), boh & (AU == AT)),
}
R['kontrast'] = {}
for nm, (ka, kb) in KONTRAST.items():
    R['kontrast'][nm] = {m: skilnad(v, ka, kb) for m, v in M.items()}
    t = R['kontrast'][nm]['topp midt']; s_ = R['kontrast'][nm]['stamnreising']
    print(f"{nm:55s} topp midt {100 * t['d']:+.1f} cm ({100 * t['ki'][0]:+.1f} til {100 * t['ki'][1]:+.1f}) n {t['n']} berg {t['berg']} | stamn {100 * s_['d']:+.1f} ({100 * s_['ki'][0]:+.1f} til {100 * s_['ki'][1]:+.1f})")
# registratorane i Bohuslän: snitt minus snittet i Bohuslän, for dei med minst 40 skip
R['bohuslan_registrator'] = {}
for a_, nn in collections.Counter(AU[boh]).most_common():
    if nn < 40: continue
    R['bohuslan_registrator'][a_] = {m: skilnad(v, boh & (AU == a_), boh & (AU != a_)) for m, v in M.items()}
    t = R['bohuslan_registrator'][a_]['topp midt']; print(f"Bohuslän, {a_[:40]:40s} topp midt {100 * t['d']:+.1f} cm ({100 * t['ki'][0]:+.1f} til {100 * t['ki'][1]:+.1f}) n {t['n'][0]} berg {t['berg'][0]}")
json.dump(R, open(UT / 'n1_resultat.json', 'w'), indent=1, ensure_ascii=False)
