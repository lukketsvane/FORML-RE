"""S2: finn same figur i to ulike dokumentasjonar av same berg. Topunkts-RANSAC for likskapstransform mellom ark,
med kontroll: spegla hypotesar og ark frå ulike berg skal ikkje gje treff."""
import sys, re, json, pickle, collections, itertools; sys.path.insert(0, '/home/claude/utf')
from felles import *

def raa(s):
    m = re.findall(r'([A-Za-zÅÄÖåäöØøÆæ\-]+(?: [A-Za-zÅÄÖåäöØøÆæ\-]+)?) (\d+:\d+)', s)
    return (m[-1][0].split()[-1] + ' ' + m[-1][1]) if m else None
def geom(s):
    M = np.array([[m[0], m[2] + 50 * m[1], m[3] + 50 * m[1], 92 * m[1]] for m in s['members']], float).reshape(-1, 4)
    ii = M[:, 0].astype(int); ak = np.array([akse(i) for i in ii]).reshape(-1, 2)
    return ii, M[:, 1] + 1j * M[:, 2], M[:, 3], ak[:, 0], ak[:, 1]

_TH = {}
def akse(i):
    """hovudakse (radianar, mod pi) og langstrekt-mål frå silhuetten"""
    if i not in _TH:
        m = rast(i, 64); ys, xs = np.nonzero(m)
        if len(xs) < 8: _TH[i] = (0.0, 1.0)
        else:
            P = np.c_[xs, ys].astype(float); P -= P.mean(0); ev, V = np.linalg.eigh(np.cov(P.T)); _TH[i] = (float(np.arctan2(V[1, 1], V[0, 1])), float(np.sqrt(ev[1] / max(ev[0], 1e-9))))
    return _TH[i]
def vdiff(a, b): return np.abs((a - b + np.pi / 2) % np.pi - np.pi / 2)

def match(zA, LA, zB, LB, thA, eA, thB, eB, spegl=False, topp=14, tol=0.2, st=1.3, vt=np.radians(25), el=1.6):
    """beste likskapstransform A→B; krev at posisjon, storleik og (for langstrekte figurar) retning stemmer"""
    if spegl: zA = np.conj(zA); thA = -thA
    ia = np.argsort(-LA)[:topp]; ib = np.argsort(-LB)[:topp]; best = (0, [], None, None)
    if len(ia) < 2 or len(ib) < 2: return best
    I, J = np.array([(i, j) for i in ia for j in ia if i != j]).T; K, Lk = np.array([(k, l) for k in ib for l in ib if k != l]).T
    da = (zA[I] - zA[J])[:, None]; db = (zB[K] - zB[Lk])[None]; ok0 = np.abs(da) > 1e-6
    al = np.where(ok0, db / np.where(ok0, da, 1), 0); s = np.abs(al); rot = np.angle(al)
    r1 = (LB[K][None] / LA[I][:, None]) / (s + 1e-12); r2 = (LB[Lk][None] / LA[J][:, None]) / (s + 1e-12)
    ok = ok0 & (r1 > 1 / st) & (r1 < st) & (r2 > 1 / st) & (r2 < st)
    for (p, q) in ((I, K), (J, Lk)):
        lang = (eA[p][:, None] > el) & (eB[q][None] > el); ok &= ~lang | (vdiff(thB[q][None] - thA[p][:, None], rot) < vt)
    hi, hk = np.nonzero(ok)
    if len(hi) == 0: return best
    A = al[hi, hk]; Bt = zB[K[hk]] - A * zA[I[hi]]; lang = (eA[:, None] > el) & (eB[None] > el); dth = thB[None] - thA[:, None]
    for s0 in range(0, len(A), 3000):
        a = A[s0:s0 + 3000]; b = Bt[s0:s0 + 3000]
        Z = a[:, None] * zA[None] + b[:, None]
        D = np.abs(Z[:, :, None] - zB[None, None]); R = LB[None, None] / (np.abs(a)[:, None, None] * LA[None, :, None])
        good = (D < tol * LB[None, None]) & (R > 1 / (st + 0.1)) & (R < st + 0.1) & (~lang[None] | (vdiff(dth[None], np.angle(a)[:, None, None]) < vt * 1.2))
        cnt = np.minimum(good.any(2).sum(1), good.any(1).sum(1)); m = int(cnt.argmax())
        if cnt[m] > best[0]:
            g = good[m]; Dm = np.where(g, D[m], np.inf); pairs = []; used = set()
            for x in np.argsort(Dm.min(1)):
                y = int(Dm[x].argmin())
                if np.isfinite(Dm[x, y]) and y not in used: pairs.append((int(x), y)); used.add(y)
            best = (len(pairs), pairs, complex(a[m]), complex(b[m]))
    return best

if __name__ == '__main__':
    key = [raa(s['site']) or s['site'] for s in SCENES]; G = collections.defaultdict(list)
    for n, k in enumerate(key): G[k].append(n)
    geo = {n: geom(s) for n, s in enumerate(SCENES) if s['members']}
    cand = [(a, b) for v in G.values() for a, b in itertools.combinations(v, 2) if a in geo and b in geo and SCENES[a]['source_id'] != SCENES[b]['source_id']
            and len(geo[a][0]) >= 3 and len(geo[b][0]) >= 3]
    print('arkpar same berg, ulik kjelde, minst 3 figurar kvar:', len(cand))
    res = []; nullsp = []
    for n, (a, b) in enumerate(cand):
        ia, zA, LA, tA, eA = geo[a]; ib, zB, LB, tB, eB = geo[b]
        k, pairs, al, be = match(zA, LA, zB, LB, tA, eA, tB, eB); res.append((a, b, k, [(int(ia[x]), int(ib[y])) for x, y in pairs], al, be))
        nullsp.append(match(zA, LA, zB, LB, tA, eA, tB, eB, spegl=True)[0])
    # null 2: ark frå ulike berg
    rng = np.random.default_rng(SEED + 71); ok = [n for n in geo if len(geo[n][0]) >= 3]; nullx = []
    sz = collections.Counter()
    for a, b in cand:
        na = len(geo[a][0]); nb = len(geo[b][0])
        for _ in range(1):
            c = int(rng.choice(ok)); t = 0
            while (key[c] == key[a] or abs(len(geo[c][0]) - nb) > max(2, nb // 4)) and t < 200: c = int(rng.choice(ok)); t += 1
            nullx.append(match(geo[a][1], geo[a][2], geo[c][1], geo[c][2], geo[a][3], geo[a][4], geo[c][3], geo[c][4])[0])
    k = np.array([r[2] for r in res]); nullsp = np.array(nullsp); nullx = np.array(nullx)
    for t in (3, 4, 5, 6, 8): print(f'treff ≥ {t}: ekte {(k >= t).sum()}  spegla {(nullsp >= t).sum()}  anna berg {(nullx >= t).sum()}')
    pickle.dump(dict(res=res, nullsp=nullsp, nullx=nullx, cand=cand), open(CACHE / 's2_par.pkl', 'wb'))
