"""D1 del 5: positiv kontroll. Skil Boglösa (Uppland/Södermanland) seg frå Bohuslän i svart-kvitt, og i RTI? Ser RTI og gniding
ein regional skilnad som kalkeringa ser, er instrumentet ikkje blindt."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from d1_samanlikn import dmean
from d1_klassar import prov
import d1_klassar as K
G = pickle.load(open(CACHE / 'd1_grupper.pkl', 'rb')); K.G = G; t = 2.2
def under(g, m, namn):
    d = G[(g, t)]; G[(namn, t)] = {k: (v[m] if isinstance(v, np.ndarray) and len(v) == len(m) else v) for k, v in d.items()}
R = {}
for g in ['S bw', 'S rti', 'S gn']:
    r = reg[G[(g, t)]['ids']]
    bog = np.array(['Boglösa' in x or 'Södermanland' in x or 'Uppland' in x or 'Gåsinge' in x for x in r])
    ost = np.array(['Östergötland' in x for x in r])
    boh = np.array(['Bohuslän' in x for x in r])
    for nm, m in (('aust', bog | ost), ('bohus', boh)): under(g, m, f'{g} {nm}')
    print(g, 'aust', (bog | ost).sum(), 'bohus', boh.sum())
    a, b = f'{g} aust', f'{g} bohus'
    F = lambda x: np.c_[G[(x, t)]['kap'], G[(x, t)]['rho']]
    rng = np.random.default_rng(SEED + 31)
    R[g] = dict(d=dmean(F(a), F(b), G[(a, t)]['site'], G[(b, t)]['site'], rng), auc=prov((a, t), (b, t), nperm=150),
                snitt_aust=F(a).mean(0).tolist(), snitt_bohus=F(b).mean(0).tolist())
    print(g, 'd', round(R[g]['d']['d'], 3), np.round(R[g]['d']['ki'], 3), 'auc', round(R[g]['auc']['auc'], 3), 'null95', round(R[g]['auc']['null_95'], 3), 'p', round(R[g]['auc']['p'], 3), np.round(F(a).mean(0), 3), np.round(F(b).mean(0), 3))
json.dump(R, open(UT / 'd1_kontroll.json', 'w'), indent=1, ensure_ascii=False)
