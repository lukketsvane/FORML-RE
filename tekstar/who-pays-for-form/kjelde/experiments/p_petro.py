"""Plate: the occupied set in real material. All 28,657 vectorized outlines of the Petroglyf database placed by
silhouette similarity (24x24 silhouettes -> 40 principal components -> t-SNE, as computed in the database's
research/scenes.py); the plane is cut into a 46x46 grid and each occupied cell shows the outline nearest its centre."""
import json, re, sys, numpy as np
from tw import TW_IN, save, clean
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageChops

# argument: the website/atlas folder of a clone of github.com/lukketsvane/petroglyf.iverfinne.no
A = (sys.argv[1] if len(sys.argv) > 1 else "petroglyf.iverfinne.no/website/atlas").rstrip("/") + "/"
F = json.load(open(A + "figures.json")); M = json.load(open(A + "shape-metrics.json"))
rows = F["rows"]; xy = np.array([[m[7], m[8]] for m in M["rows"]]); n = len(rows)
mc = np.array([F["motif_classes"][r[7]] for r in rows])
EX = json.load(open(A + "excluded-figures.json")); exc = np.array([r[17] in EX for r in rows])
G = 46
cx = np.minimum((xy[:, 0] / 1000 * G).astype(int), G - 1); cy = np.minimum((xy[:, 1] / 1000 * G).astype(int), G - 1)
cell = cx * G + cy; cnt = np.bincount(cell, minlength=G * G)
centre = np.stack([(cx + 0.5) * 1000 / G, (cy + 0.5) * 1000 / G], 1)
d = np.hypot(*(xy - centre).T)
ecnt = np.bincount(cell[exc], minlength=G * G); markcell = (cnt > 0) & (ecnt / np.maximum(cnt, 1) > 0.5)
rep = {}
for i in np.argsort(d):
    c = int(cell[i])
    if exc[i] == markcell[c]: rep.setdefault(c, int(i))
need = sorted(rep.values()); thumbs = {}
for p in sorted(set(i // 1000 for i in need)):
    page = json.load(open(A + f"thumbs-{p}.json"))
    for i in need:
        if i // 1000 == p: thumbs[i] = page[i % 1000]
S = 120; PAD = 10
def render(path):
    im = Image.new("1", (S, S), 0)
    for part in path.split("Z"):
        pts = [(float(a), float(b)) for a, b in re.findall(r"[ML](-?[\d.e-]+)[ ,](-?[\d.e-]+)", part)]
        if len(pts) < 3: continue
        ring = Image.new("1", (S, S), 0)
        ImageDraw.Draw(ring).polygon([(PAD + x * (S - 2 * PAD) / 100, PAD + y * (S - 2 * PAD) / 100) for x, y in pts], fill=1)
        im = ImageChops.logical_xor(im, ring)
    return np.array(im, np.uint8)
canvas = np.zeros((G * S, G * S), np.uint8)
for c, i in rep.items():
    gx, gy = divmod(c, G)
    t = thumbs.get(i)
    if not t: continue
    r = render(t)
    if markcell[c]:
        ii, jj = np.indices(r.shape); r = r & (((ii + jj) % 8) < 3).astype(np.uint8)
    canvas[(G - 1 - gy) * S:(G - gy) * S, gx * S:(gx + 1) * S] = r
# concentration
cntc = np.bincount(cell[~exc], minlength=G * G); occ = (cntc > 0).sum(); s = np.sort(cntc[cntc > 0])[::-1]; cs = np.r_[0, np.cumsum(s) / s.sum()]; xs = np.arange(occ + 1) / occ
half = float(xs[np.argmax(cs >= 0.5)])
ship = (mc == "bronze_age_ship") & ~exc; sc = np.bincount(cell[ship], minlength=G * G); o = np.argsort(-sc)
k = int(np.argmax(np.cumsum(sc[o]) / sc.sum() >= 0.94)) + 1; top = np.zeros(G * G, bool); top[o[:k]] = True
share = {}
for name, lab in (("bronze_age_ship", "Bronze Age ships"), ("stone_age_boat", "Stone Age boats"), ("anthropomorph", "human figures"),
                  ("quadruped_other", "quadrupeds"), ("elk_moose", "elks"), ("footprint", "footprints"), ("sun_wheel", "sun wheels"),
                  ("unclassified_motif", "unclassified")):
    m = (mc == name) & ~exc; share[lab] = (int(m.sum()), float(top[cell[m]].mean()))

fig = plt.figure(figsize=(TW_IN, 7.15))
ax = fig.add_axes([0.0, 0.3, 1.0, 0.68 * 1.0]); ax.imshow(1 - canvas, cmap="gray", vmin=0, vmax=1, interpolation="nearest"); clean(ax)
ax.set_anchor("N")
axl = fig.add_axes([0.08, 0.06, 0.34, 0.17])
axl.plot(xs, cs, color="black", lw=0.9); axl.plot([0, 1], [0, 1], color="black", lw=0.5, ls=(0, (4, 2)))
axl.plot([half, half, 0], [0, 0.5, 0.5], color="black", lw=0.5, ls=(0, (1, 1.5)))
axl.set_xlim(0, 1); axl.set_ylim(0, 1); axl.set_xlabel("share of occupied cells, fullest first"); axl.set_ylabel("share of outlines")
for sp in ("top", "right"): axl.spines[sp].set_visible(False)
fig.text(0.0, 0.265, "(b) Concentration", fontsize=8.5, fontweight="bold", va="top")
axs = fig.add_axes([0.66, 0.06, 0.3, 0.17])
labs = list(share.keys())[::-1]
for j, lab in enumerate(labs):
    nn, v = share[lab]
    axs.plot([0, v], [j, j], color="black", lw=0.6); axs.plot([v], [j], "o", ms=3.5, mfc="black" if lab in ("Bronze Age ships", "Stone Age boats") else "white", mec="black", mew=0.6)
axs.set_yticks(range(len(labs))); axs.set_yticklabels([f"{l} ({share[l][0]:,})" for l in labs], fontsize=7)
axs.set_xlim(0, 1); axs.set_xlabel("share in the ships' cells")
for sp in ("top", "right"): axs.spines[sp].set_visible(False)
fig.text(0.52, 0.265, "(c) The map does not sort motifs", fontsize=8.5, fontweight="bold", va="top")
fig.text(0.0, 0.995, f"(a) {n:,} outlines placed by silhouette similarity, one per occupied cell; hatched, the recorders' marks", fontsize=8.5, fontweight="bold", va="top")
save(fig, "plate_petro")
out = dict(n=n, n_excluded=int(exc.sum()), mark_cells=int(markcell.sum()), cells_any=int((cnt>0).sum()), excl_in_markcells=round(float(markcell[cell[exc]].mean()),3), G=G, occupied=int(occ), half_in_share_of_cells=round(half, 3), ship_cells_94=k, ship_cells=int((sc > 0).sum()),
           shares={k_: [v[0], round(v[1], 3)] for k_, v in share.items()})
json.dump(out, open("petro.json", "w"), indent=1); print(out)
