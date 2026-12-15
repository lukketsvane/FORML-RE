"""Plate: the tool swap as a film (E11)."""
import json, numpy as np
from tw import *
import matplotlib.pyplot as plt
from e11_workshop import N, T, SW, predicted

D = np.load("e11.npz"); R = json.load(open("e11.json"))
STEP = 6; NSHOW = 16
gens = np.arange(0, T + 1, STEP)
def spacetime(H):
    rows = [band_img(H[t][:NSHOW], reps=1, gap_cols=1, cols=NSHOW) for t in gens]
    gap = 1; h = rows[0].shape[0]
    img = np.zeros((len(rows) * (h + gap) - gap, rows[0].shape[1]), np.uint8)
    for k, r in enumerate(rows): img[k * (h + gap): k * (h + gap) + h] = r
    return img, h + gap

fig = plt.figure(figsize=(TW_IN, 7.1))
names = [("lively", "a", "lively workshop", "half the makers remake\neach generation"),
         ("tradition", "b", "strong tradition", "one in ten remakes\neach generation"),
         ("ingression", "c", r"planted ingression", r"lively, with exp($-\gamma K$), $\gamma$ = 0.2")]
x0s = [0.075, 0.385, 0.695]; wst = 0.29
for (key, lab, title, sub), x0 in zip(names, x0s):
    img, rowh = spacetime(D[key + "_ex"])
    hst = 0.43; w_eff = hst * 7.1 / TW_IN * img.shape[1] / img.shape[0]
    ax = fig.add_axes([x0, 0.905 - hst, w_eff, hst])
    show_bits(ax, img); clean(ax)
    fig.text(x0, 0.975, f"({lab}) {title}", fontsize=8.5, fontweight="bold", va="top")
    fig.text(x0, 0.955, sub, fontsize=7, va="top", linespacing=1.1)
    # swap marker
    ysw = (SW // STEP) * rowh - 0.5
    ax.annotate("", xy=(-3, ysw), xytext=(-12, ysw), arrowprops=dict(arrowstyle="-|>", lw=0.6, color="black"), annotation_clip=False)
fig.text(0.0, 0.905, "gen. 0", fontsize=7, va="top")
fig.text(0.0, 0.905 - hst * (SW // STEP + 0.5) / len(gens), "stitch\ntool\nfrom\nhere", fontsize=7, va="center", linespacing=1.05)
fig.text(0.0, 0.905 - hst, f"gen. {T}", fontsize=7, va="bottom")
fig.text(0.075, 0.905 - hst - 0.012, f"Each row is one generation, {NSHOW} of the {N} makers, every {STEP}th generation shown. Stamp tool above the arrow, stitch tool below.",
         fontsize=7, va="top")

g_ = np.arange(T + 1)
ax = fig.add_axes([0.085, 0.27, 0.80, 0.14])
sty = {"lively": dict(ls="-", lw=0.8), "tradition": dict(ls=(0, (4, 2)), lw=0.8), "ingression": dict(ls=(0, (1, 1.2)), lw=1.1)}
for key in ("lively", "tradition", "ingression"):
    ax.plot(g_, D[key + "_mk"], color="black", **sty[key])
for gam, tag in ((0.0, r"ledger, $\gamma$ = 0"), (0.2, r"ledger, $\gamma$ = 0.2")):
    ps, pt = predicted("stamp", gam), predicted("stitch", gam)
    ax.plot([SW - 50, SW], [ps, ps], color="black", lw=2.2, solid_capstyle="butt")
    ax.plot([T - 50, T], [pt, pt], color="black", lw=2.2, solid_capstyle="butt")
ax.text(T + 4, predicted("stitch", 0), r"ledger, $\gamma$ = 0", fontsize=7, va="center")
ax.text(T + 4, predicted("stitch", 0.2), r"ledger, $\gamma$ = 0.2", fontsize=7, va="center")
ax.axvline(SW, color="black", lw=0.5, ls=(0, (1, 2)))
ax.set_xlim(0, T); ax.set_ylim(1.5, 11); ax.set_ylabel("mean K")
fig.text(0.085, 0.42, "(d) Mean description length over 40 workshops; heavy bars, the ledger's prediction for each tool", fontsize=8, fontweight="bold", va="bottom")
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.set_xticklabels([])
# legend
for k, (key, txt) in enumerate((("lively", "lively"), ("tradition", "strong tradition"), ("ingression", "planted ingression"))):
    yy = 6.6 - k * 1.3
    ax.plot([152, 168], [yy, yy], color="black", **sty[key]); ax.text(172, yy, txt, fontsize=7, va="center")

ax2 = fig.add_axes([0.085, 0.065, 0.80, 0.14])
mk = {"lively": dict(marker="o", mfc="white"), "tradition": dict(marker="s", mfc="white"), "ingression": dict(marker="o", mfc="black")}
off = {"lively": -1.2, "tradition": 0, "ingression": 1.2}
for key in ("lively", "tradition", "ingression"):
    wg = D[key + "_wg"]
    ax2.errorbar(wg[:, 0] + off[key], wg[:, 1], yerr=2 * wg[:, 2], fmt="none", ecolor="black", elinewidth=0.5, capsize=0)
    ax2.plot(wg[:, 0] + off[key], wg[:, 1], ls="none", ms=3.2, mec="black", mew=0.6, **mk[key])
ax2.axhline(0, color="black", lw=0.5); ax2.axhline(0.2, color="black", lw=0.5, ls=(0, (4, 2)))
ax2.axvline(SW, color="black", lw=0.5, ls=(0, (1, 2)))
ax2.text(T + 2, 0.2, r"planted $\gamma$", fontsize=7, va="center")
ax2.set_xlim(0, T); ax2.set_ylim(-0.12, 0.62)
ax2.set_xlabel("generation"); ax2.set_ylabel(r"ledger residual $\hat\gamma$")
fig.text(0.085, 0.215, r"(e) Ledger residual in windows of 6 generations, against the current tool ($\pm$2 s.e.)", fontsize=8, fontweight="bold", va="bottom")
for s in ("top", "right"): ax2.spines[s].set_visible(False)
save(fig, "plate_workshop")
