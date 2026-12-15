"""Plate: the decisive test rehearsed in the tile world (E9)."""
import json, numpy as np
from tw import *
from e9_dryrun import STATES, W_BIAS, mu_stamp_biased, Z90
import matplotlib.pyplot as plt

ALL = np.load("e9_all.npy", allow_pickle=True).item(); R = json.load(open("e9.json"))
order = ["none", "g05", "g10", "misdecl"]
labels = {"none": ("No ingression", "the ledger is true"), "g05": (r"Ingression, $\gamma$ = 0.05", "at the equivalence bound"),
          "g10": (r"Ingression, $\gamma$ = 0.1", "planted in both tools"), "misdecl": ("Stamp grammar mis-declared", "makers favour mirrors 3:1")}
oc_lab = [("1", "ingression"), ("2", "ledger\ncloses"), ("3", "payer mis-\nmeasured"), ("4", "incon-\nclusive")]
OX = [0.645, 0.735, 0.825, 0.92]
fig = plt.figure(figsize=(TW_IN, 6.3))
top, rowh, gap = 0.865, 0.175, 0.03
fx0, fw = 0.28, 0.33
ox0, ow = 0.645, 0.09
fig.text(0.0, 0.975, "true state", fontsize=9, fontweight="bold", va="bottom")
fig.text(fx0, 0.975, r"$\gamma$ per study, 90 % intervals", fontsize=9, fontweight="bold", va="bottom")
fig.text(fx0, 0.957, "25 of 200 studies; filled, stamp; open, stitch", fontsize=7.5, va="bottom")
fig.text(ox0, 0.975, "outcome, % of studies", fontsize=9, fontweight="bold", va="bottom")
for j, (n, l) in enumerate(oc_lab):
    fig.text(OX[j], 0.94, n, fontsize=9, va="bottom")
    fig.text(OX[j], 0.905, l, fontsize=7, va="bottom", linespacing=1.05)
g = np.random.default_rng(4)
def pc(v):
    x = 100 * v
    return f"{x:.0f}" if abs(x - round(x)) < 1e-9 else f"{x:.1f}"
for i, st in enumerate(order):
    y0 = top - (i + 1) * rowh - i * gap
    t1, t2 = labels[st]
    fig.text(0.0, y0 + rowh - 0.004, t1, fontsize=8.5, fontweight="bold", va="top")
    fig.text(0.0, y0 + rowh - 0.026, t2, fontsize=7.5, va="top")
    # sample bands from each tool under this state
    for k, tool in enumerate(("stamp", "stitch")):
        mu_true = mu_stamp_biased(W_BIAS) if (tool == "stamp" and STATES[st]["bias"]) else MU[tool]
        P = gibbs(mu_true, Phi(COST[tool])) * np.exp(-STATES[st]["gamma"] * K); P /= P.sum()
        axb = fig.add_axes([0.0 + k * 0.125, y0 + 0.012, 0.11, rowh - 0.06])
        show_bits(axb, band_img(g.choice(NT, 8, p=P), reps=2, gap_rows=2, cols=2, gap_cols=2)); clean(axb); axb.set_anchor("SW")
        fig.text(0.0 + k * 0.125, y0 + 0.002, tool, fontsize=7, va="top")
    # forest
    reps = ALL[f"N8000_{st}"][:25]
    ax = fig.add_axes([fx0, y0, fw, rowh]); ax.set_xlim(-0.12, 0.2); ax.set_ylim(-1, 50)
    for b in (-0.05, 0.05): ax.axvline(b, color="black", lw=0.5, ls=(0, (2, 2)))
    ax.axvline(0, color="black", lw=0.5)
    for r_i, r in enumerate(reps):
        for k in (0, 1):
            gg, ss = r["g"][k], r["s"][k]; yy = 2 * r_i + k
            lo, hi = gg - Z90 * ss, gg + Z90 * ss
            if hi < -0.12:
                ax.annotate("", xy=(-0.12, yy), xytext=(-0.095, yy), arrowprops=dict(arrowstyle="-|>", lw=0.4, color="black", mutation_scale=4))
                continue
            ax.plot([lo, hi], [yy, yy], color="black", lw=0.4)
            ax.plot(gg, yy, marker="o", ms=1.8, color="black", markerfacecolor="black" if k == 0 else "white", markeredgewidth=0.4)
    ax.set_yticks([])
    for sp in ("left", "right", "top"): ax.spines[sp].set_visible(False)
    if i < 3: ax.set_xticklabels([])
    else: ax.set_xlabel(r"$\gamma$", labelpad=1)
    ax.set_xticks([-0.1, -0.05, 0, 0.05, 0.1, 0.15, 0.2])
    if st == "misdecl":
        ax.text(0.075, 47, f"stamp estimates near\n{np.mean([r['g'][0] for r in ALL['N8000_misdecl']]):.2f}, off the scale".replace("-", "\u2212") + "", fontsize=7, va="top", linespacing=1.1)
    # outcome shares
    sh = R[f"N8000_{st}"]["outcome_shares_amended"]; shr = R[f"N8000_{st}"]["outcome_shares"]; sh2 = R[f"N2000_{st}"]["outcome_shares_amended"]
    for j in range(4):
        v = sh[str(j + 1)]
        fig.text(OX[j], y0 + rowh - 0.004, pc(v), fontsize=13 if v >= 0.5 else 10, va="top",
                 fontweight="bold" if v >= 0.5 else "normal")
        fig.text(OX[j], y0 + rowh - 0.05, pc(sh2[str(j + 1)]), fontsize=7.5, va="top")
        if abs(shr[str(j + 1)] - v) > 1e-9:
            fig.text(OX[j], y0 + rowh - 0.075, "(" + pc(shr[str(j + 1)]) + ")", fontsize=7.5, va="top")
fig.text(ox0, 0.02, "large: 8,000 forms per tool\nsmall: 2,000 forms per tool\nin brackets: the rule as first registered", fontsize=7, va="bottom", linespacing=1.15)
save(fig, "plate_dryrun")
print("ok")
