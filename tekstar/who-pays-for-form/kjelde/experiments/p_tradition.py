"""Plate: tradition booked as a payer (E14)."""
import json, numpy as np
from tw import *
import matplotlib.pyplot as plt
from e11_workshop import N, T, SW
D = np.load("e14.npz"); R = json.load(open("e14.json"))
fig = plt.figure(figsize=(TW_IN, 7.1))
# (a) provenance strip, strong tradition, generations SW-6 .. SW+84 every 3rd, 16 makers
H, O = D["tradition_H0"], D["tradition_O0"]
gens = list(range(SW - 6, SW + 85, 3)); NS = 16
S_ = 6
rows = []
for t in gens:
    r = np.kron(band_img(H[t][:NS], reps=1, gap_cols=1, cols=NS).astype(np.uint8), np.ones((S_, S_), np.uint8))
    for k in range(NS):
        if O[t][k] and t > SW:
            sub = r[:, k * 5 * S_:(k * 5 + 4) * S_]; ii, jj = np.indices(sub.shape); sub &= (((ii + jj) % 4) < 2).astype(np.uint8)
    rows.append(r)
h = rows[0].shape[0]; gap = S_
img = np.zeros((len(rows) * (h + gap) - gap, rows[0].shape[1]), np.uint8)
for k, r in enumerate(rows): img[k * (h + gap):k * (h + gap) + h] = r
AX_TOP, AX_H = 0.915, 0.455
ax = fig.add_axes([0.075, AX_TOP - AX_H, 0.42, AX_H]); show_bits(ax, img); clean(ax); ax.set_anchor("NW")
fig.text(0.0, 0.985, "(a) Strong tradition after the swap", fontsize=8.5, fontweight="bold", va="top")
fig.text(0.0, 0.965, "16 makers, every third generation; hatched bands were\nmade with the old stamp tool, solid with the stitch tool", fontsize=7, va="top", linespacing=1.1)
ksw = gens.index(SW) + 1
ysw = AX_TOP - AX_H * (ksw / len(gens)) + 0.003
fig.text(0.0, ysw, "swap", fontsize=7, va="center")
fig.lines.append(plt.Line2D([0.04, 0.07], [ysw, ysw], color="black", lw=0.6, transform=fig.transFigure))
fig.text(0.0, AX_TOP - AX_H, f"+{gens[-1] - SW}", fontsize=7, va="bottom")
# (b) share of old-tool bands
axb = fig.add_axes([0.62, 0.62, 0.36, 0.3])
sty = {"lively": dict(ls="-", lw=0.8), "tradition": dict(ls=(0, (4, 2)), lw=0.8), "ingression": dict(ls=(0, (1, 1.2)), lw=1.1)}
for key, lab in (("lively", "lively"), ("tradition", "strong tradition"), ("ingression", "planted ingression")):
    o = D[key + "_old"]; axb.plot(np.arange(len(o)), o, color="black", **sty[key])
axb.set_xlim(0, 80); axb.set_ylim(0, 1); axb.set_xlabel("generations since the swap"); axb.set_ylabel("share made with the old tool")
for s in ("top", "right"): axb.spines[s].set_visible(False)
for k, (key, txt) in enumerate((("lively", "lively"), ("tradition", "strong tradition"), ("ingression", "planted ingression"))):
    yy = 0.9 - k * 0.11; axb.plot([38, 48], [yy, yy], color="black", **sty[key]); axb.text(50, yy, txt, fontsize=7, va="center")
fig.text(0.56, 0.985, "(b) Tradition measured apart", fontsize=8.5, fontweight="bold", va="top")
fig.text(0.56, 0.965, "share of bands with old tool marks, 40 workshops", fontsize=7, va="top")
# (c, d) residual: naive vs booked
for i, (key, lab, planted) in enumerate((("tradition", "(c) Strong tradition, no ingression", 0.0), ("ingression", r"(d) Lively, planted $\gamma$ = 0.2", 0.2))):
    ax2 = fig.add_axes([0.085 + i * 0.49, 0.07, 0.4, 0.29])
    W_ = D[key]; m = W_[:, 0] <= 84
    ax2.plot(W_[m, 0], W_[m, 2], "o", ms=3.4, mfc="white", mec="black", mew=0.6)
    ax2.plot(W_[m, 0], W_[m, 3], "o", ms=3.0, mfc="black", mec="black", mew=0.6)
    ax2.axhline(planted, color="black", lw=0.5, ls=(0, (4, 2)) if planted else "-")
    if planted: ax2.axhline(0, color="black", lw=0.4)
    ax2.set_xlim(0, 86); ax2.set_ylim(-0.1, 0.6); ax2.set_xlabel("generations since the swap")
    if i == 0: ax2.set_ylabel(r"ledger residual $\hat\gamma$")
    for s in ("top", "right"): ax2.spines[s].set_visible(False)
    fig.text(0.085 + i * 0.49 - 0.06 * (i == 0), 0.405, lab, fontsize=8.5, fontweight="bold", va="top")
fig.text(0.025, 0.385, "open: against the stitch tool's ledger; filled: tradition booked as a payer", fontsize=7, va="top")
save(fig, "plate_tradition")
