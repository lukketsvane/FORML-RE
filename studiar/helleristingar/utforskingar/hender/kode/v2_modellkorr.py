"""V2: modellkysten får same korrelogram som berget. Etter innsving blir kvart skip som blir hogge, teke vare på i T steg (tidsdjupn).
Par på same stad og på stader i avstandsbolkar, med tider trekte innan eit vindauge W. Korrelasjon av avvik frå snittet av alle skip.
Lærene og drag g og lyskjegle r blir skanna; støyen er den kalibrerte for kvar lære (korrelasjonane er om lag skalafrie)."""
import sys, json, time; sys.path.insert(0, '/home/claude/utf')
from l_modell import *
BOLK = [(0, 0), (4, 11), (11, 26), (26, 60), (60, 150), (150, 400)]
BN = ['same stad', '5–10 km', '10–25 km', '25–60 km', '60–150 km', 'over 150 km']
def kjor(laere, r, g, seed, T=600, W=(10, 100, 600), npar=4000):
    P['g'] = g; k = Kyst(laere, seed, r=r); k.kjor(P['T0'])
    rec = np.zeros((T, P['M'], 2))
    for t in range(T): k.steg(); rec[t] = k.buf[:, (k.t - 1) % P['K']]
    Zr = (rec - rec.reshape(-1, 2).mean(0)) / SP; var = (Zr.reshape(-1, 2) ** 2).mean(0)
    d = np.abs(k.x[:, None] - k.x[None]); rng = np.random.default_rng(seed + 11); out = {}
    for w in W:
        rs = []
        for lo, hi in BOLK:
            A, B = np.nonzero((d >= lo) & (d <= hi) & ((lo > 0) | (np.eye(len(d)) > 0))) if lo > 0 else np.nonzero(np.eye(len(d)) > 0)
            if len(A) == 0: rs.append([np.nan, np.nan]); continue
            q = rng.integers(0, len(A), npar); t0 = rng.integers(0, T - w + 1, npar); t1 = t0 + rng.integers(0, w, npar); t2 = t0 + rng.integers(0, w, npar)
            if lo == 0: t2 = np.where(t2 == t1, (t2 + 1 - t0) % w + t0, t2)         # ikkje same skip
            rs.append(((Zr[t1, A[q]] * Zr[t2, B[q]]).mean(0) / var).tolist())
        out[w] = rs
    sd_inn = np.median(k.buf.std(1, ddof=1), 0)
    return out, sd_inn
if __name__ == '__main__':
    t0 = time.time(); R = {'bolkar': BN, 'res': []}
    oppsett = [('sverm', r, 0.0) for r in (2, 10, 25, 60, 300)] + [('innstiging', r, g) for r in (2, 25, 300) for g in (0.05, 0.1, 0.2, 0.4, 0.7)] + \
              [('attraksjon', r, 0.2) for r in (2, 25, 300)] + [('to former', r, 0.2) for r in (2, 25, 300)]
    for laere, r, g in oppsett:
        res = [kjor(laere, r, g, s) for s in range(4)]
        rr = {w: np.nanmean([x[0][w] for x in res], 0) for w in res[0][0]}; sd = np.mean([x[1] for x in res], 0)
        R['res'].append(dict(laere=laere, r=r, g=g, korr={str(w): v.tolist() for w, v in rr.items()}, sd_inn=sd.tolist()))
        print(f'{laere:11s} r {r:4d} g {g:.2f} | sd innan {np.round(sd, 3)} | ρ: ' + ' | '.join(f'W{w}: ' + ' '.join(f'{v[1]:+.2f}' for v in rr[w]) for w in (10, 600)), flush=True)
    json.dump(R, open(UT / 'v2_resultat.json', 'w'), indent=1, ensure_ascii=False); print('tid', round(time.time() - t0))
