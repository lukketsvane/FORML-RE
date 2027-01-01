"""Prøver tvillingprøva på ei verd der fasiten er kjend: python tjern_oppdikta.py <frø> <motiv,storleik,løynt,tid>."""
import sys, time
import numpy as np
import tjern_verd as verd
import tjern as J

t0 = time.time()
fro = int(sys.argv[1]); vekter = tuple(float(x) for x in sys.argv[2].split(","))
tillegg = dict(x.split("=") for x in sys.argv[3:]); tillegg = {a: float(b) for a, b in tillegg.items()}
T, P, C, U, opna, nU, f = verd.lag(fro, **{**dict(vekter=vekter, n_ror=3_000_000, n_aatak=3000), **{a: int(b) if b == int(b) and a.startswith("n_") else b for a, b in tillegg.items()}})
R = np.argsort(P, kind="stable").astype(np.uint32)
S = np.searchsorted(P[R], np.arange(J.B * J.B + 1)).astype(np.int64)
r = J.rorsler(T, U, C, P, R, S, opna, int(T[-1]), nU)
null = r["null"]; ynull = (r["att"][null] == 1).mean(); 
print(f"frø {fro} vekter {vekter}: {len(T)/1e6:.1f} mill. strekar, {len(r['strek'])} rørsler, {int(r['fyrst'].sum())} fyrste per konto, {r['sein'].mean():.2f} seine | nullmark: retta {ynull:.4f} venta {r['slump'][null].mean():.4f}")
g = np.random.default_rng(1)
kast = lambda sjanse: (g.random(len(sjanse)) < sjanse).astype(float)
for radius in (7, 4):
    o = J.oppsett(r, P, C, radius=radius)
    e = J.utfall(r, o)
    i, j, k, w = o["i"], o["j"], o["k"], o["w"][o["i"]]
    m = J.maal(e, i, j, k, w, o["p"], o["t"], omkast=200)
    h, _ = verd.sant_hald(f, o["p"], o["t"])
    Ks, Vs = J.kov(h[k], h[j], w), J.kov(h[i], h[j], w); sant = Ks / Vs
    bil = (o["h"] % np.uint64(1009)).astype(float) / 1009
    sta = ((o["p"] // J.B // 50 * 40 + o["p"] % J.B // 50) * 7919 % 1009) / 1009
    pl = [J.maal(kast(x), i, j, k, w, o["p"], o["t"], 2)["S"] for x in (bil, sta)]
    print(f"   {2*radius+1}×{2*radius+1}: {len(i)} par, S {m['S']:.3f} [{m['lo']:.3f}, {m['hi']:.3f}] sant {sant:.3f} (K {m['K']:.4f}/{Ks:.4f}, V {m['V']:.4f}/{Vs:.4f}) | planta bilete {pl[0]:.3f}, planta stad {pl[1]:.3f} | {time.time()-t0:.0f} s", flush=True)
