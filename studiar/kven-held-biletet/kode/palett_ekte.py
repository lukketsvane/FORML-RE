"""Palettprøva på dei ekte strekane. «tel» skriv berre kor mange par det er; «prov» opnar utfalla."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import palett as Q

ORDNA = Path(sys.argv[2])
NY1, NY2 = 28.4124, 55.0623            # timar etter 1. april 2022 kl. 12.00 UTC
SLUTT, FYRSTE = 82.0, .74              # før kvitinga; fyrste strek
SKIFTE = {1: (NY1, 16, 8), 2: (NY2, 24, 8)}
LOKKE = 200


def les():
    return [np.load(ORDNA / f"{n}.npy", mmap_mode="r") for n in "TUCP"]


def ms(t):
    return int(round(t * Q.TIME))


def null(nr, vindauge, kvile=2.):
    """Nullstader for kvart skifte: berre tider då alle dei gamle fargane fanst, og ikkje dei fyrste to timane etter eit skifte."""
    strekk = [(FYRSTE, NY1), (NY1 + kvile, NY2), (NY2 + kvile, SLUTT)][nr - 1:]
    return Q.nullstader(ms(vindauge), [(ms(a), ms(b)) for a, b in strekk])


def tel(a):
    nr, v = a
    T, U, C, P = les()
    t0, gamle, _ = SKIFTE[nr]
    n = int(U[:].max()) + 1
    return nr, v, [len(Q.trekk(T, U, C, P, t, ms(v), gamle, n)) for t in [ms(t0), *null(nr, v)]]


def prov(a):
    nr, v, same = a
    T, U, C, P = les()
    t0, gamle, nye = SKIFTE[nr]
    return nr, v, same, Q.prov(T, U, C, P, int(U[:].max()) + 1, ms(t0), ms(v), gamle, nye, null(nr, v), LOKKE if same else 0, same)


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        if sys.argv[1] == "tel":
            for nr, v, m in pool.map(tel, [(nr, v) for v in (1, 2, 3) for nr in (1, 2)]):
                print(f"skifte {nr}, vindauge {v} t: {m[0]} par ved skiftet; {len(m) - 1} nullstader med {min(m[1:])} til {max(m[1:])} par")
        elif sys.argv[1] == "prov":
            ut = list(pool.map(prov, [(1, 2, True), (2, 2, True), (1, 2, False), (2, 2, False)]))
            json.dump([dict(r, skifte=nr, vindauge=v, same_felt=s) for nr, v, s, r in ut], open(sys.argv[3], "w"), indent=1)
            print(Q.dom([r for _, _, s, r in ut if s]))
