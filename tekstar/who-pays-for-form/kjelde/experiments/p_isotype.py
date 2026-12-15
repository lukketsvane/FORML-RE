"""Plate: who pays for form, counted. Each glyph is 0.1 cell of description length that a payer saves, counted
from the band drawn uniformly at random (mean K 10.59), payers added in the ledger's order."""
import json, numpy as np
from tw import *
import matplotlib.pyplot as plt

g = np.random.default_rng(2024)
REF = float((MU["stitch"] * K).sum())
def mk(P): return float((P * K).sum())
def corpora(tool):
    mu, cost = MU[tool], COST[tool]
    Pg = mu / mu.sum(); Pl = gibbs(mu, Phi(cost, a_sym=0.0)); Pa = gibbs(mu, Phi(cost))
    Pi = Pa * np.exp(-0.2 * K); Pi /= Pi.sum()
    Ph = mu * np.exp(A_SYM * pref); Ph /= Ph.sum()
    rows = [("the corpus", "grammar, landscape and agents", Pa, [("grammar", REF - mk(Pg)), ("landscape", mk(Pg) - mk(Pl)), ("agents", mk(Pl) - mk(Pa))]),
            ("care withdrawn", "no evaluation; the preference\nkept as a habit", Ph, [("grammar", REF - mk(Pg)), ("habit", mk(Pg) - mk(Ph))]),
            ("planted ingression", r"the corpus times exp($-\gamma K$)," + "\n" + r"$\gamma$ = 0.2", Pi,
             [("grammar", REF - mk(Pg)), ("landscape", mk(Pg) - mk(Pl)), ("agents", mk(Pl) - mk(Pa)), ("residual", mk(Pa) - mk(Pi))])]
    return rows
GLY = {"grammar": dict(marker="s", mfc="black"), "landscape": dict(marker="^", mfc="white"),
       "agents": dict(marker="o", mfc="black"), "habit": dict(marker="o", mfc="white"), "residual": dict(marker="D", mfc="white")}
PER = 18; DX = 1.0; DY = 1.25
fig = plt.figure(figsize=(TW_IN, 7.05))
out = {}
blocks = [("stamp", 0.93), ("stitch", 0.46)]
for tool, ytop in blocks:
    fig.text(0.0, ytop + 0.03, f"{tool} tool", fontsize=9.5, fontweight="bold", va="bottom")
    fig.text(0.0, ytop + 0.012, "one stamp fills a whole orbit" if tool == "stamp" else "one stitch fills one cell", fontsize=7.5, va="bottom")
    for r, (t1, t2, P, pays) in enumerate(corpora(tool)):
        y0 = ytop - (r + 1) * 0.13
        fig.text(0.0, y0 + 0.105, t1, fontsize=8.5, fontweight="bold", va="top")
        fig.text(0.0, y0 + 0.085, t2, fontsize=7, va="top", linespacing=1.1)
        fig.text(0.0, y0 + 0.035, f"mean K {mk(P):.2f}", fontsize=7, va="top")
        ax = fig.add_axes([0.215, y0 + 0.005, 0.5, 0.115]); clean(ax)
        ax.set_xlim(-0.7, PER * DX - 0.3); ax.set_ylim(-4.6 * DY, 0.6 * DY)
        n = 0; rec = {}
        for who, v in pays:
            k = int(round(v * 10)); rec[who] = round(v, 3)
            for _ in range(max(k, 0)):
                rr_, cc_ = divmod(n, PER)
                ax.plot([cc_ * DX], [-rr_ * DY], ls="none", ms=5.2, mec="black", mew=0.6, **GLY[who]); n += 1
        out[f"{tool}_{t1}"] = dict(meanK=round(mk(P), 3), **rec)
        neg = [(w, v) for w, v in pays if v < -0.005]
        if neg:
            w, v = neg[0]; ax.text(PER * DX - 0.3, -3.9 * DY, f"{w}: {v:+.2f} (no glyph)".replace("-", "\u2212"), fontsize=6.5, ha="right", va="center")
        xs = g.choice(NT, size=12, p=P)
        axb = fig.add_axes([0.75, y0 + 0.012, 0.25, 0.1]); show_bits(axb, band_img(xs, reps=2, gap_rows=2, gap_cols=2, cols=3)); clean(axb)
        axb.set_anchor("W")
fig.text(0.215, 0.955 + 0.005, "glyphs: cells of description saved, 0.1 cell each", fontsize=7.5, va="bottom")
fig.text(0.75, 0.955 + 0.005, "twelve bands drawn", fontsize=7.5, va="bottom")
# legend
lg = fig.add_axes([0.0, 0.0, 1.0, 0.045]); clean(lg); lg.set_xlim(0, 1); lg.set_ylim(0, 1)
x = 0.0
for who, txt in (("grammar", "grammar"), ("landscape", "landscape"), ("agents", "agents"), ("habit", "habit"), ("residual", "ledger residual")):
    lg.plot([x + 0.01], [0.5], ls="none", ms=5.2, mec="black", mew=0.6, **GLY[who]); lg.text(x + 0.03, 0.5, txt, fontsize=7.5, va="center"); x += 0.17
save(fig, "plate_isotype")
out["ref"] = round(REF, 3)
json.dump(out, open("plate_isotype.json", "w"), indent=1)
print(json.dumps(out, indent=0))
