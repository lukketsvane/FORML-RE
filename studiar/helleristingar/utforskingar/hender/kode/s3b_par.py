"""S3b: endeleg parliste. Godkjenn arkpar med (≥5 treff, rest<0,12 L) eller (≥6 treff, rest<0,2 L); utelat-éin-stempel per figurpar."""
import sys, pickle, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *
from s2_par import raa, geom, match
from s2b_par import kor
from s3_par import finpuss
P = pickle.load(open(CACHE / 's2_par.pkl', 'rb')); geo = {n: geom(s) for n, s in enumerate(SCENES) if s['members']}
key = [raa(s['site']) or s['site'] for s in SCENES]
def godkjenn(gA, gB, al, be):
    p1, a1, b1, r1 = finpuss(gA, gB, al, be, tol=0.12); p2, a2, b2, r2 = finpuss(gA, gB, al, be, tol=0.2)
    if len(p2) >= 6: return p2, a2, b2, r2
    if len(p1) >= 5: return p1, a1, b1, r1
    return None
if __name__ == '__main__':
    rng = np.random.default_rng(SEED + 91); ok = [n for n in geo if len(geo[n][0]) >= 3]; rows = []; nA = 0; nN = 0
    for a, b, k, pr, al, be in P['res']:
        if k < 3: continue
        g = godkjenn(geo[a], geo[b], al, be)
        c = int(rng.choice(ok)); t = 0; nb = len(geo[b][0])
        while (key[c] == key[a] or abs(len(geo[c][0]) - nb) > max(2, nb // 4)) and t < 200: c = int(rng.choice(ok)); t += 1
        k2, pr2, al2, be2 = match(*geo[a][1:3], *geo[c][1:3], geo[a][3], geo[a][4], geo[c][3], geo[c][4])
        if k2 >= 3 and godkjenn(geo[a], geo[c], al2, be2) is not None: nN += 1
        if g is None: continue
        nA += 1; pairs, al, be, res = g; ia, ib = geo[a][0], geo[b][0]; rot = float(np.angle(al))
        ks = [kor(int(ia[x]), int(ib[y]), rot) for x, y in pairs]
        for n, ((x, y), r) in enumerate(zip(pairs, res)):
            andre = np.array(ks[:n] + ks[n + 1:])
            rows.append(dict(a=int(ia[x]), b=int(ib[y]), sa=a, sb=b, k=len(pairs), rot=rot, skala=float(abs(al)), rest=r, kor=ks[n],
                             andre_median=float(np.median(andre)), andre_maks=float(andre.max()), andre_del98=float((andre > 0.98).mean())))
    for r in rows:
        r['slag'] = 'same teikning' if r['andre_median'] >= 0.985 else ('uavhengig' if (r['andre_del98'] == 0 and r['andre_median'] < 0.93) else 'uklar')
    print('godkjende arkpar', nA, '| null (anna berg)', nN, '| figurpar', len(rows))
    print(collections.Counter(r['slag'] for r in rows))
    print('arkpar per slag', {s: len(set((r['sa'], r['sb']) for r in rows if r['slag'] == s)) for s in ('same teikning', 'uklar', 'uavhengig')})
    print('medium uavhengige', collections.Counter(tuple(sorted((med[r['a']][:3], med[r['b']][:3]))) for r in rows if r['slag'] == 'uavhengig'))
    print('klasse uavhengige', collections.Counter(cls[r['a']] for r in rows if r['slag'] == 'uavhengig').most_common(6))
    print('land uavhengige', collections.Counter(ctry[r['a']] for r in rows if r['slag'] == 'uavhengig'), 'berg', len(set(key[r['sa']] for r in rows if r['slag'] == 'uavhengig')))
    pickle.dump(rows, open(CACHE / 's3_figurpar.pkl', 'wb'))
