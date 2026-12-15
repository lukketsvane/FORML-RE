"""Plate: where the decisive test works (E12)."""
import json, numpy as np
from tw import *
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
R = json.load(open("e12.json")); G = R["grid"]
MS = 9.5
def glyphs(ax, xs, ys, cellget, fx=1.0, logx=True, logy=True, ms=None):
    ms = ms or MS
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            c = cellget(x, y)
            for k, (key, fill) in enumerate((("null_eq", "white"), ("g_found", "black"))):
                s = ms * np.sqrt(max(c[key], 0.0))
                if s < 0.6:
                    continue
                xx = x * (fx ** (-1 if k == 0 else 1)) if logx else x + (-1 if k == 0 else 1) * fx
                ax.plot([xx], [y], "s", ms=s, mfc=fill, mec="black", mew=0.6)
            if c["null_eq"] < 0.005 and c["g_found"] < 0.005:
                ax.plot([x], [y], marker="_", ms=5, color="black", mew=0.6)
def logaxis(ax, axis, ticks, fmt=lambda v: f"{v:g}"):
    a = ax.xaxis if axis == "x" else ax.yaxis
    a.set_major_locator(FixedLocator(ticks)); a.set_major_formatter(FuncFormatter(lambda v, p: fmt(v))); a.set_minor_locator(NullLocator())
def tidy(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)

fig = plt.figure(figsize=(TW_IN, 7.0))
# ---- A: beta x care, with the tool-gap boundary from the atlas
ax = fig.add_axes([0.1, 0.56, 0.6, 0.36])
glyphs(ax, G["BETAS"], G["CARE"], lambda b, a: R["A"][f"{b}_{a}"], fx=1.17)
bs = np.logspace(np.log10(0.18), np.log10(11), 160); as_ = np.logspace(np.log10(0.07), np.log10(4.5), 500)
gap = np.array([[(gibbs(MU["stitch"], Phi(COST["stitch"], a_sym=a), b) * K).sum() - (gibbs(MU["stamp"], Phi(COST["stamp"], a_sym=a), b) * K).sum()
                 for b in bs] for a in as_])
cs = ax.contour(bs, as_, gap, levels=[0.25], colors="black", linewidths=0.9, linestyles=[(0, (5, 2))])
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.18, 11); ax.set_ylim(0.07, 4.5)
logaxis(ax, "x", G["BETAS"]); logaxis(ax, "y", G["CARE"])
ax.set_xlabel(r"selection strength $\beta$"); ax.set_ylabel("care for symmetry"); tidy(ax)
ax.plot([1], [0.4], marker="o", ms=24, mfc="none", mec="black", mew=0.5)
fig.text(0.1, 0.965, "(a) Selection strength and care", fontsize=8.5, fontweight="bold", va="top")
fig.text(0.1, 0.945, "Dashed: the tools' gap in mean K falls to 0.25 (Plate 7); beyond it the agents pay for everything.", fontsize=7, va="top")
fig.text(0.74, 0.90, "Reading the glyphs", fontsize=8.5, fontweight="bold", va="top")
lx = 0.755
for k, (yy, fill, txt) in enumerate(((0.855, "white", "null studies that closed\nthe ledger (outcome 2)"),
                                     (0.79, "black", r"studies at $\gamma$ = 0.1 that" + "\nfound ingression (outcome 1)"))):
    fig.lines.append(plt.Line2D([lx], [yy], marker="s", ms=MS, mfc=fill, mec="black", mew=0.6, transform=fig.transFigure))
    fig.text(lx + 0.03, yy, txt, fontsize=7, va="center", linespacing=1.1)
fig.text(lx - 0.015, 0.74, "Square area is the share of\n100 studies (200 in c); a full\nsquare is 100 % (smaller\nsquares in b and c). A dash: both\nshares are zero.\n\n"
         "Circled: the tile world of\nsection 5.\n\nNo cell claimed ingression in\nmore than 4 % of null studies,\nor closed the ledger on real\ningression in more than 4 %.",
         fontsize=7, va="top", linespacing=1.15)
# ---- B: motor cost x legibility
axb = fig.add_axes([0.1, 0.075, 0.36, 0.34])
glyphs(axb, G["AL"], G["ACOST"], lambda l, c: R["B"][f"{c}_{l}"], fx=1.19, ms=7.5)
axb.set_xscale("log"); axb.set_yscale("log"); axb.set_xlim(0.36, 22); axb.set_ylim(0.055, 3.3)
logaxis(axb, "x", G["AL"]); logaxis(axb, "y", G["ACOST"])
axb.set_xlabel("weight on legibility"); axb.set_ylabel("weight on motor cost"); tidy(axb)
axb.plot([2], [0.3], marker="o", ms=17, mfc="none", mec="black", mew=0.5)
fig.text(0.1, 0.47, "(b) The landscape's weights", fontsize=8.5, fontweight="bold", va="top")
fig.text(0.1, 0.45, r"$\beta$ = 1, care 0.4", fontsize=7, va="top")
# ---- C: corpus size x measurement error
axc = fig.add_axes([0.6, 0.075, 0.37, 0.34])
SIGP = [s if s > 0 else 0.0 for s in G["SIG"]]
xi = np.arange(len(G["SIG"]))
for i, s in enumerate(G["SIG"]):
    for j, n in enumerate(G["NS"]):
        c = R["C"][f"{n}_{s}"]
        for k, (key, fill) in enumerate((("null_eq", "white"), ("g_found", "black"))):
            sz = 7.5 * np.sqrt(c[key])
            if sz >= 0.6: axc.plot([i + (-0.17 if k == 0 else 0.17)], [j], "s", ms=sz, mfc=fill, mec="black", mew=0.6)
axc.set_xticks(xi); axc.set_xticklabels([f"{s:g}" for s in G["SIG"]])
axc.set_yticks(np.arange(len(G["NS"]))); axc.set_yticklabels([f"{n:,}" for n in G["NS"]])
axc.set_xlim(-0.6, len(G["SIG"]) - 0.4); axc.set_ylim(-0.6, len(G["NS"]) - 0.4)
axc.set_xlabel("error on the measured weights"); axc.set_ylabel("forms per tool"); tidy(axc)
axc.plot([2], [4], marker="o", ms=17, mfc="none", mec="black", mew=0.5)
fig.text(0.6, 0.47, "(c) Corpus size and measurement", fontsize=8.5, fontweight="bold", va="top")
fig.text(0.6, 0.45, "circled: the registered design", fontsize=7, va="top")
save(fig, "plate_robust")
