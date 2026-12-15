"""D1 del 6: er gnidinga blind, eller er utvalet berre lite? Trekk svart-kvitt-utval like store som RTI- og gnidingsgruppene
(same tal berg) og sjå kor ofte den positive kontrollen (aust mot Bohuslän) slår ut."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
import d1_klassar as K
from d1_klassar import prov
G = pickle.load(open(CACHE / 'd1_grupper.pkl', 'rb')); K.G = G; t = 2.2
def under(g, m, namn):
    d = G[(g, t)]; G[(namn, t)] = {k: (v[m] if isinstance(v, np.ndarray) and len(v) == len(m) else v) for k, v in d.items()}
def delar(g):
    r = reg[G[(g, t)]['ids']]
    return np.array(['Boglösa' in x or 'Södermanland' in x or 'Uppland' in x or 'Gåsinge' in x or 'Östergötland' in x for x in r]), np.array(['Bohuslän' in x for x in r])
au, bo = delar('S bw'); s = G[('S bw', t)]['site']
rng = np.random.default_rng(SEED + 41); R = {}
for mal in ['S rti', 'S gn']:
    a2, b2 = delar(mal); na, nb = a2.sum(), b2.sum(); sa, sb = len(np.unique(G[(mal, t)]['site'][a2])), len(np.unique(G[(mal, t)]['site'][b2]))
    res = []
    for k in range(25):
        ua = rng.choice(np.unique(s[au]), sa, replace=False); ub = rng.choice(np.unique(s[bo]), sb, replace=False)
        ia = np.nonzero(au & np.isin(s, ua))[0]; ib = np.nonzero(bo & np.isin(s, ub))[0]
        ia = rng.choice(ia, min(na, len(ia)), replace=False); ib = rng.choice(ib, min(nb, len(ib)), replace=False)
        ma = np.zeros(len(s), bool); ma[ia] = True; mb = np.zeros(len(s), bool); mb[ib] = True
        under('S bw', ma, 'pa'); under('S bw', mb, 'pb'); r = prov(('pa', t), ('pb', t), nperm=100, seed=100 + k); res.append((r['auc'], r['p']))
    res = np.array(res); R[mal] = dict(n=[int(na), int(nb)], berg=[sa, sb], auc_median=float(np.median(res[:, 0])), del_p05=float((res[:, 1] <= 0.05).mean()))
    print(mal, R[mal])
json.dump(R, open(UT / 'd1_styrke_kontroll.json', 'w'), indent=1, ensure_ascii=False)
