"""Figure 12, redrawn: the registered protocol after the amendments of sections 7.4 to 7.7, and the four outcomes."""
import numpy as np
from tw import *
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
FW, FH = 518.4 / 72, 270 / 72
fig = plt.figure(figsize=(FW, FH))
ax = fig.add_axes([0, 0, 0.64, 1]); ax.set_xlim(0, 64); ax.set_ylim(0, 27); ax.axis("off")
g = np.random.default_rng(12)
ax.text(0.3, 26.3, "a", fontsize=10, fontweight="bold", va="top"); ax.text(2.0, 26.3, "The registered protocol", fontsize=9, fontweight="bold", va="top")
steps = [(22.2, "1", "make", "independent chains of makers; two\ntools, swapped between sessions"),
         (16.2, "2", "measure apart", "each payer on its own data"),
         (10.2, "3", "wait", "until mean K stops drifting"),
         (4.2, "4", "test", "chains, not forms, are the units")]
for y, n, head, sub in steps:
    ax.plot([2.6], [y], "o", ms=13, mfc="black", mec="black")
    ax.text(2.6, y - 0.05, n, color="white", fontsize=8.5, fontweight="bold", ha="center", va="center")
    ax.text(4.6, y + 0.55, head, fontsize=8.5, fontweight="bold", va="center")
    ax.text(4.6, y - 1.0, sub, fontsize=7, va="center", linespacing=1.05)
for y0, y1 in ((20.6, 17.8), (14.6, 11.8), (8.6, 5.8)):
    ax.annotate("", xy=(2.6, y1), xytext=(2.6, y0), arrowprops=dict(arrowstyle="-|>", lw=0.6, color="black"))
# step 1: two chains of bands, swap in the middle
def strip(tool, n):
    if tool == "stamp": xs = g.choice(NT, size=n, p=P0["stamp"])
    else: xs = g.choice(NT, size=n, p=P0["stitch"])
    return xs
for k, (first, second) in enumerate((("stamp", "stitch"), ("stitch", "stamp"))):
    xs = list(strip(first, 4)) + list(strip(second, 4))
    img = band_img(xs, reps=1, gap_cols=1, cols=8)
    sub = fig.add_axes([0.38, 0.80 - k * 0.085, 0.25, 0.06]); show_bits(sub, img); clean(sub); sub.set_anchor("W")
    ax.text(37.3, 23.0 - k * 2.25, f"chain {k + 1}", fontsize=6.8, ha="right", va="center")
ax.text(44.2, 25.0, "session 1", fontsize=6.8, ha="center"); ax.text(56.8, 25.0, "session 2", fontsize=6.8, ha="center")
ax.plot([50.5, 50.5], [20.2, 24.6], color="black", lw=0.5, ls=(0, (2, 1.5)))
# step 2: payers
pay = [("grammar", "random use of each tool"), ("motor cost", "logged actions"), ("landscape", "a rating panel"),
       ("preference", "choices made before"), ("tradition", "tool marks on copied bands")]
for i, (h, s) in enumerate(pay):
    xx = 24.0 + (i % 3) * 13.5; yy = 17.6 - (i // 3) * 2.6
    ax.text(xx, yy, h, fontsize=7.2, fontweight="bold", va="center"); ax.text(xx, yy - 1.05, s, fontsize=6.6, va="center")
# step 3: drift curve
sub3 = fig.add_axes([0.385, 0.33, 0.24, 0.1])
t = np.arange(0, 60); kk = 10 - 4.6 * np.exp(-t / 9)
sub3.plot(t, kk, color="black", lw=0.8); sub3.axvspan(30, 60, facecolor="none", edgecolor="black", hatch="////", lw=0)
sub3.set_xticks([]); sub3.set_yticks([]); [sp.set_linewidth(0.5) for sp in sub3.spines.values()]
sub3.spines["top"].set_visible(False); sub3.spines["right"].set_visible(False)
sub3.text(31, 6.0, "measured", fontsize=6.6, va="center", backgroundcolor="white")
sub3.set_xlim(0, 60); sub3.set_ylim(5, 10.8)
ax.text(37.6, 9.3, "mean K\nafter a swap", fontsize=6.6, ha="right", va="center", linespacing=1.05)
# step 4: test text
ax.text(24.0, 5.0, "ledger per tool, preference strata, tradition booked;\n" + r"$\gamma$ = 0 tested in each tool, standard errors by" + "\njackknife over chains; a hidden tilt found first",
        fontsize=6.8, va="center", linespacing=1.15)
# ---- panel b: outcomes
axb = fig.add_axes([0.70, 0.17, 0.28, 0.66])
rows = [("1  ingression", (0.12, 0.03), (0.13, 0.035)), ("2  ledger closes", (0.004, 0.02), (-0.006, 0.022)),
        ("3  payer mis-measured", (0.11, 0.03), (-0.01, 0.03)), ("4  inconclusive", (0.02, 0.07), (0.03, 0.08))]
for i, (lab, (m1, s1), (m2, s2)) in enumerate(rows):
    y = 3 - i
    for dy, (m, s), fill in ((0.14, (m1, s1), "black"), (-0.14, (m2, s2), "white")):
        axb.plot([m - 1.645 * s, m + 1.645 * s], [y + dy] * 2, color="black", lw=0.8)
        axb.plot([m], [y + dy], "o", ms=3.6, mfc=fill, mec="black", mew=0.7)
    axb.text(-0.205, y + 0.42, lab, fontsize=7.2, ha="left", va="center")
for b in (-0.05, 0.05): axb.axvline(b, color="black", lw=0.5, ls=(0, (3, 2)))
axb.axvline(0, color="black", lw=0.4)
axb.set_xlim(-0.21, 0.26); axb.set_ylim(-0.5, 3.75); axb.set_yticks([])
axb.set_xticks([-0.05, 0, 0.05, 0.1, 0.2]); axb.set_xticklabels(["−0.05", "0", "0.05", "0.1", "0.2"])
axb.set_xlabel(r"estimated $\gamma$, 90 % interval")
for s in ("top", "right", "left"): axb.spines[s].set_visible(False)
fig.text(0.665, 0.975, "b", fontsize=10, fontweight="bold", va="top"); fig.text(0.69, 0.975, "Four registered outcomes", fontsize=9, fontweight="bold", va="top")
fig.text(0.69, 0.91, "filled, stamp tool; open, stitch tool;\ndashed, equivalence bounds", fontsize=6.8, va="top", linespacing=1.1)
save(fig, "concept6_decisive_test")
