"""Éin kyst for Levin-inngrepa. M berg langs ein kyst; kvart berg hugsar sine K siste figurar. Kvart steg hogg kvart berg
ein ny figur: kopi av ein figur frå eit berg innan lyskjegla r, med støy, og handa dreg mot billegare form.
Fire lærer skil seg i kva som dreg i tillegg: sverm (ingenting), attraksjon (båten der berget ligg),
innstiging (éi form F*) og innstiging med to former (den næraste av F* og G)."""
import sys; sys.path.insert(0, '/home/claude/utf')
from felles import *

LO = np.array([-0.10, 0.0]); HI = np.array([0.25, 0.50]); SP = HI - LO
FSTJ = np.array([0.032, 0.238])                 # hjørnet: median κ, ρ for dei 2 671 skipa
G = np.array([0.12, 0.40])                      # framand form for pulsen: djup kjøl, høge stamnar
BAAT0, BAAT1 = np.array([0.032, 0.238]), np.array([0.010, 0.150])   # båten skiftar langs kysten
LAERER = ['sverm', 'attraksjon', 'innstiging', 'to former']
P = dict(M=60, kyst=300.0, K=6, r=25.0, eps=0.002, sig=np.array([0.030, 0.065]), g=0.20, hand=0.0015, T0=1500)

import json as _json
_SF = CACHE / 'l_sig.json'
SIG = {k: np.array(v) for k, v in _json.loads(_SF.read_text()).items()} if _SF.exists() else {}

def stader(rng, plass):
    if plass == 'jamn': return np.sort((np.arange(P['M']) + rng.uniform(0.2, 0.8, P['M'])) * P['kyst'] / P['M'])
    sentra = rng.uniform(20, P['kyst'] - 20, 4); n = int(0.7 * P['M'])                    # klyngjer og spreidde berg
    x = np.r_[rng.choice(sentra, n) + rng.normal(0, 6, n), rng.uniform(0, P['kyst'], P['M'] - n)]
    return np.sort(np.clip(x, 0, P['kyst']))

class Kyst:
    def __init__(self, laere, seed=0, plass='jamn', r=None, start='kaos'):
        self.rng = rng = np.random.default_rng(SEED + 7919 * seed); self.laere = laere
        self.sig = SIG.get(laere, P['sig'])
        self.x = stader(rng, plass); M = P['M']; self.t = 0
        if start == 'kaos': self.buf = rng.uniform(LO, HI, (M, P['K'], 2))                     # kaotisk start
        else: self.buf = np.clip(FSTJ + rng.normal(0, self.sig, (M, P['K'], 2)), LO, HI - 1e-6)  # ordna start i hjørnet
        self.baat = BAAT0 + (self.x / P['kyst'])[:, None] * (BAAT1 - BAAT0)
        self.sett_r(P['r'] if r is None else r)
    def sett_r(self, r):
        d = np.abs(self.x[:, None] - self.x[None]); A = d <= r
        self.cnt = A.sum(1); self.nb = np.zeros((len(self.x), self.cnt.max()), int)
        for s in range(len(self.x)): self.nb[s, :self.cnt[s]] = np.nonzero(A[s])[0]
    def steg(self, puls=None):
        rng = self.rng; M, K = P['M'], P['K']
        src = self.nb[np.arange(M), (rng.random(M) * self.cnt).astype(int)]
        th = self.buf[src, rng.integers(K, size=M)].copy()
        ny = rng.random(M) < P['eps']; th[ny] = rng.uniform(LO, HI, (ny.sum(), 2))
        if self.laere == 'attraksjon': th += P['g'] * (self.baat - th)
        elif self.laere == 'innstiging': th += P['g'] * (FSTJ - th)
        elif self.laere == 'to former':
            n1 = np.linalg.norm((th - FSTJ) / SP, axis=1); n2 = np.linalg.norm((th - G) / SP, axis=1)
            mal = np.where((n1 <= n2)[:, None], FSTJ, G); th += P['g'] * (mal - th)
        if puls is not None: maske, dose = puls; th[maske] += dose * (G - th[maske])
        th += P['hand'] * np.c_[-np.sign(th[:, 0]) * 0.5, -np.ones(M)]
        th += rng.normal(0, self.sig, (M, 2)); th = np.clip(th, LO, HI - 1e-6)
        self.buf[:, self.t % K] = th; self.t += 1
    def snitt(self): return self.buf.mean(1)
    def kjor(self, n, **kw):
        for _ in range(n): self.steg(**kw)
        return self

def mellom_varians(F, grupper):
    """forventningsrett varians mellom berg (spor), vegd med tal figurar; F: (berg, figurar, 2) normalisert"""
    g = F.reshape(-1, F.shape[-1]).mean(0); v = []
    for k in grupper:
        f = F[k]; n = f.shape[0]; v.append(((f.mean(0) - g) ** 2).sum() - f.var(0, ddof=1).sum() / n)
    return float(np.mean(v))
