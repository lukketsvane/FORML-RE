"""V3b: spreiinga innan berget som funksjon av kopifeilen, for kvar lære. Samanlikna med den sanne spreiinga i korpuset
(observert minus registratorfeil) og med feilen til ein registrator som kalkerer same skip. Svermen òg utan handa og utan nyskaping:
den mest velviljuge versjonen, der spreiinga berre kjem av kopifeilen."""
import sys, json; sys.path.insert(0, '/home/claude/utf')
from l_modell import *
V3 = json.load(open(UT / 'v3_resultat.json'))
SIGMA = [0.0025, 0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.0471, 0.07]
KURVER = [('sverm', 25, 0.0, 0.0015, 0.002), ('sverm', 300, 0.0, 0.0015, 0.002), ('sverm', 25, 0.0, 0.0, 0.002), ('sverm', 25, 0.0, 0.0, 0.0), ('sverm', 300, 0.0, 0.0, 0.0),
          ('attraksjon', 25, 0.2, 0.0015, 0.002), ('innstiging', 25, 0.2, 0.0015, 0.002), ('innstiging', 25, 0.4, 0.0015, 0.002)]
def kjor(laere, r, g, hand, eps, s_rho, n=4):
    P['g'] = g; P['hand'] = hand; P['eps'] = eps; sp, mu, null = [], [], []
    for s in range(n):
        k = Kyst(laere, 100 + s, r=r); sg = np.array(SIG.get(laere, P['sig']), float).copy(); sg[1] = s_rho; k.sig = sg; k.kjor(P['T0'])
        b = k.buf[..., 1]; sp.append(np.median(b.std(1, ddof=1))); mu.append(b.mean()); null.append((b < 0.01).mean())
    return float(np.mean(sp)), float(np.mean(mu)), float(np.mean(null))
R = {'sigma': SIGMA, 'maal': V3['maal'], 'registrator': V3['registrator'], 'kurve': []}
for laere, r, g, hand, eps in KURVER:
    rad = dict(laere=laere, r=r, g=g, hand=hand, eps=eps, spreiing=[], snitt=[], null=[])
    for s in SIGMA:
        a, b, c = kjor(laere, r, g, hand, eps, s); rad['spreiing'].append(a); rad['snitt'].append(b); rad['null'].append(c)
    R['kurve'].append(rad)
    print(f'{laere:10s} r{r:3d} g{g:.1f} hand {hand:.4f} eps {eps:.3f} | spreiing ' + ' '.join(f'{x:.3f}' for x in rad['spreiing']) + ' | snitt ρ ' + ' '.join(f'{x:.2f}' for x in rad['snitt']), flush=True)
json.dump(R, open(UT / 'v3b_resultat.json', 'w'), indent=1, ensure_ascii=False)
