"""Ei oppdikta verd i same form som dataa (T, U, C, P), så prøva kan prøvast før nokon opnar utfalla.

Kvart motiv har sin palett. Palettane glir, både kvar for seg og i lag, og kontoane flyttar seg mellom
motiva. k = 0 gjev ei verd der 6.613 held: dei nye fargane tek like stor del av kvar gamal. k = 1: alt
dei nye tek, tek dei frå dei gamle dei liknar.
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import fargar as F
import palett as Q

TIMAR, SKIFTE, VINDAUGE = 46, 44, 2


def verd(fro, k, del_nye, glid, kontoar=600_000, strekar=12_000_000):
    g = np.random.default_rng(fro)
    nm = Q.NF ** 2
    W0 = g.dirichlet(np.full(16, .35), nm)
    sams = g.normal(0, glid / np.sqrt(24), (TIMAR, 16)).cumsum(0)
    eige = g.normal(0, 2 * glid, (nm, 16))
    heim = g.integers(0, nm, kontoar)
    lyst = g.gamma(.8, 1., kontoar)
    U = np.sort(g.choice(kontoar, strekar, p=lyst / lyst.sum())).astype(np.uint32)
    T = g.integers(0, TIMAR * Q.TIME, strekar).astype(np.uint32)
    motiv = np.where(g.random(strekar) < .05, g.integers(0, nm, strekar), heim[U]).astype(np.int32)
    flat = np.exp(-F.D[16:24, :16] / 10)
    vil = g.dirichlet(np.full(8, .5), nm) * del_nye * g.gamma(2, .5, (nm, 1)).clip(0, 3)
    C = np.empty(strekar, np.uint8)
    o = np.argsort(T, kind="stable")
    T, U, motiv = T[o], U[o], motiv[o]
    for t in range(TIMAR):
        w = W0 * np.exp(sams[t] + eige * t / 24) + 1e-4
        w /= w.sum(1, keepdims=True)
        if t >= SKIFTE:
            tapt = (vil / (w @ flat.T)) @ flat * w
            ny = (1 - k) * w * (1 - vil.sum(1, keepdims=True)) + k * np.maximum(w - tapt, 1e-5)
            vekt = np.c_[ny, vil]
        else:
            vekt = np.c_[w, np.zeros((nm, 8))]
        m = slice(*np.searchsorted(T, [t * Q.TIME, (t + 1) * Q.TIME]))
        sumr = (vekt / vekt.sum(1, keepdims=True)).cumsum(1).astype(np.float32)
        C[m] = (g.random(m.stop - m.start, np.float32)[:, None] > sumr[motiv[m]]).sum(1).clip(0, 23)
    y = motiv // Q.NF * Q.FELT + g.integers(0, Q.FELT, strekar)
    x = motiv % Q.NF * Q.FELT + g.integers(0, Q.FELT, strekar)
    return T, U, C, (y * Q.BREIDD + x).astype(np.uint32), kontoar


def ein(a):
    T, U, C, P, n = verd(*a)
    v = VINDAUGE * Q.TIME
    r = Q.prov(T, U, C, P, n, SKIFTE * Q.TIME, v, 16, 8, Q.nullstader(v, [(0, SKIFTE * Q.TIME)]))
    return a, r, Q.dom([r])


if __name__ == "__main__":
    t = time.time()
    n, fyrste = int(sys.argv[1]), int(sys.argv[2])
    verder = ((0, .15, .1), (0, .15, .4), (0, .05, .2), (.1, .1, .2), (.3, .05, .2), (.3, .15, .2), (1, .1, .2))
    ute = {v: [] for v in verder}
    with ProcessPoolExecutor(4) as pool:
        for a, r, d in pool.map(ein, [(f, *v) for v in verder for f in range(fyrste, fyrste + n)]):
            ute[a[1:]].append((r["k"], r["uvisse"], (r["k"] - a[1]) / r["uvisse"], r["par"], d))
    for (k, dn, gl), r in ute.items():
        a = np.array([x[:4] for x in r])
        d = [x[4] for x in r]
        print(f"sann k {k:<3} del nye {dn:<4} gliding {gl:<3}: k {a[:, 0].mean():+.3f} (spreiing {a[:, 0].std(ddof=1):.3f}, oppgjeven uvisse {a[:, 1].mean():.3f}), avvik i uvisser: {' '.join(f'{z:+.1f}' for z in a[:, 2])} | {a[:, 3].mean():.0f} par | " + ", ".join(f"{x} {d.count(x)}" for x in ("FELL", "UAVGJORT", "STOD")))
    print("sekund", round(time.time() - t))
