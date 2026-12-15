"""Prøve 5, steg 2: rest med den frosne modellen (frosen5.json). Kalibreringssjekk ved 200, rest for Levin-blandingane med bootstrap."""
import json, numpy as np
from modell5 import rad, tilpass, spaa  # same formlar som ved valet
F = json.load(open('frosen5.json')); form = F['vald']; c0 = np.array(F['koeff']); cvr = F['cv_rmse_poeng'][form]
NS = [30, 50, 80, 120]; ALLE = NS + [200]; B = 4000; rng = np.random.default_rng(20261211)
D = {N: json.load(open(f'koyr5_{N}.json'))['conds'] for N in ALLE}
kal = {N: [np.array(c['rs']) for c in D[N] if c['fam']] for N in ALLE}
lev = {N: {c['name']: np.array(c['rs']) for c in D[N] if not c['fam']} for N in ALLE}
# 1. kalibreringssjekk ved 200
feil = [spaa(c0, r.mean(0), 200, form) - r.mean(0)[0] for r in kal[200]]
rmse200 = float(np.sqrt(np.mean(np.square(feil))) * 100)
# 2. bootstrap
def bm(r):
    return r[rng.integers(0, len(r), (B, len(r)))].mean(1)  # B x 5
kb = {N: [bm(r) for r in kal[N]] for N in NS}
lb = {N: {k: bm(r) for k, r in lev[N].items()} for N in ALLE}
rest = {k: {N: [] for N in ALLE} for k in lev[200]}
for b in range(B):
    cb = tilpass([(kb[N][i][b], N) for N in NS for i in range(19)], form)
    for k in rest:
        for N in ALLE:
            m = lb[N][k][b]; rest[k][N].append(m[0] - spaa(cb, m, N, form))
ut = {'form': form, 'cv_rmse': cvr, 'rmse200': rmse200, 'grense': 1.5 * cvr, 'kal_ok': rmse200 <= 1.5 * cvr, 'lev': {}}
x = np.log(np.array(ALLE) / 50)
for k in rest:
    ut['lev'][k] = {}
    pk = {N: lev[N][k].mean(0) for N in ALLE}
    for N in ALLE:
        a = np.array(rest[k][N]) * 100; p = (pk[N][0] - spaa(c0, pk[N], N, form)) * 100
        ut['lev'][k][N] = {'E': pk[N][0] * 100, 'spadd': spaa(c0, pk[N], N, form) * 100, 'rest': p, 'lo': float(np.quantile(a, .025)), 'hi': float(np.quantile(a, .975)),
                           'L': pk[N][1], 'dt': pk[N][2], 'dk': pk[N][3], 'dm': pk[N][4]}
    S = np.array([[rest[k][N][b] for N in ALLE] for b in range(B)]) * 100
    sl = np.polyfit(x, S.T, 1)[0]; p0 = np.polyfit(x, [ut['lev'][k][N]['rest'] for N in ALLE], 1)[0]
    ut['lev'][k]['stigning'] = {'s': float(p0), 'lo': float(np.quantile(sl, .025)), 'hi': float(np.quantile(sl, .975))}
ut['H5'] = bool(ut['kal_ok'] and all(ut['lev'][k][200]['lo'] <= 0 <= ut['lev'][k][200]['hi'] for k in rest))
# kalibreringsområde ved 200 (for å sjå ekstrapolering)
r200 = np.array([r.mean(0) for r in kal[200]]); ut['kal200_omr'] = {n: [float(r200[:, i].min()), float(r200[:, i].max())] for i, n in enumerate(['E', 'L', 'dt', 'dk', 'dm'])}
json.dump(ut, open('rest5.json', 'w'), indent=1)
print(f"form {form}  CV-RMSE {cvr:.3f}  RMSE ved 200 {rmse200:.3f}  grense {1.5*cvr:.3f}  kal_ok {ut['kal_ok']}")
for k in rest:
    print(k)
    for N in ALLE:
        r = ut['lev'][k][N]; print(f"  N={N:3d} E {r['E']:5.2f} spådd {r['spadd']:5.2f} rest {r['rest']:+.2f} [{r['lo']:+.2f}, {r['hi']:+.2f}]  dm {r['dm']:.3f}")
    s = ut['lev'][k]['stigning']; print(f"  stigning mot ln N {s['s']:+.2f} [{s['lo']:+.2f}, {s['hi']:+.2f}]")
print('H5 held' if ut['H5'] else 'H5 fall'); print('kalibreringsområde ved 200', ut['kal200_omr'])
