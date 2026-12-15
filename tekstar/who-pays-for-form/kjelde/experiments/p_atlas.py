"""Plate: an atlas of corpora. Exact distributions of the tile world over selection strength (columns) and the
agents' care for symmetry (rows), for each tool; nine bands drawn per cell, mean K printed. Bottom: the gap in
mean K between the tools over a fine grid, which is where a tool swap can be seen at all."""
import json, numpy as np
from tw import *
import matplotlib.pyplot as plt

BETAS = [0, 0.5, 1, 2, 4, 8]
ASYM = [0, 0.4, 1.6, 6.4]
g = np.random.default_rng(777)
FH = 7.15
fig = plt.figure(figsize=(TW_IN, FH))
L0, cw = 0.085, (1 - 0.085) / len(BETAS)
rh = 0.071
out = {}
blocks = [("stamp", 0.99, "one stamp fills a whole orbit"), ("stitch", 0.635, "one stitch fills one cell")]
for tool, ytop, sub in blocks:
    fig.text(0.0, ytop, f"{tool} tool", fontsize=9, fontweight="bold", va="top")
    fig.text(0.0, ytop - 0.017, sub, fontsize=7.5, va="top")
    for j, b in enumerate(BETAS):
        fig.text(L0 + j * cw + 0.006, ytop - 0.056, rf"$\beta$ = {b:g}", fontsize=8, va="bottom")
    for i, a in enumerate(ASYM):
        y0 = ytop - 0.058 - (i + 1) * rh
        fig.text(L0 - 0.012, y0 + rh * 0.55, f"{a:g}", fontsize=8, ha="right", va="center")
        for j, b in enumerate(BETAS):
            P = gibbs(MU[tool], Phi(COST[tool], a_sym=a), beta=b)
            mk = float((P * K).sum()); out[f"{tool}_b{b}_a{a}"] = round(mk, 3)
            xs = g.choice(NT, size=9, p=P)
            ax = fig.add_axes([L0 + j * cw + 0.006, y0 + 0.016, cw - 0.022, rh - 0.022])
            show_bits(ax, band_img(xs, reps=2, gap_rows=2, gap_cols=2, cols=3)); clean(ax); ax.set_anchor("SW")
            fig.text(L0 + j * cw + 0.006, y0 + 0.012, f"K {mk:.1f}", fontsize=6.8, va="top")
    fig.text(0.0, ytop - 0.058 - 0.5 * rh, "care for\nsymmetry", fontsize=7.5, va="center", linespacing=1.1)

# ---- bottom: gap in mean K between the tools on a fine grid
bs = np.logspace(-1, np.log10(20), 120); as_ = np.logspace(-1.3, np.log10(10), 420)
gap = np.zeros((len(as_), len(bs))); ks = np.zeros_like(gap)
for i, a in enumerate(as_):
    ps, pt = Phi(COST["stamp"], a_sym=a), Phi(COST["stitch"], a_sym=a)
    for j, b in enumerate(bs):
        k1 = (gibbs(MU["stamp"], ps, b) * K).sum(); k2 = (gibbs(MU["stitch"], pt, b) * K).sum()
        gap[i, j] = k2 - k1; ks[i, j] = k1
ax = fig.add_axes([0.105, 0.06, 0.62, 0.2])
lv = [1, 2, 3, 4]
cs = ax.contour(bs, as_, gap, levels=lv, colors="black", linewidths=0.6)
ax.clabel(cs, fmt=lambda v: f"{v:g}", fontsize=6.5, inline_spacing=2, manual=[(0.3, 3.2), (0.5, 3.0), (0.8, 2.6), (1.4, 1.9)])
astar = np.array([as_[np.argmax(gap[:, j] < 0.25)] if (gap[:, j] < 0.25).any() else as_[-1] for j in range(len(bs))])
ax.fill_between(bs, astar, as_[-1], facecolor="none", edgecolor="black", hatch="//////", linewidth=0)
ax.plot(bs, astar, color="black", lw=0.9)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(bs[0], bs[-1]); ax.set_ylim(as_[0], as_[-1])
from matplotlib.ticker import FuncFormatter, FixedLocator
ax.xaxis.set_major_locator(FixedLocator([0.1, 0.3, 1, 3, 10])); ax.yaxis.set_major_locator(FixedLocator([0.1, 0.3, 1, 3, 10]))
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:g}")); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:g}"))
ax.minorticks_off()
ax.set_xlabel(r"selection strength $\beta$"); ax.set_ylabel("care for symmetry")
ax.plot([1], [0.4], "o", ms=4, mfc="black", mec="black")
ax.annotate("the tile world\nof section 5", (1, 0.4), (0.13, 0.09), fontsize=6.8, arrowprops=dict(arrowstyle="-", lw=0.5))
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.text(0.76, 0.255, "Where a tool swap\ncan be seen", fontsize=8.5, fontweight="bold", va="top", linespacing=1.1)
fig.text(0.76, 0.205, "Contours: mean K under the\nstitch tool minus mean K\nunder the stamp tool, from\nthe exact distributions.\n\n"
         "Hatched, above the heavy\nline: the gap is below 0.25.\nThe agents pay for the\nwhole form, and swapping\ntools changes nothing.",
         fontsize=7, va="top", linespacing=1.15)
save(fig, "plate_atlas")
i0 = np.argmin(abs(as_ - 0.4)); j0 = np.argmin(abs(bs - 1))
out["gap_default"] = round(float(gap[i0, j0]), 3)
out["gap_max"] = round(float(gap.max()), 3)
out["frac_hatched"] = round(float((gap < 0.25).mean()), 3)
json.dump(out, open("plate_atlas.json", "w"), indent=1)
print({k: v for k, v in out.items() if not k.startswith(("stamp_", "stitch_"))})
