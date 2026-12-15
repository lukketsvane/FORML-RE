"""N5: kor mange skip står på eit ark med éin periode for skipa (SHFA: «Skepp per. I–V»)? Avgjer om dialekt og periode kan skiljast."""
import sys, json, io, contextlib, collections, re; sys.path.insert(0, '/home/claude/utf')
with contextlib.redirect_stdout(io.StringIO()):
    import n3_kontur as K3
from felles import *
KAT = '/mnt/user-data/uploads/petroglyf.iverfinne.no/database/helleristninger/sources/shfa_full/catalog_all.jsonl'
PER = {}
for l in open(KAT):
    r = json.loads(l); p = {t['english_translation'] for t in r.get('motif_tags') or [] if re.match(r'Ship \(Boat\) Per\.', t.get('english_translation', ''))}
    PER[r['source_id']] = p
n_per = np.array([len(PER.get(s, ())) for s in K3.src]); ein = n_per == 1
R = dict(skip=int(len(n_per)), med_periode=int((n_per > 0).sum()), med_ein_periode=int(ein.sum()))
LL = ('Bohuslän', 'Mälardalen', 'Östergötland', 'Søraust', 'Østfold', 'anna')
R['ein_periode_per_landskap'] = {L: dict(collections.Counter(next(iter(PER[s])) for s, e, l in zip(K3.src, ein, K3.LS) if e and l == L)) for L in LL}
R['med_periode_per_landskap'] = {L: int(((n_per > 0) & (K3.LS == L)).sum()) for L in LL}
R['med_ein_periode_per_landskap'] = {L: int((ein & (K3.LS == L)).sum()) for L in LL}
print(json.dumps(R, ensure_ascii=False, indent=1))
json.dump(R, open(UT / 'n5_resultat.json', 'w'), indent=1, ensure_ascii=False)
