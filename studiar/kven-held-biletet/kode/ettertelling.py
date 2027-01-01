"""Tel om att dei fire rutene i «rette_att» med ny kode, skriven etter ordlyden i førehandsregistreringa.

Deler ingenting med tjern.py. Skilnader: lerretet vert spela av i tidsorden i staden for rute for rute,
bileta vert samanlikna med BLAKE2 over alle rutene, og alle tvillingar tel med i staden for éin trekt med lodd.
Slumpen er ikkje rekna, så dei få rørslene tjern.py kastar fordi slumpen er over ein halv, er med her.
"""
import hashlib
import json
import sys
from pathlib import Path

import numba as nb
import numpy as np

TIME = 3_600_000
SIDE = 31


@nb.njit
def spel(T, C, P, U, opna, slutt):
    """Éin gong gjennom alle strekane. kva: 1 rørsle på teikna rute, 0 alt anna. rett: -1 ikkje retta, 0 av seg sjølv, 1 av ein annan."""
    farge = np.full(4_000_000, 15, np.int16)
    sist = opna.copy()                     # siste strek på ruta, same kva farge
    bytt = opna.copy()                     # når fargen sist vart ein annan
    kvilt = np.full(4_000_000, -1, np.int16)   # den førre fargen som stod der ein time
    teikna = np.zeros(4_000_000, np.bool_)
    ventar = np.full(4_000_000, -1, np.int64)  # den siste rørsla som enno ikkje er avgjord, på kvar rute
    kva = np.zeros(len(T), np.int8)
    rett = np.full(len(T), -1, np.int8)
    var = np.full(len(T), -1, np.int16)
    for i in range(len(T)):
        p, t, c = P[i], np.int64(T[i]), np.int16(C[i])
        v = ventar[p]
        if v >= 0:
            if t - T[v] > 600_000:
                ventar[p] = -1
            elif c == var[v]:
                rett[v] = 1 if U[i] != U[v] else 0
                ventar[p] = -1
        if c != farge[p] and t - sist[p] >= TIME and t + 600_000 < slutt:
            var[i] = farge[p]
            ventar[p] = i
            if teikna[p] and c != kvilt[p]:
                kva[i] = 1
        if c != farge[p]:
            if t - bytt[p] >= TIME:
                kvilt[p] = farge[p]
            bytt[p] = t
            farge[p] = c
        sist[p] = t
        teikna[p] = True
    return kva, rett


@nb.njit
def klipp(L, C, P, fra, til, skal, ut):
    """Spelar vidare frå strek `fra` til `til` og tek vare på dei 31 × 31 rutene ikring kvar strek i `skal`, rett før streken."""
    k = 0
    for i in range(fra, til):
        y, x = P[i] // 2000, P[i] % 2000
        if skal[i]:
            for a in range(SIDE):
                for b in range(SIDE):
                    ut[k, a * SIDE + b] = L[y + a, x + b]
            k += 1
        L[y + SIDE // 2, x + SIDE // 2] = C[i]
    return k


def hovud(D):
    T, U, C, P = (np.load(D / f"{n}.npy") for n in "TUCP")
    x, y = P % 2000, P // 2000
    hogre, nede = (x > 999) & (y < 1000), y > 999
    opna = np.zeros((2000, 2000), np.int64)
    opna[:1000, 1000:] = T[hogre.argmax()]
    opna[1000:, :] = T[nede.argmax()]
    slutt = int(T[np.flatnonzero(C != 15)[-1]]) - TIME // 2
    kva, rett = spel(T, C, P, U, opna.ravel(), slutt)

    med = (kva == 1) & (rett != 0)
    for c in (16, 24):
        t0 = int(T[(C >= c).argmax()])
        med &= (T < t0) | (T >= t0 + 2 * TIME)
    for q in json.loads((D / "rektangel.json").read_text()):
        x0, y0, x1, y1 = map(int, q["koord"].split(","))
        med &= ~((x >= x0) & (x <= x1) & (y >= y0) & (y <= y1))
    i = np.flatnonzero(med)
    i = np.sort(i[np.unique(U[i], return_index=True)[1]])     # den fyrste til kvar konto
    print("fyrste rørsle per konto:", len(i), flush=True)

    skal = np.zeros(len(T), bool)
    skal[i] = True
    L = np.full((2000 + SIDE - 1, 2000 + SIDE - 1), 99, np.uint8)
    L[SIDE // 2:SIDE // 2 + 2000, SIDE // 2:SIDE // 2 + 2000] = 15
    merke = []
    grenser = np.r_[0, i[200_000::200_000], len(T)]
    buff = np.empty((200_000, SIDE * SIDE), np.uint8)
    for a, b in zip(grenser[:-1], grenser[1:]):
        k = klipp(L, C, P, a, b, skal, buff)
        merke += [hashlib.blake2b(buff[r], digest_size=12).digest() for r in range(k)]
    assert len(merke) == len(i)

    t, xx, yy, ok = T[i].astype(np.int64), x[i].astype(np.int64), y[i].astype(np.int64), rett[i] == 1
    stad, bilete = {}, {}
    for r, (a, b) in enumerate(zip((yy // 5 * 400 + xx // 5).tolist(), merke)):
        stad.setdefault(a, []).append(r)
        bilete.setdefault(b, []).append(r)
    tal = np.zeros((2, 2))
    par = ok_alle = 0
    neste_ok = 0
    for gruppe in stad.values():
        for n, a in enumerate(gruppe):
            b = next((g for g in gruppe[n + 1:] if t[g] - t[a] >= TIME), None)
            if b is None or t[b] - t[a] >= 3 * TIME or len(bilete[merke[a]]) < 2:
                continue
            g = np.array(bilete[merke[a]])
            g = g[(np.abs(t[g] - t[a]) <= TIME // 2) & (np.maximum(np.abs(xx[g] - xx[a]), np.abs(yy[g] - yy[a])) >= 200)]
            if len(g):
                par += 1
                del_ok = ok[g].mean()
                tal[int(ok[a]), 1] += del_ok
                tal[int(ok[a]), 0] += 1 - del_ok
                ok_alle += ok[a] and ok[g].all()
                neste_ok += ok[b]
    print(f"rørsler med tvilling og ei ny rørsle på staden: {par}")
    print(f"retta på staden og hjå kvar einaste tvilling: {ok_alle}")
    print(f"middel over tvillingane: båe {tal[1, 1]:.1f}, berre staden {tal[1, 0]:.1f}, berre tvillingen {tal[0, 1]:.1f}, ingen {tal[0, 0]:.1f}")
    print(f"den nye rørsla på staden retta: {neste_ok} av {par}")


if __name__ == "__main__":
    hovud(Path(sys.argv[1]))
