"""Set saman dei pakka filene og ordnar strekane på to måtar.

Ut:
  ordna/T.npy  uint32  tid i ms frå T0, stigande
  ordna/U.npy  uint32  brukar (løpenummer)
  ordna/C.npy  uint8   farge
  ordna/P.npy  uint32  rute = y * 2000 + x
  ordna/R.npy  uint32  rekkja: indeksane ordna etter rute, og etter tid i kvar rute
  ordna/S.npy  uint32  kvar rute sin start i R (lengd 4 000 001)
  ordna/rektangel.json  rektangla moderatorane sette
Skriptet tel rader, fargar og tidsrom, og ser ikkje på kva strekane gjer.
"""
import json
import sys
from pathlib import Path

import numba as nb
import numpy as np

ROT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
INN, UT = ROT / "pakka", ROT / "ordna"
BREIDD = 2000


@nb.njit
def teljeordning(P, tal):
    start = np.zeros(tal + 1, np.int64)
    for p in P:
        start[p + 1] += 1
    for i in range(tal):
        start[i + 1] += start[i]
    neste = start[:-1].copy()
    R = np.empty(len(P), np.uint32)
    for i in range(len(P)):
        p = P[i]
        R[neste[p]] = i
        neste[p] += 1
    return R, start.astype(np.uint32)


def hovud():
    UT.mkdir(exist_ok=True)
    filer = sorted(INN.glob("*.npz"))
    info = [json.loads(f.with_suffix(".json").read_text()) for f in filer]
    rekt = [r for i in info for r in i["rektangel"]]
    n = sum(i["rader"] for i in info) - len(rekt)
    T = np.empty(n, np.uint32)
    U = np.empty(n, np.uint64)
    C = np.empty(n, np.uint8)
    P = np.empty(n, np.uint32)
    at = 0
    utanfor = 0
    for f in filer:
        with np.load(f) as d:
            x, y = d["x"].astype(np.int64), d["y"].astype(np.int64)
            ok = (x >= 0) & (x < BREIDD) & (y >= 0) & (y < BREIDD)
            utanfor += int((~ok).sum())
            m = int(ok.sum())
            T[at:at + m] = d["tid"][ok]
            U[at:at + m] = d["brukar"][ok]
            C[at:at + m] = d["farge"][ok]
            P[at:at + m] = (y * BREIDD + x)[ok].astype(np.uint32)
            at += m
    T, U, C, P = T[:at], U[:at], C[:at], P[:at]
    orden = np.argsort(T, kind="stable").astype(np.uint32)
    for namn, a in (("T", T), ("C", C), ("P", P)):
        np.save(UT / f"{namn}.npy", a[orden])
    U = U[orden]
    del orden, T, C
    unike, inv = np.unique(U, return_inverse=True)
    np.save(UT / "U.npy", inv.astype(np.uint32))
    brukarar = len(unike)
    del unike, inv, U
    P = np.load(UT / "P.npy")
    R, S = teljeordning(P, BREIDD * BREIDD)
    np.save(UT / "R.npy", R)
    np.save(UT / "S.npy", S)
    T = np.load(UT / "T.npy", mmap_mode="r")
    C = np.load(UT / "C.npy", mmap_mode="r")
    (UT / "rektangel.json").write_text(json.dumps(rekt))
    ut = {
        "strekar": int(at), "utanfor": utanfor, "rektangel": len(rekt), "brukarar": int(brukarar),
        "fyrste_ms": int(T[0]), "siste_ms": int(T[-1]), "fargar": int(len(np.unique(np.asarray(C)))),
        "kjelder": {str(i["fil"]): i["sha256"] for i in info},
    }
    (UT / "teljing.json").write_text(json.dumps(ut, indent=1))
    ut.pop("kjelder")
    print(json.dumps(ut))


if __name__ == "__main__":
    hovud()
