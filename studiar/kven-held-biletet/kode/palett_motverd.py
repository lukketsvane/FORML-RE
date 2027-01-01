"""Motprøva som fekk palettprøva (H1) trekt attende: ei verd der kvar einaste strek følgjer 6.6 på punkt og
prikk, og der ingen vurdering endrar seg.

Kvar rute har ein målfarge. Ein farge c vert vald med sannsyn proporsjonalt med exp(-avvik(c, mål)/b), mellom
dei fargane som finst på paletten den timen. Grunnvektene er like (eitt klikk). Ved skiftet kjem åtte nye fargar.
Ingenting anna hender: måla, styrken og folka er dei same før og etter.

  eitt: kvar konto har éin målfarge og held seg til han (éin agent, eitt mål).
  mal:  kvar konto målar ruter med ulike målfargar, slik ein gjer når ein følgjer ein mal.

Den registrerte prøva (palett.py) vert køyrd på båe: python palett_motverd.py"""
import time
import numpy as np
import fargar as F
import palett as Q

TIMAR, SKIFTE, VINDAUGE = 46, 44, 2


def de(A, B):
    """CIEDE2000 mellom alle i A og alle i B."""
    l1, a1, b1 = (A[:, None, i] for i in range(3)); l2, a2, b2 = (B[None, :, i] for i in range(3))
    cm = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    g = .5 * (1 - np.sqrt(cm ** 7 / (cm ** 7 + 25. ** 7)))
    a1, a2 = (1 + g) * a1, (1 + g) * a2
    c1, c2 = np.hypot(a1, b1), np.hypot(a2, b2)
    h1, h2 = np.degrees(np.arctan2(b1, a1)) % 360, np.degrees(np.arctan2(b2, a2)) % 360
    null = c1 * c2 == 0
    dh = np.where(null, 0, (h2 - h1 + 180) % 360 - 180)
    dl, dc, dH = l2 - l1, c2 - c1, 2 * np.sqrt(c1 * c2) * np.sin(np.radians(dh) / 2)
    lm, c = (l1 + l2) / 2, (c1 + c2) / 2
    s = h1 + h2
    h = np.where(null, s, np.where(np.abs(h1 - h2) <= 180, s / 2, np.where(s < 360, (s + 360) / 2, (s - 360) / 2)))
    r = np.radians
    t = 1 - .17 * np.cos(r(h - 30)) + .24 * np.cos(r(2 * h)) + .32 * np.cos(r(3 * h + 6)) - .2 * np.cos(r(4 * h - 63))
    rc = 2 * np.sqrt(c ** 7 / (c ** 7 + 25. ** 7))
    sl = 1 + .015 * (lm - 50) ** 2 / np.sqrt(20 + (lm - 50) ** 2)
    sc, sh = 1 + .045 * c, 1 + .015 * c * t
    rt = -np.sin(r(60 * np.exp(-((h - 275) / 25) ** 2))) * rc
    x, y, z = dl / sl, dc / sc, dH / sh
    return np.sqrt(np.maximum(x * x + y * y + z * z + rt * y * z, 0))


def rgb_lab(rgb):
    return F.lab(['#%02X%02X%02X' % tuple(x) for x in rgb])


def verd(fro, b, slag, kontoar=600_000, strekar=12_000_000, J=6):
    g = np.random.default_rng(fro)
    nm = Q.NF ** 2
    maal = rgb_lab(g.integers(0, 256, (nm * J, 3)))                 # J målfargar i kvart motiv
    D = np.concatenate([de(maal[i:i + 2000], F.lab()[:24]) for i in range(0, nm * J, 2000)])
    v = np.exp(-(D - D.min(1, keepdims=True)) / b)
    for_ = (v[:, :16] / v[:, :16].sum(1, keepdims=True)).cumsum(1).astype(np.float32)
    etter = (v / v.sum(1, keepdims=True)).cumsum(1).astype(np.float32)
    del_ = g.dirichlet(np.full(J, 1.), nm).cumsum(1)                # kor stor del av motivet kvar målfarge har
    heim = g.integers(0, nm, kontoar)
    lyst = g.gamma(.8, 1., kontoar)
    U = g.choice(kontoar, strekar, p=lyst / lyst.sum()).astype(np.uint32)
    T = np.sort(g.integers(0, TIMAR * Q.TIME, strekar)).astype(np.uint32)
    motiv = heim[U] if slag == "eitt" else np.where(g.random(strekar) < .05, g.integers(0, nm, strekar), heim[U])
    r = g.random(kontoar)[U] if slag == "eitt" else g.random(strekar)
    j = (r[:, None] > del_[motiv]).sum(1).clip(0, J - 1)
    m = motiv * J + j
    C = np.empty(strekar, np.uint8)
    n = np.searchsorted(T, SKIFTE * Q.TIME)
    C[:n] = (g.random(n, np.float32)[:, None] > for_[m[:n]]).sum(1).clip(0, 15)
    C[n:] = (g.random(strekar - n, np.float32)[:, None] > etter[m[n:]]).sum(1).clip(0, 23)
    y = motiv // Q.NF * Q.FELT + g.integers(0, Q.FELT, strekar)
    x = motiv % Q.NF * Q.FELT + g.integers(0, Q.FELT, strekar)
    return T, U, C, (y * Q.BREIDD + x).astype(np.uint32), kontoar


if __name__ == "__main__":
    avvik = np.abs(de(F.lab(), F.lab()) - F.D).max()
    print("største avvik frå fargar.py i CIEDE2000:", round(float(avvik), 6), flush=True)
    for slag in ("eitt", "mal"):
        for b in (3., 8.):
            for fro in (1, 2):
                t = time.time()
                T, U, C, P, n = verd(fro, b, slag)
                v = VINDAUGE * Q.TIME
                r = Q.prov(T, U, C, P, n, SKIFTE * Q.TIME, v, 16, 8, Q.nullstader(v, [(0, SKIFTE * Q.TIME)]))
                print(f"{slag:4} b {b:.0f} frø {fro}: k {r['k']:+.3f} ± {r['uvisse']:.3f}, nye fargar tok {r['del_nye']:.2f}, {r['par']} par -> {Q.dom([r])} | {time.time() - t:.0f} s", flush=True)
