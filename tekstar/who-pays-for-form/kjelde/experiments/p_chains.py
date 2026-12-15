"""Plate: forms made in chains are not independent (E13)."""
import json, numpy as np
from tw import *
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from e13_chains import chains
R = json.load(open("e13.json"))
g = np.random.default_rng(31)
fig = plt.figure(figsize=(TW_IN, 7.15))
NC_, NS_ = 8, 30
rows = [("independent forms", "each form a fresh draw from the exact distribution", None),
        (r"chains, $p$ = 0.5", "a maker keeps its band, or remakes it half the time", 0.5),
        (r"chains, $p$ = 0.1", "a maker remakes its band one time in ten", 0.1)]
y = 0.975
for title, sub, p in rows:
    if p is None:
        P = gibbs(MU["stamp"], Phi(COST["stamp"])); F = g.choice(NT, size=(NC_, NS_), p=P)
    else:
        F = chains("stamp", 0.0, NC_, NS_, p, g)
    img = band_img(F.ravel(), reps=1, gap_rows=1, gap_cols=1, cols=NS_)
    fig.text(0.0, y, title, fontsize=8.5, fontweight="bold", va="top")
    fig.text(0.0, y - 0.018, sub, fontsize=7, va="top")
    h = 0.105
    ax = fig.add_axes([0.0, y - 0.04 - h, 1.0, h]); show_bits(ax, img); clean(ax); ax.set_anchor("W")
    y -= 0.04 + h + 0.02
fig.text(0.0, y + 0.01, "Rows are eight makers, stamp tool; time runs to the right. Repeated bands are copies.", fontsize=7, va="top")

# (b) design effect against forms per chain
ax = fig.add_axes([0.085, 0.07, 0.33, 0.30])
for p, ls, mf in ((0.5, "-", "black"), (0.1, (0, (4, 2)), "white")):
    pts = {8000 // M: R[f"p{p}_M{M}_g0.0"]["deff"] for M in (10, 20, 40, 80, 200)}
    pts.update({8000 // M: R["deff_extra"][f"p{p}_M{M}"] for M in (500, 1000, 2000, 4000)})
    pts[1] = R[f"p{p}_M8000_g0.0"]["deff"]
    xs = sorted(pts); ys = [pts[x] for x in xs]
    ax.plot(xs, ys, color="black", ls=ls, lw=0.8); ax.plot(xs, ys, "o", ms=3.2, mfc=mf, mec="black", mew=0.6)
    ax.text(xs[-1] * 1.45, ys[-1], rf"$p$ = {p:g}", fontsize=7, va="center")
ax.axhline(1, color="black", lw=0.4, ls=(0, (1, 2)))
ax.set_xscale("log"); ax.set_yscale("log")
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
ax.xaxis.set_major_locator(FixedLocator([1, 4, 16, 100, 800])); ax.yaxis.set_major_locator(FixedLocator([1, 2, 5, 10, 30]))
for a in (ax.xaxis, ax.yaxis): a.set_major_formatter(FuncFormatter(lambda v, q: f"{v:g}")); a.set_minor_locator(NullLocator())
ax.set_xlim(0.8, 2400); ax.set_ylim(0.8, 45)
ax.set_xlabel("forms per chain"); ax.set_ylabel("design effect")
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.text(0.0, 0.405, "(b) Information lost to copying", fontsize=8.5, fontweight="bold", va="top")
fig.text(0.0, 0.387, "variance of the estimate over the variance\nthat independent forms would give", fontsize=7, va="top", linespacing=1.1)

# (c) outcome shares
axc = fig.add_axes([0.6, 0.07, 0.36, 0.30]); axc.set_xlim(0, 1); axc.axis("off")
HAT = {1: dict(facecolor="black", hatch=None), 2: dict(facecolor="white", hatch=None), 3: dict(facecolor="white", hatch="//////"), 4: dict(facecolor="white", hatch="......")}
bars = []
for p, mult, Mrec, Nrec in ((0.5, 5, 200, 40000), (0.1, 25, 400, 200000)):
    for gam in (0.0, 0.1):
        key = f"p{p}_M40_g{gam}"
        lab = "no ingression" if gam == 0 else r"$\gamma$ = 0.1"
        bars.append((rf"$p$ = {p:g}, {lab}", None))
        bars.append(("forms as independent", R[key]["naive"]))
        bars.append(("chains as units", R[key]["jackknife"]))
        bars.append((f"chains, {mult} times the forms", R["recovery"][f"p{p}_M{Mrec}_N{Nrec}_g{gam}"]["jackknife"]))
n = len(bars); axc.set_ylim(-0.5, n - 0.5)
for i, (lab, sh) in enumerate(bars):
    yy = n - 1 - i
    if sh is None:
        axc.text(-0.02, yy - 0.1, lab, fontsize=7, fontweight="bold", ha="right", va="center"); continue
    axc.text(-0.02, yy, lab, fontsize=6.6, ha="right", va="center")
    x0 = 0
    for o, v in enumerate(sh, start=1):
        if v > 0:
            axc.add_patch(Rectangle((x0, yy - 0.33), v, 0.66, edgecolor="black", lw=0.5, **HAT[o])); x0 += v
fig.text(0.6, 0.405, "(c) Outcomes of the registered rule", fontsize=8.5, fontweight="bold", va="top")
fig.text(0.6, 0.387, "200 studies of 40 chains (100 when enlarged)", fontsize=7, va="top")
lg = fig.add_axes([0.6, 0.012, 0.4, 0.035]); lg.axis("off"); lg.set_xlim(0, 1); lg.set_ylim(0, 1)
for k, (o, txt) in enumerate(((1, "1 ingression"), (2, "2 ledger closes"), (3, "3 payer mis-measured"), (4, "4 inconclusive"))):
    xx = (k % 2) * 0.5; yy = 0.75 - (k // 2) * 0.55
    lg.add_patch(Rectangle((xx, yy - 0.2), 0.07, 0.4, edgecolor="black", lw=0.5, **HAT[o])); lg.text(xx + 0.09, yy, txt, fontsize=6.8, va="center")
save(fig, "plate_chains")
