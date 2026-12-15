"""Del to. L5: to kystar med sjeldan kontakt; kor mykje må til før snitta ligg like nær som aust og vest i atlaset?
L6: toler domen over svermen andre parametrar (lyskjegle, hand, nyskaping), med støyen kalibrert på nytt kvar gong?"""
import json, pickle, copy
from l_modell import *

DOBS = json.load(open(UT / 'l_data_resultat.json'))['aust_vest']['d']
MAL = np.array([0.0329, 0.0733]); NR = 24

class ToKyst:
    """to kystar; med sannsyn m kopierer eit nytt skip frå ein tilfeldig stad på den andre kysten"""
    def __init__(self, laere, m, seed):
        self.k = [Kyst(laere, 2 * seed), Kyst(laere, 2 * seed + 1)]; self.m = m; self.rng = np.random.default_rng(SEED + 4241 * seed)
    def steg(self):
        M, K = P['M'], P['K']; B = [k.buf.copy() for k in self.k]
        for c, k in enumerate(self.k):
            rng = k.rng; src = k.nb[np.arange(M), (rng.random(M) * k.cnt).astype(int)]
            th = B[c][src, rng.integers(K, size=M)].copy()
            ut = self.rng.random(M) < self.m
            if ut.any(): th[ut] = B[1 - c][self.rng.integers(M, size=ut.sum()), self.rng.integers(K, size=ut.sum())]
            ny = rng.random(M) < P['eps']; th[ny] = rng.uniform(LO, HI, (ny.sum(), 2))
            if k.laere == 'attraksjon': th += P['g'] * (k.baat - th)
            elif k.laere == 'innstiging': th += P['g'] * (FSTJ - th)
            elif k.laere == 'to former':
                n1 = np.linalg.norm((th - FSTJ) / SP, axis=1); n2 = np.linalg.norm((th - G) / SP, axis=1)
                th += P['g'] * (np.where((n1 <= n2)[:, None], FSTJ, G) - th)
            th += P['hand'] * np.c_[-np.sign(th[:, 0]) * 0.5, -np.ones(M)]
            th += rng.normal(0, k.sig, (M, 2)); th = np.clip(th, LO, HI - 1e-6)
            k.buf[:, k.t % K] = th; k.t += 1
    def d(self): return float(np.linalg.norm((self.k[0].snitt().mean(0) - self.k[1].snitt().mean(0)) / SP))
    def snitt(self): return np.r_[self.k[0].snitt(), self.k[1].snitt()].mean(0)

MS = [0.0, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]
def l5():
    out = {}
    for l in ['sverm', 'innstiging']:
        D, C = np.zeros((len(MS), NR)), np.zeros((len(MS), NR, 2))
        for i, m in enumerate(MS):
            for s in range(NR):
                tk = ToKyst(l, m, 300 + s)
                for _ in range(P['T0']): tk.steg()
                D[i, s] = tk.d(); C[i, s] = tk.snitt()
        out[l] = dict(d=D, snitt=C)
    return out

def kalibrer(l, n=5, it=6):
    sig = np.array([0.01, 0.02]) if l == 'sverm' else np.array([0.02, 0.045])
    for _ in range(it):
        w = []
        for s in range(n): k = Kyst(l, 100 + s); k.sig = sig; k.kjor(P['T0']); w.append(np.median(k.buf.std(1, ddof=1), 0))
        sig = sig * (MAL / np.mean(w, 0)) ** 0.9
    return sig

RS, HS, ES = [10.0, 25.0, 50.0, 100.0], [0.0, 0.0015, 0.003], [0.0005, 0.002, 0.01]
def l6():
    base = dict(P); out = []
    for h in HS:
        for e in ES:
            for r in RS:
                P.update(hand=h, eps=e, r=r); sig = kalibrer('sverm')
                E = []
                for s in range(NR): k = Kyst('sverm', 900 + s); k.sig = sig; k.kjor(P['T0']); E.append(k.snitt().mean(0))
                E = np.array(E); iu = np.triu_indices(NR, 1); d = np.linalg.norm((E[:, None] - E[None]) / SP, axis=2)[iu]
                out.append(dict(hand=h, eps=e, r=r, sig=sig.tolist(), del_under=float((d <= DOBS).mean()), d_median=float(np.median(d)), rho_snitt=float(E[:, 1].mean())))
                print(out[-1], flush=True)
    P.update(base); return out

if __name__ == '__main__':
    import sys, time; t = time.time(); fil = CACHE / 'l_del2.pkl'; R = pickle.load(open(fil, 'rb')) if fil.exists() else {}
    for nm in (sys.argv[1:] or ['l5', 'l6']): R[nm] = globals()[nm](); print(nm, round(time.time() - t), 's', flush=True); pickle.dump(R, open(fil, 'wb'))
