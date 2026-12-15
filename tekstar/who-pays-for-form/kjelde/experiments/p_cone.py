"""Plate: the foresight a form demands. Foresight map (E3 extended) and bundles of 60 runs."""
import json, numpy as np
from tw import *
from e3_maps import make_cup, GH, GW, GOAL
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

maps = np.load("e3_maps.npz"); B = np.load("e3_bundles.npy", allow_pickle=True).item()
R = json.load(open("e3_maps.json"))
START = (10, 23)
fig = plt.figure(figsize=(TW_IN, 7.0))

def walls(ax, forb, r0, r1, c0, c1):
    for r in range(r0, r1):
        for c in range(c0, c1):
            if forb[r, c]: ax.add_patch(Rectangle((c - .5, r - .5), 1, 1, facecolor="black", edgecolor="none"))

def frame(ax, r0, r1, c0, c1):
    ax.set_xlim(c0 - .5, c1 - .5); ax.set_ylim(r1 - .5, r0 - .5); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_linewidth(0.5)

# ---- top: foresight map for arm length 6
M = maps["L6"]; forb = make_cup(6)
r0, r1, c0, c1 = 0, GH, 0, GW
ax = fig.add_axes([0.0, 0.565, 1.0, 0.36]); frame(ax, r0, r1, c0, c1)
walls(ax, forb, r0, r1, c0, c1)
for r in range(GH):
    for c in range(GW):
        v = M[r, c]
        if np.isnan(v) or forb[r, c]: continue
        if v > 1:
            ax.text(c, r + 0.05, f"{int(v)}", ha="center", va="center", fontsize=5.6 if v < 10 else 5.2)
        else:
            ax.plot(c, r, marker=".", ms=0.9, color="black")
ax.add_patch(Circle((START[1], START[0]), 0.62, facecolor="none", edgecolor="black", lw=0.6))
ax.plot(GOAL[1], GOAL[0], marker="*", ms=7, color="black")
fig.text(0.0, 0.975, "a  The light cone each starting form needs", fontsize=9, fontweight="bold", va="bottom")
fig.text(0.0, 0.957, "smallest light cone h that reaches the goal (star) from this form without a single exploratory step; "
         "dot, h = 1", fontsize=7.5, va="bottom")
fig.text(0.0, 0.940, "walls: the forbidden cup (arm length 6); ring: the start of section 5.4", fontsize=7.5, va="bottom")
fig.text(0.0, 0.557, "Arm lengths 2, 4, 6 and 8 need 10, 14, 18 and 22 at the start: 2L + 6, one more than the 2L + 5 at which\n"
         "nine runs in ten escape when they may explore. Every form whose straight path leads into the cup needs 12.", fontsize=7.5, va="top", linespacing=1.3)

# ---- bottom: bundles
panels = [("5", "b  h = 5: held against the wall"), ("16", "c  h = 16: one step short"),
          ("17", "d  h = 17: the detour"), ("thermal", "e  No light cone, thermal search")]
r0, r1, c0, c1 = 2, 19, 12, 45
g = np.random.default_rng(1)
for k, (key, title) in enumerate(panels):
    col, row = k % 2, k // 2
    x0 = col * 0.515; y0 = 0.29 - row * 0.245
    ax = fig.add_axes([x0, y0, 0.485, 0.165]); frame(ax, r0, r1, c0, c1)
    walls(ax, forb, r0, r1, c0, c1)
    runs = B[key] if key != "thermal" else B[key][:15]
    for tr in runs:
        j = g.uniform(-0.28, 0.28, 2)
        tr_ = tr[:600] if key != "17" else tr
        ax.plot(tr_[:, 1] + j[0], tr_[:, 0] + j[1], color="black", lw=0.22)
    ax.add_patch(Circle((START[1], START[0]), 0.62, facecolor="white", edgecolor="black", lw=0.6, zorder=5))
    ax.plot(GOAL[1], GOAL[0], marker="*", ms=6, color="black", zorder=5)
    st = R[f"bundle_{key}"]
    fig.text(x0, y0 + 0.171, title, fontsize=8.5, fontweight="bold", va="bottom")
    msg = ((f"60 runs;" if key != "thermal" else "15 of 60 runs drawn;") + f" {100 * st['success']:.0f} % escape" + (f", median {st['median_steps']:.0f} steps" if st["success"] > 0.5 else ""))
    fig.text(x0, y0 - 0.006, msg, fontsize=7.5, va="top")
save(fig, "plate_cone")
print("ok")
