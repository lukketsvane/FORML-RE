"""Plate: what ingression would look like. Corpora of each tool with a planted tilt exp(-gamma K)."""
import json, numpy as np
from tw import *
import ledger
import matplotlib.pyplot as plt

GAMMAS = [0.0, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0]
NB_ACROSS, NB_DOWN, REPS = 6, 4, 2
g = np.random.default_rng(20261206)
out = {"gamma": GAMMAS, "meanK": {}, "power_two_tool_N2000_sig01": {}}
# power of the two-tool rule at 2,000 forms per tool, error 0.1 (200 corpora each)
gp = np.random.default_rng(606)
for gam in GAMMAS:
    reps = [ledger.one_rep(gam, 2000, 0.1, gp) for _ in range(200)]
    out["power_two_tool_N2000_sig01"][gam] = ledger.rate(reps, "two_tool")

fig = plt.figure(figsize=(TW_IN, 6.55))
left, colw, gapc = 0.155, 0.36, 0.035
top, rowh, gapr = 0.935, 0.098, 0.035
fig.text(left, 0.975, "stamp tool", fontsize=9, fontweight="bold", va="bottom")
fig.text(left + colw + gapc, 0.975, "stitch tool", fontsize=9, fontweight="bold", va="bottom")
fig.text(left, 0.958, "one stamp fills a whole orbit", fontsize=7.5, va="bottom")
fig.text(left + colw + gapc, 0.958, "one stitch fills one cell", fontsize=7.5, va="bottom")
fig.text(0.0, 0.975, r"planted $\gamma$", fontsize=9, fontweight="bold", va="bottom")
fig.text(0.0, 0.958, "per cell saved", fontsize=7.5, va="bottom")
fig.text(0.0 + 0.0, 0.958 - 0.0, "", fontsize=7.5)
fig.text(1.0, 0.975, "ledger", fontsize=9, fontweight="bold", va="bottom", ha="right")
fig.text(1.0, 0.958, "flags", fontsize=7.5, va="bottom", ha="right")
for i, gam in enumerate(GAMMAS):
    y0 = top - (i + 1) * rowh - i * gapr
    fig.text(0.0, y0 + rowh - 0.012, rf"$\gamma$ = {gam:g}", fontsize=10, va="top")
    fig.text(0.0, y0 + rowh - 0.036, f"× {np.exp(gam):.3g}" if gam > 0 else "× 1", fontsize=7.5, va="top")
    for j, tool in enumerate(("stamp", "stitch")):
        P = P0[tool] * np.exp(-gam * K); P /= P.sum()
        mk = float((P * K).sum()); out["meanK"].setdefault(tool, []).append(round(mk, 3))
        xs = g.choice(NT, size=NB_ACROSS * NB_DOWN, p=P)
        img = band_img(xs, reps=REPS, gap_rows=2, gap_cols=2, cols=NB_ACROSS)
        ax = fig.add_axes([left + j * (colw + gapc), y0, colw, rowh]); show_bits(ax, img); clean(ax)
        ax.set_anchor("W")
        fig.text(left + j * (colw + gapc), y0 - 0.006, f"mean K {mk:.1f}", fontsize=7.5, va="top")
    pw = out["power_two_tool_N2000_sig01"][gam]
    fig.text(1.0, y0 + rowh - 0.012, f"{100 * pw:.0f} %", fontsize=10, va="top", ha="right")
fig.text(1.0, 0.958 - 0.0, "", fontsize=7.5)
save(fig, "plate_ingression")
json.dump(out, open("plates/plate_ingression.json", "w"), indent=1)
print(json.dumps(out, indent=1))
