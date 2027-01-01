"""Tvillingprøva på dei ekte strekane. «tel» skriv berre kor mange tvillingar det er; «prov» opnar utfalla."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import tjern as J

H = 3_600_000
OPPSETT = ((15, 200), (10, 200), (7, 200), (15, 1000))      # halv kant og minste avstand til tvillingen; det fyrste avgjer


def les(D):
    """Strekane, tida kvar rute opna, rutene moderatorane fylte, og rørslene prøva byggjer på."""
    T, U, C, P, R = (np.load(D / f"{n}.npy") for n in "TUCPR")
    S = np.load(D / "S.npy").astype(np.int64)
    x, y = P % J.B, P // J.B
    ny = T[np.argmax((C >= 16) & (C < 24))], T[np.argmax(C >= 24)]
    opna = np.zeros((J.B, J.B), np.int64)
    opna[:1000, 1000:] = T[np.argmax((x >= 1000) & (y < 1000))]
    opna[1000:] = T[np.argmax(y >= 1000)]
    rekt = np.zeros((J.B, J.B), bool)
    for q in json.loads((D / "rektangel.json").read_text()):
        a, b, c, d = (int(v) for v in q["koord"].split(","))
        rekt[b:d + 1, a:c + 1] = True
    siste = int(T[len(C) - 1 - np.argmax((C != J.KVIT)[::-1])])
    pausar = [(int(t), int(t) + 2 * H) for t in ny]
    r = J.rorsler(T, U, C, P, R, S, opna.ravel(), siste - H // 2, None, rekt.ravel(), pausar)
    return P, C, r


def utan_time(e, time, w):
    """e med middelet for kvar time trekt frå."""
    s, v = np.bincount(time, w * e, 100), np.bincount(time, w, 100)
    return e - (s / np.maximum(v, 1e-12))[time]


if __name__ == "__main__":
    P, C, r = les(Path(sys.argv[2]))
    print(f"{len(r['strek'])} rørsler, {int(r['fyrst'].sum())} fyrste per konto, {int(r['null'].sum())} på ruter ingen hadde teikna på", flush=True)
    with ThreadPoolExecutor(4) as pool:
        alle = list(pool.map(lambda a: J.oppsett(r, P, C, *a), OPPSETT))
    ut = []
    for (radius, avstand), o in zip(OPPSETT, alle):
        i, j, k, w, p, t = o["i"], o["j"], o["k"], o["w"][o["i"]], o["p"], o["t"]
        side, ein = 2 * radius + 1, o["fargar"][i] == 1
        blokker = len(np.unique(p[i] // J.B // 100 * 20 + p[i] % J.B // 100))
        print(f"{side} × {side}, minst {avstand} unna: {len(i)} rørsler med tvilling og ei ny rørsle på staden, {blokker} blokker, {ein.mean():.2f} med berre éin farge i biletet", flush=True)
        if sys.argv[1] != "prov":
            continue
        e = J.utfall(r, o)
        rad = dict(side=side, avstand=avstand, blokker=blokker, einsfarga=float(ein.mean()), **J.maal(e, i, j, k, w, p, t))
        time = t // H
        rein = e.copy()
        for rolle in (i, j, k):
            rein[rolle] = utan_time(e[rolle], time[rolle], w)
        # Kontrollar på dei same para: eit utfall biletet avgjer, og eit utfall staden avgjer.
        g = np.random.default_rng(1)
        bil = (o["h"] % np.uint64(1009)).astype(float) / 1009
        sta = ((p // J.B // 50 * 40 + p % J.B // 50) * 7919 % 1009) / 1009
        kast = lambda q: (g.random(len(q)) < q).astype(float)
        rad["utan_time"] = J.kov(rein[k], rein[j], w) / J.kov(rein[i], rein[j], w)
        rad["planta_bilete"], rad["planta_stad"] = (J.maal(kast(q), i, j, k, w, p, t, 2)["S"] for q in (bil, sta))
        rad["retta"] = float(np.average(r["att"][o["q"]][i] == 1, weights=w))
        rad["rette_att"] = {f"vitne {a}, tvilling {b}": [float(np.average(e[j][m], weights=w[m])) if m.any() else None, int(m.sum())]
                            for a in (0, 1) for b in (0, 1) for m in [((e[i] > .5) == a) & ((e[k] > .5) == b)]}
        for namn, m in (("ein farge", ein), ("fleire fargar", ~ein)):
            rad[namn] = J.maal(e, i[m], j[m], k[m], w[m], p, t)
        ut.append({a: (float(b) if isinstance(b, np.floating) else b) for a, b in rad.items()})
    if sys.argv[1] == "prov":
        n = r["null"]
        ut.append(dict(nullmark=int(n.sum()), retta=float((r["att"][n] == 1).mean()), venta=float(r["slump"][n].mean())))
        json.dump(ut, open(sys.argv[3], "w"), ensure_ascii=False, indent=1, default=float)
        s = ut[0]
        print("MEIR ENN HALVPARTEN" if s["lo"] > .5 else "MINDRE ENN HALVPARTEN" if s["hi"] < .5 and s["V"] > 0 else "UAVGJORT")
