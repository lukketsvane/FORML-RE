"""Plate: the ring is a band. Space-time diagrams of E8."""
import json, numpy as np
from tw import *
from e8_ring import MOTIF
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

d = np.load("e8_example.npz"); S = np.load("e8_stats.npz")
R = json.load(open("e8.json"))
SW = 50

def spacetime(h):
    rows = []
    for row in h:
        rows.append(np.hstack([np.pad(bits[x].reshape(H, W), ((0, 0), (0, 1))) for x in row])[:, :-1])
    return np.vstack(rows)

panels = [("free", "fpol", "a  Landscape leaves freedom", "two habits; makers copy neighbours"),
          ("det", "dpol", "b  Landscape fixes the form", "same makers; one band far cheaper"),
          ("noc", "npol", "c  No copying", "same makers; each keeps its own band")]
fig = plt.figure(figsize=(TW_IN, 7.1))
L0, pw, gp = 0.055, 0.285, 0.0355
img_bot, img_h = 0.205, 0.695
for k, (key, pk, title, sub) in enumerate(panels):
    x0 = L0 + k * (pw + gp)
    h = d[key]; pol = d[pk]
    img = spacetime(h)
    ax = fig.add_axes([x0, img_bot, pw, img_h])
    ny, nx = img.shape
    show_bits(ax, img, extent=(0, nx, ny, 0)); ax.set_xlim(0, nx); ax.set_ylim(ny + 1, -9)
    ax.set_aspect("auto"); clean(ax)
    # policy strip on top, before and after the swap
    for i in range(h.shape[1]):
        p0 = pol[0][i]
        ax.add_patch(Rectangle((i * (W + 1), -7), W, 4, facecolor="black" if p0 == 0 else "white", edgecolor="black", lw=0.4))
    # swap marker
    ys = SW * H
    ax.plot([-1.5, nx + 1.5], [ys, ys], color="black", lw=0.5, ls=(0, (1.5, 1.5)), clip_on=False)
    fig.text(x0, 0.975, title, fontsize=9, fontweight="bold", va="bottom")
    fig.text(x0, 0.958, sub, fontsize=7.5, va="bottom")
    st = R[key]
    fig.text(x0, img_bot - 0.010, f"style index {st['follow_before']:+.2f} before the swap", fontsize=7.5, va="top")
    # following index over generations
    axf = fig.add_axes([x0, 0.045, pw, 0.105])
    F = S[key]; m = F.mean(0); sd = F.std(0); t = np.arange(len(m))
    axf.plot(t, m, color="black", lw=0.9)
    axf.plot(t, m + sd, color="black", lw=0.35); axf.plot(t, m - sd, color="black", lw=0.35)
    axf.axhline(0, color="black", lw=0.4, ls=(0, (2, 2))); axf.axvline(SW, color="black", lw=0.4, ls=(0, (1.5, 1.5)))
    axf.set_ylim(-1, 1); axf.set_xlim(0, len(m) - 1); axf.set_yticks([-1, 0, 1]); axf.set_xticks([0, 50, 100])
    for sp in ("top", "right"): axf.spines[sp].set_visible(False)
    axf.set_xlabel("generation", labelpad=1)
    if k == 0:
        axf.set_ylabel("style index", labelpad=1)
    else:
        axf.set_yticklabels([])
# generation ticks on the left of the first panel
ax0 = fig.axes[0]
for gen in (0, 25, 50, 75, 100):
    ax0.text(-3, gen * H, f"{gen}", fontsize=7, ha="right", va="center")
# legend: the two habits as bands
for j, (lab, mot) in enumerate((("checker habit, filled square", MOTIF[0]), ("stripe habit, open square", MOTIF[1]))):
    xl = L0 + j * 0.33
    axl = fig.add_axes([xl, 0.917, 0.05, 0.018]); show_bits(axl, band_img([mot], reps=4)); clean(axl)
    fig.text(xl + 0.058, 0.926, lab, fontsize=7.5, va="center")
fig.text(L0 + 0.66, 0.926, "dotted: habits swapped", fontsize=7.5, va="center")
save(fig, "plate_ring")
print("ok")
