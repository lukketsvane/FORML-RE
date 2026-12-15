"""U3 Tre lærer i maskina. To kystar utan kontakt, kvar med 40 berg. Kvar ny figur kopierer ein eldre figur innan
lyskjegla r (km) på same kyst, med støy, og handa dreg mot billegare form. Tre lærer skil seg berre i kva som dreg i tillegg:
sverm (ingenting), attraksjon (det lokale førebiletet, båten på kysten) og innstiging (same form F* på båe kystar).
Avgjerande prøve: båtane på dei to kystane er ulike. Kontroll: båtane er like."""
import sys, json; sys.path.insert(0, '/home/claude/utf')
from felles import *

KE = np.linspace(-0.10, 0.25, 8); RE = np.linspace(0.0, 0.50, 8)
LO = np.array([KE[0], RE[0]]); HI = np.array([KE[-1], RE[-1]])
BAAT_A = np.array([0.03, 0.24])          # hjørnet målt i U2 (median κ, ρ)
BAAT_B = np.array([0.00, 0.06])          # tenkt anna båt: låg og flat
FSTJ = np.array([0.03, 0.24])            # tenkt innstigande form, same stad som båt A
P = dict(M=40, kyst=300.0, T=500, per=3, r=25.0, eps=0.02, sig=np.array([0.010, 0.016]), g=0.20, hand=0.004, n0=10)

def kjor(laere, ulike=True, seed=0, spor=False):
    rng = np.random.default_rng(SEED + seed)
    pos = {k: np.sort(rng.uniform(0, P['kyst'], P['M'])) for k in 'AB'}
    figs = {k: [] for k in 'AB'}                      # (stad, κ, ρ, tid)
    for k in 'AB':
        for _ in range(P['n0']): s = rng.integers(P['M']); th = rng.uniform(LO, HI); figs[k].append((s, th[0], th[1], 0))
    mal = {'A': BAAT_A, 'B': BAAT_B if ulike else BAAT_A}
    bilete = []
    for t in range(1, P['T'] + 1):
        for k in 'AB':
            F = np.array(figs[k]); sp = pos[k][F[:, 0].astype(int)]
            for _ in range(P['per']):
                s = rng.integers(P['M']); x = pos[k][s]; nær = np.nonzero(np.abs(sp - x) <= P['r'])[0]
                if len(nær) == 0 or rng.random() < P['eps']: th = rng.uniform(LO, HI)
                else: th = F[rng.choice(nær), 1:3].copy()
                if laere == 'attraksjon': th += P['g'] * (mal[k] - th)
                elif laere == 'innstiging': th += P['g'] * (FSTJ - th)
                th += P['hand'] * np.array([-np.sign(th[0]) * 0.5, -1.0])       # handa: rett kjøl og låg stamn er billegast
                th += rng.normal(0, P['sig']); th = np.clip(th, LO, HI - 1e-6)
                figs[k].append((s, th[0], th[1], t))
        if spor and t % 4 == 0: bilete.append({k: np.array(figs[k])[-240:, 1:3].copy() for k in 'AB'})
    out = {k: np.array(figs[k]) for k in 'AB'}
    return (out, pos, bilete) if spor else (out, pos)

def mål(F, pos):
    A, B = F['A'], F['B']; sa, sb = A[-300:, 1:3], B[-300:, 1:3]
    d_ab = float(np.linalg.norm((sa.mean(0) - sb.mean(0)) / (HI - LO)))
    # ulikskap mot avstand på kyst A, siste 300 figurar
    X = A[-300:]; xs = pos['A'][X[:, 0].astype(int)]; th = X[:, 1:3] / (HI - LO)
    iu = np.triu_indices(len(X), 1); dk = np.abs(xs[:, None] - xs[None])[iu]; df = np.linalg.norm(th[:, None] - th[None], axis=2)[iu]
    bins = np.array([0, 5, 15, 30, 60, 120, 300]); cur = [float(df[(dk >= a) & (dk < b)].mean()) for a, b in zip(bins[:-1], bins[1:])]
    return d_ab, cur, sa.mean(0).tolist(), sb.mean(0).tolist()

if __name__ == '__main__':
    LAERER = ['sverm', 'attraksjon', 'innstiging']; NR = 24
    res = {'parametrar': {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in P.items()}, 'baat_A': BAAT_A.tolist(), 'baat_B': BAAT_B.tolist(), 'F_stjerne': FSTJ.tolist(), 'replikat': NR}
    tidsløp = {}
    for l in LAERER:
        for ulike in (True, False):
            D, C, MA, MB = [], [], [], []
            for s in range(NR):
                F, pos = kjor(l, ulike, s); d, c, ma, mb = mål(F, pos); D.append(d); C.append(c); MA.append(ma); MB.append(mb)
            D = np.array(D); C = np.array(C)
            res[f'{l}_{"ulike" if ulike else "like"}'] = dict(avstand_AB_median=float(np.median(D)), avstand_AB_ki=[float(np.percentile(D, 5)), float(np.percentile(D, 95))],
                                                               kurve_median=np.median(C, 0).tolist(), kurve_ki=[np.percentile(C, 5, 0).tolist(), np.percentile(C, 95, 0).tolist()], snitt_A=np.median(MA, 0).tolist(), snitt_B=np.median(MB, 0).tolist())
    json.dump(res, open(UT / 'u3_resultat.json', 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in res.items() if isinstance(v, dict) and 'avstand_AB_median' in v}, indent=1))
    # eitt døme per lære til figuren, og spor til animasjonen
    DOME = {l: kjor(l, True, 0, spor=True) for l in LAERER}
    np.save(CACHE / 'u3_dome.npy', np.array([{l: (DOME[l][0], DOME[l][1], DOME[l][2]) for l in LAERER}], dtype=object), allow_pickle=True)
