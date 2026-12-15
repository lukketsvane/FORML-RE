"""Plate: the occupied set grows by adjacency (E10) on a Gray-code map of all 4,096 forms."""
import json, numpy as np
from tw import *
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ex = np.load("e10_example.npy", allow_pickle=True).item()
S = np.load("e10_stats.npz"); R = json.load(open("e10.json"))
HEAVY = nfill >= 9; T0 = 400
gray = np.array([i ^ (i >> 1) for i in range(64)]); ginv = np.argsort(gray)
ROW = ginv[np.arange(NT) & 63]; COL = ginv[np.arange(NT) >> 6]     # neighbours on the map differ by one cell

CW = 8                                        # slots per level column
LEVEL_H = [int(np.ceil((nfill == k).sum() / CW)) for k in range(13)]
HMAX = max(LEVEL_H)

def level_img(first, t, order_first):
    """Columns by number of inked cells (grammar steps from the empty band); each column holds every possible form at
    that level as an outlined slot; a made form is a filled slot. Within a column, forms sit in the order they were
    first made in this run, from the bottom."""
    U = CW * 2 + 1                              # slot = 2 units + 1 gap
    img = np.zeros((HMAX * 3 + 1, 13 * (CW * 3 + 3)), np.uint8)
    for k in range(13):
        xs = np.flatnonzero(nfill == k)
        key = np.where(order_first[xs] >= 0, order_first[xs], 10**9)
        xs = xs[np.argsort(key, kind="stable")]
        x0 = k * (CW * 3 + 3)
        for n, x in enumerate(xs):
            r = HMAX - 1 - n // CW; c = n % CW
            y, xx = r * 3 + 1, x0 + c * 3
            made = 0 <= first[x] <= t
            if made:
                img[y:y + 2, xx:xx + 2] = 1
            elif HEAVY[x] and t < T0:
                pass
            else:
                img[y, xx] = 1                   # a possible form not yet made: one dot
    return img

fig = plt.figure(figsize=(TW_IN, 7.15))
times = [3, 12, 48, 656]
labels = {3: "step 3", 12: "step 12", 48: "step 48", 656: "step 656"}
kern = [("local", "a  Makers who take one grammar step at a time"),
        ("global", "b  Functionalist null: any form drawn directly, same landscape")]
pw, gp = 0.235, 0.02
for rI, (k, title) in enumerate(kern):
    first = ex[k]["first"]
    ytop = 0.94 - rI * 0.345
    fig.text(0.0, ytop + 0.012, title, fontsize=9, fontweight="bold", va="bottom")
    for cI, t in enumerate(times):
        ax = fig.add_axes([cI * (pw + gp), ytop - 0.27, pw, 0.27]); clean(ax)
        img = level_img(first, t, first); show_bits(ax, img); ax.set_anchor("S")
        n = int(((first >= 0) & (first <= t)).sum())
        fig.text(cI * (pw + gp), ytop - 0.278, f"{labels[t]}: {n:,} made".replace(",", "\u2009"), fontsize=7.5, va="top")
        if t >= T0:
            fig.text(cI * (pw + gp), ytop - 0.298, "256 steps after the opening", fontsize=7, va="top")
        else:
            fig.text(cI * (pw + gp), ytop - 0.298, "9 to 12 inked cells forbidden", fontsize=7, va="top")

# ---- charts
F = {"local": S["local"], "global": S["glob"]}
ax1 = fig.add_axes([0.075, 0.055, 0.36, 0.165])
for k, mk, ls in (("local", "o", "-"), ("global", "o", (0, (2, 2)))):
    med = [np.median(F[k][:, nfill == d][F[k][:, nfill == d] >= 0]) for d in range(1, 9)]
    ax1.plot(range(1, 9), med, color="black", lw=0.8, ls=ls, marker=mk, ms=3.2,
             markerfacecolor="black" if k == "local" else "white", markeredgewidth=0.6)
ax1.set_xlabel("grammar steps from the first mark (inked cells)", labelpad=1)
ax1.set_ylabel("first made, median step", labelpad=2)
ax1.set_xticks(range(1, 9))
for sp in ("top", "right"): ax1.spines[sp].set_visible(False)
ax1.text(6.6, 200, "one step\nat a time", fontsize=7.5, va="center", ha="right", linespacing=1.1)
ax1.text(1.2, 115, "any form directly", fontsize=7.5, va="bottom")
fig.text(0.0, 0.245, "c  New forms appear next to old ones", fontsize=9, fontweight="bold", va="bottom")
ax2 = fig.add_axes([0.62, 0.055, 0.36, 0.165])
for k, ls in (("local", "-"), ("global", (0, (2, 2)))):
    lag = [np.median(F[k][:, nfill == 8 + d][F[k][:, nfill == 8 + d] >= 0] - T0) for d in (1, 2, 3, 4)]
    ax2.plot((1, 2, 3, 4), lag, color="black", lw=0.8, ls=ls, marker="o", ms=3.2,
             markerfacecolor="black" if k == "local" else "white", markeredgewidth=0.6)
ax2.set_xticks((1, 2, 3, 4)); ax2.set_xlabel("steps beyond the old boundary", labelpad=1)
ax2.set_ylabel("delay after the new tool", labelpad=2); ax2.set_ylim(0, 520)
for sp in ("top", "right"): ax2.spines[sp].set_visible(False)
fig.text(0.54, 0.245, "d  An opened region fills from its edge", fontsize=9, fontweight="bold", va="bottom")
save(fig, "plate_adjacent")
print("ok")
