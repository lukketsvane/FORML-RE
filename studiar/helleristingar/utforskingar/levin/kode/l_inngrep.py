"""Køyrer dei fire inngrepa på modellkysten og lagrar resultata. Kniven, pulsen, blokka samtale og kaotisk start."""
import copy, json, pickle
from l_modell import *

NR = 24; SEG = (100.0, 200.0); T0 = P['T0']

def segmaske(k): return (k.x >= SEG[0]) & (k.x <= SEG[1])
def norm(v): return v / SP

def kniven():
    """skjer ut stykket 100–200 km (kvart berg får ei tilfeldig form) og følg kvart berg i 300 steg"""
    out = {}
    for l in LAERER:
        tider, djup, spor = [], [], None
        for s in range(NR):
            k = Kyst(l, s).kjor(T0); m0 = norm(k.snitt()); w = segmaske(k); fjern = np.abs(k.x - 150) > 90
            k.buf[w] = np.clip(k.rng.uniform(LO, HI, (w.sum(), 1, 2)) + k.rng.normal(0, k.sig, (w.sum(), P['K'], 2)), LO, HI - 1e-6)   # naive berg: kvar si tilfeldige form
            D = []; prof = [norm(k.snitt())[:, 1]]
            for t in range(300):
                k.steg(); m = norm(k.snitt()); D.append(np.linalg.norm(m - m0, axis=1))
                if t % 10 == 9: prof.append(m[:, 1])
            D = np.array(D); B = np.median(D[:, fjern], 1)                       # vanleg drift langt frå såret
            Ds = np.apply_along_axis(lambda v: np.convolve(v, np.ones(9) / 9, 'same'), 0, D)
            for j in np.nonzero(w)[0]:
                ok = np.nonzero(Ds[:, j] <= 1.25 * B)[0]; tider.append(ok[0] + 1 if len(ok) else 300)
                djup.append(min(k.x[j] - SEG[0], SEG[1] - k.x[j]))
            if s == 0: spor = dict(x=k.x.copy(), prof=np.array(prof), m0=m0[:, 1])
        out[l] = dict(tid=np.array(tider), djup=np.array(djup), spor=spor)
    return out

DOSAR = np.round(np.linspace(0, 0.5, 11), 3); VARE = 15; ETTER = 300
def pulsen():
    """ordna start i hjørnet, 300 steg, så ein puls mot G i 15 steg på stykket 100–200 km; same slump for alle dosar"""
    out = {}
    for l in LAERER:
        F = np.zeros((NR, len(DOSAR), ETTER // 10)); spor = {}
        for s in range(NR):
            k0 = Kyst(l, s, start='orden').kjor(300); w = segmaske(k0)
            m0 = norm(k0.snitt()[w].mean(0)); mal = norm(G) - m0
            for di, d in enumerate(DOSAR):
                k = copy.deepcopy(k0); k.rng = np.random.default_rng(SEED + 31 * s)
                prof = [norm(k.snitt())[:, 1]]
                for t in range(VARE + ETTER):
                    k.steg(puls=(w, d) if t < VARE else None)
                    if t % 10 == 9: prof.append(norm(k.snitt())[:, 1])
                    if t >= VARE and (t - VARE) % 10 == 9:
                        F[s, di, (t - VARE) // 10] = float((norm(k.snitt()[w].mean(0)) - m0) @ mal / (mal @ mal))
                if s == 0: spor[float(d)] = dict(x=k.x.copy(), prof=np.array(prof))
        out[l] = dict(F=F, Fnetto=F - F[:, :1], spor=spor)
    return out

def blokka():
    """(a) lyskjegla vert 0 etter innsvinginga; (b) isolasjonsprøva på klyngjekysten"""
    out = {}
    for l in LAERER:
        SD, SDk, rat = [], [], []
        for s in range(NR):
            k = Kyst(l, s).kjor(T0); kk = copy.deepcopy(k); kk.rng = np.random.default_rng(SEED + 99 + s)
            k.sett_r(0.0); a, b = [], []
            for t in range(600):
                k.steg(); kk.steg()
                if t % 10 == 0:
                    a.append(float(np.sqrt(norm(k.snitt()).var(0).sum()))); b.append(float(np.sqrt(norm(kk.snitt()).var(0).sum())))
            SD.append(a); SDk.append(b)
            c = Kyst(l, 500 + s, plass='klynge').kjor(T0); nb = (np.abs(c.x[:, None] - c.x[None]) <= P['r']).sum(1) - 1
            q = np.quantile(nb, [1 / 3, 2 / 3]); Fb = norm(c.buf)
            g = [np.nonzero(nb <= q[0])[0], np.nonzero(nb > q[1])[0]]
            vi, vt = mellom_varians(Fb, g[0]), mellom_varians(Fb, g[1]); rat.append(vi / vt if vt > 0 else np.nan)
        out[l] = dict(SD=np.array(SD), SDk=np.array(SDk), ratio=np.array(rat))
    return out

def picasso():
    out = {}
    for l in LAERER:
        E = np.array([norm(Kyst(l, 900 + s).kjor(T0).snitt().mean(0)) for s in range(NR)])
        iu = np.triu_indices(NR, 1); d = np.linalg.norm(E[:, None] - E[None], axis=2)[iu]
        out[l] = dict(ende=E * SP, d=d)                                   # ende i κ, ρ; d i normaliserte einingar
    return out

if __name__ == '__main__':
    import sys, time; t = time.time(); FN = dict(kniven=kniven, pulsen=pulsen, blokka=blokka, picasso=picasso)
    fil = CACHE / 'l_inngrep.pkl'; R = pickle.load(open(fil, 'rb')) if fil.exists() else {}
    for nm in (sys.argv[1:] or list(FN)): R[nm] = FN[nm](); print(nm, round(time.time() - t, 1), 's', flush=True)
    pickle.dump(R, open(fil, 'wb'))
