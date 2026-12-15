"""D1 del 4: lesbarheit. Gnidingar og RTI gir ofte flekkar, ikkje omriss. Mål lesbarheit (del av blekket i største bit, tal bitar, blekkdel),
lær grensene frå svart-kvitt-kalkeringane, og gjer samanlikninga på nytt berre med lesbare figurar."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from d1_samanlikn import dmean
from d1_klassar import prov
import d1_klassar as K
from l_modell import SP
G = pickle.load(open(CACHE / 'd1_grupper.pkl', 'rb')); K.G = G

def lesbar(X):
    out = []
    for x in X:
        b = (x > 0.5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
        a = st[1:, cv2.CC_STAT_AREA] if n > 1 else np.array([0]); tot = a.sum() + 1e-9
        big = (a >= 0.02 * tot).sum(); out.append((a.max() / tot, big, b.mean()))
    return np.array(out)
if __name__ == '__main__':
    t = 2.2; L = {g: lesbar(G[(g, t)]['X']) for g, tt in G if tt == t}
    ref = L['S bw']; lo = np.percentile(ref, 10, axis=0); hi = np.percentile(ref, 90, axis=0)
    print('bw-grenser: største bit ≥', lo[0].round(2), 'bitar ≤', hi[1], 'blekk ≤', hi[2].round(3))
    def ok(l): return (l[:, 0] >= lo[0]) & (l[:, 1] <= hi[1]) & (l[:, 2] <= hi[2])
    R = dict(grenser=dict(storste=float(lo[0]), bitar=float(hi[1]), blekk=float(hi[2])), del_lesbar={}, d={}, auc={})
    for g in L:
        m = ok(L[g]); R['del_lesbar'][g] = [int(m.sum()), int(len(m))]; print(g, 'lesbare', m.sum(), 'av', len(m))
        d = G[(g, t)]; G[(g + ' L', t)] = {k: (v[m] if isinstance(v, np.ndarray) and len(v) == len(m) else v) for k, v in d.items()}
    rng = np.random.default_rng(SEED + 21)
    def F(g): return np.c_[G[(g, t)]['kap'], G[(g, t)]['rho']]
    for a, b in [('S gn L', 'S bw L'), ('S rti L', 'S bw L'), ('N stein L', 'S gn L'), ('N stein L', 'S bw L'), ('N bronse rti L', 'S rti L'), ('N stein L', 'S rti L')]:
        R['d'][f'{a} | {b}'] = r = dmean(F(a), F(b), G[(a, t)]['site'], G[(b, t)]['site'], rng); print(a, '|', b, 'd', round(r['d'], 3), np.round(r['ki'], 3), r['nA'], r['nB'])
        R['auc'][f'{a} | {b}'] = r = prov((a, t), (b, t), nperm=150); print('   auc', round(r['auc'], 3), 'null95', round(r['null_95'], 3), 'p', round(r['p'], 3))
    for g in ['N stein L', 'S gn L', 'S bw L', 'S rti L']:
        f = F(g); print(g, 'snitt κ ρ', f.mean(0).round(3), 'median', np.median(f, 0).round(3))
    pickle.dump({k: v for k, v in G.items() if k[0].endswith(' L')}, open(CACHE / 'd1_lesbar.pkl', 'wb'))
    json.dump(R, open(UT / 'd1_lesbar.json', 'w'), indent=1, ensure_ascii=False)
