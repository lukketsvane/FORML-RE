"""D1 del 2: grupper nord/sør × medium, d mellom gjennomsnitt i normalisert (κ, ρ) med bootstrap over berg."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from d1_annan_baat import rett, gruppe, blur, REF, SK
from l_modell import SP

NORD = lat > 62
def maske(namn):
    ba = (cls == 'bronze_age_ship') & keep; sa = (cls == 'stone_age_boat') & keep
    return {'N stein': sa, 'N bronse gn': ba & NORD & (med == 'rubbing_frottage'), 'N bronse rti': ba & NORD & (med == 'rti_3d'),
            'S gn': ba & ~NORD & (med == 'rubbing_frottage'), 'S rti': ba & ~NORD & (med == 'rti_3d')}[namn]

def filt(ids):
    inkf = np.array([(rast(i, 64) > 0).mean() for i in ids]); return ids[(inkf > 0.03) & (inkf < 0.5)]

def dmean(A, B, sa, sb, rng, nbs=2000):
    FA, FB = A / SP, B / SP; ua, ia = np.unique(sa, return_inverse=True); ub, ib = np.unique(sb, return_inverse=True)
    d0 = float(np.linalg.norm(FA.mean(0) - FB.mean(0))); bs = []
    ga = [FA[ia == k] for k in range(len(ua))]; gb = [FB[ib == k] for k in range(len(ub))]
    for _ in range(nbs):
        a = np.concatenate([ga[k] for k in rng.integers(len(ga), size=len(ga))]); b = np.concatenate([gb[k] for k in rng.integers(len(gb), size=len(gb))])
        bs.append(np.linalg.norm(a.mean(0) - b.mean(0)))
    return dict(d=d0, ki=[float(np.percentile(bs, 5)), float(np.percentile(bs, 95))], nA=len(A), nB=len(B), bergA=len(ua), bergB=len(ub))

if __name__ == '__main__':
    rng = np.random.default_rng(SEED + 11); G = {}
    for t in (2.2, 1.6):
        for g in ['N stein', 'N bronse gn', 'N bronse rti', 'S gn', 'S rti']:
            r = rett(filt(np.where(maske(g))[0]), t); r['site'] = site[r['ids']]; r['reg'] = reg[r['ids']]; G[(g, t)] = r
            print(t, g, len(r['ids']))
    S = dict(ids=SK['ids'], kap=SK['kap'].astype(float), rho=SK['rho'].astype(float), X=SK['X'].astype(np.float32))
    S['site'] = site[S['ids']]; sb = ~NORD[S['ids']]
    for k in ('ids', 'kap', 'rho', 'X', 'site'): S[k] = S[k][sb]
    G[('S bw', 2.2)] = S
    pickle.dump(G, open(CACHE / 'd1_grupper.pkl', 'wb'))
    def F(g, t=2.2): return np.c_[G[(g, t)]['kap'], G[(g, t)]['rho']]
    def st(g, t=2.2): return G[(g, t)]['site']
    R = dict(sentrum={}, d={})
    for g, t in G:
        f = np.c_[G[(g, t)]['kap'], G[(g, t)]['rho']]
        R['sentrum'][f'{g} {t}'] = dict(n=len(f), berg=int(len(np.unique(G[(g, t)]['site']))), snitt=f.mean(0).tolist(), median=np.median(f, 0).tolist(),
            hjorne=float(np.mean((np.abs(f[:, 0] - 0.032) < 0.035) & (np.abs(f[:, 1] - 0.238) < 0.07))))
    par = [('S gn', 'S bw'), ('S rti', 'S bw'), ('N stein', 'S gn'), ('N bronse gn', 'S gn'), ('N bronse rti', 'S rti'),
           ('N stein', 'N bronse gn'), ('N stein', 'S bw')]
    for t in (2.2, 1.6):
        for a, b in par:
            bt = 2.2 if b == 'S bw' else t
            R['d'][f'{a} | {b} | {t}'] = dmean(F(a, t), F(b, bt), st(a, t), st(b, bt), rng)
    json.dump(R, open(UT / 'd1_resultat.json', 'w'), indent=1, ensure_ascii=False)
    for k, v in R['sentrum'].items(): print(k, v)
    for k, v in R['d'].items(): print(k, round(v['d'], 3), np.round(v['ki'], 3), v['nA'], v['nB'], v['bergA'], v['bergB'])
