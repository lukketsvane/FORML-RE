"""Simulerte makarar som skriv økter i same format som Bandverkstaden.
Bruk: python3 simuler.py <mappe> <tal på makarar> [gamma] [fyllsannsyn] [sd_smak]
Ein simulert makar trekkjer band frå P ∝ μ·exp(−Φ)·exp(−γK). γ = 0 er ingen rest, γ > 0 er ein planta rest."""
import json, sys, pathlib
import numpy as np
import modell as m

N_PAR, N_KAL, N_PROD = 12, 6, 8
fo = [np.array([len(set(p["lab"][m.bits[x] == 1])) for x in range(m.NT)]) for p in m.prog]   # fylte baner per stempel

def grammatikk(tool, p=0.5, pi=None):
    """Grunnfordelinga til verktøyet når kvar rute (sting) eller bane (stempel) vert fylt med sannsyn p."""
    if tool == "sting":
        return p ** m.nfill * (1 - p) ** (m.NC - m.nfill)
    pi = np.full(len(m.prog), 1 / len(m.prog)) if pi is None else pi
    return sum(w * np.where(q["fix"], p ** f * (1 - p) ** (q["o"] - f), 0.0) for w, q, f in zip(pi, m.prog, fo))

POW2 = 1 << np.arange(m.NC)
def stempelvekt(x, p, pi):
    """Kor sannsynleg kvart stempel er som opphav til flisa x."""
    return np.array([w * q["fix"][x] * p ** f[x] * (1 - p) ** (q["o"] - f[x]) for w, q, f in zip(pi, m.prog, fo)])

def lag_okt(g, gamma=0.0, p=0.5, sd_smak=0.0, pi=None, ident="sim"):
    """Éi økt. p er fyllsannsynet til handa, pi er kor ofte kvart stempel vert brukt (None = likt, som erklært)."""
    pi = np.full(len(m.prog), 1 / len(m.prog)) if pi is None else np.asarray(pi, float) / np.sum(pi)
    a_sym = m.A_SYM * np.exp(sd_smak * g.normal())
    sym = [np.flatnonzero((m.nfill == k) & (m.pref > 0)) for k in range(m.NC + 1)]
    asym = [np.flatnonzero((m.nfill == k) & (m.pref == 0)) for k in range(m.NC + 1)]
    par = []
    for _ in range(N_PAR):
        k = int(g.integers(4, 9)); s, a = int(g.choice(sym[k])), int(g.choice(asym[k]))
        vel_sym = g.random() < 1 / (1 + np.exp(-a_sym * (m.pref[s] - m.pref[a])))
        par.append(dict(sym=s, asym=a, symFyrst=bool(g.random() < .5), val="sym" if vel_sym else "asym", ms=0))
    band = []
    def før(tool, oppg, i, x, s):
        band.append(dict(verktoy=tool, oppgave=oppg, nr=i, stempel=None if s is None else m.prog[s]["name"], flis=x, K=int(m.K[x]), pref=float(m.pref[x]),
                         fyll=int(m.nfill[x]), trykk=int(m.COST[tool][x]), omdelt=0, ms=0, logg=[]))
    for tool in map(str, g.permutation(["stempel", "sting"])):
        for i in range(N_KAL):                       # kalibrering: verktøyet og handa utan vurdering
            if tool == "sting": før(tool, "kal", i, int(((g.random(m.NC) < p) * POW2).sum()), None)
            else:
                s = int(g.choice(len(m.prog), p=pi)); q = m.prog[s]
                før(tool, "kal", i, int(((g.random(q["o"]) < p)[q["lab"]] * POW2).sum()), s)
        mu = grammatikk(tool, p, pi)
        P = m.gibbs(mu, m.Phi(m.COST[tool], a_sym=a_sym)) * np.exp(-gamma * m.K); P /= P.sum()
        for i, x in enumerate(g.choice(m.NT, N_PROD, p=P)):
            x = int(x); s = None
            if tool == "stempel": w = stempelvekt(x, p, pi); s = int(g.choice(len(m.prog), p=w / w.sum()))
            før(tool, "prod", i, x, s)
    return dict(instrument="bandverkstaden", versjon="0.1", id=ident, simulert=dict(gamma=gamma, p=p, sd_smak=sd_smak, pi=pi.tolist()),
                rekkje=[band[0]["verktoy"], band[-1]["verktoy"]], par=par, band=band)

if __name__ == "__main__":
    ut = pathlib.Path(sys.argv[1]); ut.mkdir(parents=True, exist_ok=True); n = int(sys.argv[2])
    arg = [float(a) for a in sys.argv[3:6]] + [0.0, 0.5, 0.0][len(sys.argv[3:6]):]
    g = np.random.default_rng(20261214)
    for i in range(n):
        (ut / f"sim-{i:04d}.json").write_text(json.dumps(lag_okt(g, *arg, ident=f"sim{i:04d}")))
    print(f"{n} simulerte økter i {ut} (gamma {arg[0]}, fyllsannsyn {arg[1]}, sd smak {arg[2]})")
