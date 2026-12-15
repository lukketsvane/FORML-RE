"""S3: frå arkpar til figurpar. Minste kvadrat-tilpassing av likskapstransformen på treffa, strengare krav (rest < 0,12 L),
null frå ark på andre berg. Kvart figurpar får stempel frå DEI ANDRE para på same arkpar (utelat-éin), så utvalet
ikkje heng på kor like dei to teikningane av figuren sjølv er."""
import sys, pickle, collections, itertools; sys.path.insert(0, '/home/claude/utf')
from felles import *
from s2_par import raa, geom, match, vdiff
from s2b_par import norm, kor

def finpuss(gA, gB, al, be, tol=0.12, st=1.35, vt=np.radians(30), el=1.6):
    iA, zA, LA, tA, eA = gA; iB, zB, LB, tB, eB = gB
    pairs = []
    for it in range(3):
        Z = al * zA + be; D = np.abs(Z[:, None] - zB[None]); R = LB[None] / (abs(al) * LA[:, None])
        lang = (eA[:, None] > el) & (eB[None] > el)
        good = (D < tol * LB[None]) & (R > 1 / st) & (R < st) & (~lang | (vdiff(tB[None] - tA[:, None], np.angle(al)) < vt))
        Dm = np.where(good, D / LB[None], np.inf); pairs = []; used = set()
        for x in np.argsort(Dm.min(1)):
            y = int(Dm[x].argmin())
            if np.isfinite(Dm[x, y]) and y not in used: pairs.append((int(x), y)); used.add(y)
        if len(pairs) < 2: break
        a = zA[[p[0] for p in pairs]]; b = zB[[p[1] for p in pairs]]; am, bm = a.mean(), b.mean()
        al = ((b - bm) * np.conj(a - am)).sum() / (np.abs(a - am) ** 2).sum(); be = bm - al * am
    res = [float(abs(al * zA[x] + be - zB[y]) / LB[y]) for x, y in pairs]
    return pairs, al, be, res

if __name__ == '__main__':
    P = pickle.load(open(CACHE / 's2_par.pkl', 'rb')); geo = {n: geom(s) for n, s in enumerate(SCENES) if s['members']}
    key = [raa(s['site']) or s['site'] for s in SCENES]
    def tell(lst):
        out = []
        for a, b, al, be in lst:
            if al is None: out.append(0); continue
            out.append(len(finpuss(geo[a], geo[b], al, be)[0]))
        return np.array(out)
    ekte = [(a, b, al, be) for a, b, k, pr, al, be in P['res'] if k >= 3]
    kE = tell(ekte)
    # null: same framgangsmåte mot ark frå andre berg med om lag like mange figurar
    rng = np.random.default_rng(SEED + 81); ok = [n for n in geo if len(geo[n][0]) >= 3]; nul = []
    for a, b, k, pr, al, be in P['res']:
        nb = len(geo[b][0]); c = int(rng.choice(ok)); t = 0
        while (key[c] == key[a] or abs(len(geo[c][0]) - nb) > max(2, nb // 4)) and t < 200: c = int(rng.choice(ok)); t += 1
        k2, pr2, al2, be2 = match(*geo[a][1:3], *geo[c][1:3], geo[a][3], geo[a][4], geo[c][3], geo[c][4])
        nul.append(len(finpuss(geo[a], geo[c], al2, be2)[0]) if k2 >= 3 else 0)
    nul = np.array(nul)
    for t in (4, 5, 6, 7): print(f'etter finpuss, treff ≥ {t}: ekte {(kE >= t).sum()}  anna berg {(nul >= t).sum()}')
    pickle.dump(dict(ekte=ekte, kE=kE, nul=nul), open(CACHE / 's3_finpuss.pkl', 'wb'))
