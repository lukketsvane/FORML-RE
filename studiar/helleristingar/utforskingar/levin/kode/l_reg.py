"""L7 Registratoren. Er to berg likare når dei er dokumenterte i same bolk i arkivet (nær kjelde-id i SHFA), og kor mykje
gjer avstanden? Ulikskap mellom berg = kvadrert avstand mellom snitta i silhuetten, med variansen innan berg trekt frå."""
import json
from felles import *
from l_data import inv, nsh, D, ids, PC

S = inv.max() + 1; ok = np.nonzero(nsh >= 2)[0]
sc_of = np.full(N, -1)
for n, s in enumerate(SCENES):
    for m in s['members']: sc_of[int(m[0])] = n
sid = np.array([int(x) if x.isdigit() else -1 for x in (SCENES[sc_of[i]]['source_id'].split('_')[-1] for i in ids)])
ssid = np.array([np.median(sid[(inv == k) & (sid >= 0)]) if ((inv == k) & (sid >= 0)).any() else np.nan for k in range(S)])
mu = np.array([PC[inv == k].mean(0) for k in range(S)]); v = np.array([PC[inv == k].var(0, ddof=1).sum() if nsh[k] > 1 else np.nan for k in range(S)])
ok = ok[np.isfinite(ssid[ok])]
GB = [0, 1, 2, 5, 10, 20, 50, 100, 200, 1e9]; SB = [0, 50, 200, 1000, 5000, 1e9]

def stat(sites):
    i, j = np.triu_indices(len(sites), 1); a, b = sites[i], sites[j]; keep = a != b; a, b = a[keep], b[keep]
    d2 = ((mu[a] - mu[b]) ** 2).sum(1) - v[a] / nsh[a] - v[b] / nsh[b]; ref = d2.mean()
    geo = D[a, b]; ds = np.abs(ssid[a] - ssid[b])
    g = [d2[(geo >= x) & (geo < y)].mean() / ref for x, y in zip(GB[:-1], GB[1:])]
    s_all = [d2[(ds >= x) & (ds < y)].mean() / ref for x, y in zip(SB[:-1], SB[1:])]
    far = geo > 20; s_far = [d2[far & (ds >= x) & (ds < y)].mean() / ref for x, y in zip(SB[:-1], SB[1:])]
    n_g = [int(((geo >= x) & (geo < y)).sum()) for x, y in zip(GB[:-1], GB[1:])]; n_s = [int((far & (ds >= x) & (ds < y)).sum()) for x, y in zip(SB[:-1], SB[1:])]
    return np.array(g), np.array(s_all), np.array(s_far), n_g, n_s

if __name__ == '__main__':
    g0, sa0, sf0, ng, ns = stat(ok); rng = np.random.default_rng(SEED + 7); BG, BSA, BSF = [], [], []
    for _ in range(300):
        r = stat(rng.choice(ok, len(ok))); BG.append(r[0]); BSA.append(r[1]); BSF.append(r[2])
    q = lambda B: np.nanpercentile(np.array(B), [5, 95], 0).tolist()
    R = dict(avstand_km=GB[:-1], avstand=g0.tolist(), avstand_ki=q(BG), par_avstand=ng, bolk=SB[:-1], bolk_alle=sa0.tolist(), bolk_alle_ki=q(BSA),
             bolk_over_20km=sf0.tolist(), bolk_over_20km_ki=q(BSF), par_bolk_over_20km=ns, berg=int(len(ok)))
    json.dump(R, open(UT / 'l7_resultat.json', 'w'), indent=1); print(json.dumps(R, indent=1))
