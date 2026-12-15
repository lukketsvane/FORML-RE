"""Prøve 5, steg 1: vel modell berre på kalibreringa (CV med éin storleik ute) og frys han.
Les berre kalibreringsvilkåra (fam = true). Sjå forehandsregistrering-modellen.md."""
import json, hashlib, numpy as np
NS = [30, 50, 80, 120]
def rad(m, N, form):
    E, L, dt, dk, dm = m; v = np.log(N / 50)
    x = [1, L, dt, dk, dm, v] if form in ('F1', 'F2') else [1, L, L * L, dt, dt * dt, dk, dm, v]
    if form in ('F2', 'F4'): x += [L * v, dt * v, dk * v, dm * v]
    return x
def tilpass(rader, form):
    X = np.array([rad(m, N, form) for m, N in rader]); y = np.array([m[0] for m, N in rader])
    return np.linalg.lstsq(X, y, rcond=None)[0]
spaa = lambda c, m, N, form: float(np.dot(rad(m, N, form), c))
if __name__ == "__main__":
    kal = {}
    for N in NS:
        d = json.load(open(f'koyr5_{N}.json'))
        kal[N] = [np.array(c['rs']).mean(0) for c in d['conds'] if c['fam']]
        assert len(kal[N]) == 19
    FORMER = ['F1', 'F2', 'F3', 'F4']; LEDD = {'F1': 6, 'F2': 10, 'F3': 8, 'F4': 12}
    cv = {}
    for f in FORMER:
        feil = []
        for ute in NS:
            c = tilpass([(m, N) for N in NS if N != ute for m in kal[N]], f)
            feil += [spaa(c, m, ute, f) - m[0] for m in kal[ute]]
        cv[f] = float(np.sqrt(np.mean(np.square(feil))) * 100)
    best = min(cv.values())
    kand = sorted([f for f in FORMER if cv[f] <= best + 0.05], key=lambda f: LEDD[f])
    vald = kand[0]
    c = tilpass([(m, N) for N in NS for m in kal[N]], vald)
    ut = {'vald': vald, 'cv_rmse_poeng': cv, 'koeff': c.tolist(), 'ledd': LEDD[vald]}
    s = json.dumps(ut, indent=1); open('frosen5.json', 'w').write(s)
    print(s); print('sha256', hashlib.sha256(s.encode()).hexdigest())
