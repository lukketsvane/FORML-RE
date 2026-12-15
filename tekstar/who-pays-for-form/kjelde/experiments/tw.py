"""Tile world of section 5.1, as in the supplement's notebook (cell 3), plus drawing helpers in black ink."""
import numpy as np, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------------------------------------------------------- model (copied from the notebook)
H, W = 3, 4; NC = H * W; NT = 1 << NC
bits = ((np.arange(NT)[:, None] >> np.arange(NC)) & 1).astype(np.int8)
nfill = bits.sum(1); rho = nfill / NC
rr, cc = np.meshgrid(np.arange(H), np.arange(W), indexing="ij")
maps = []
for fr in (0, 1):
    for sg in (1, -1):
        for t in range(W):
            r2 = (H - 1 - rr) if fr else rr
            maps.append(dict(fr=fr, sg=sg, t=t, perm=(r2 * W + (sg * cc + t) % W).ravel()))
inv = np.stack([(bits[:, m["perm"]] == bits).all(1) for m in maps], axis=1)
def mi(fr, sg, t): return next(i for i, m in enumerate(maps) if (m["fr"], m["sg"], m["t"]) == (fr, sg, t))

def orbit_labels(perms):
    par = list(range(NC))
    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for p in perms:
        for i in range(NC):
            a, b = f(i), f(int(p[i]))
            if a != b: par[a] = b
    roots = [f(i) for i in range(NC)]
    lab = {r: k for k, r in enumerate(sorted(set(roots)))}
    return np.array([lab[r] for r in roots])

K = np.array([orbit_labels([maps[m]["perm"] for m in np.flatnonzero(inv[x])]).max() + 1 for x in range(NT)])
pref = np.log2(inv.sum(1))
programs = {"free": [], "mirror_h": [mi(1, 1, 0)], "mirror_v": [mi(0, -1, 0)], "mirror_v_offset": [mi(0, -1, 1)],
            "rotate": [mi(1, -1, 0)], "glide": [mi(1, 1, W // 2)], "half_repeat": [mi(0, 1, W // 2)],
            "mirror_hv": [mi(1, 1, 0), mi(0, -1, 0)]}
prog = []
for name, gens in programs.items():
    lab = orbit_labels([maps[g]["perm"] for g in gens])
    fix = inv[:, gens].all(1) if gens else np.ones(NT, bool)
    prog.append(dict(name=name, lab=lab, o=lab.max() + 1, fix=fix))
P_S = 1 / len(prog)
mu_stamp = np.zeros(NT); cost_stamp = np.full(NT, np.inf)
for p in prog:
    mu_stamp[p["fix"]] += P_S * 0.5 ** p["o"]
    filled_orbits = np.array([len(set(p["lab"][bits[x] == 1])) for x in range(NT)])
    cost_stamp = np.where(p["fix"], np.minimum(cost_stamp, filled_orbits + 1), cost_stamp)
mu_stitch = np.full(NT, 1 / NT); cost_stitch = nfill + 1.0
lamL = ((rho - 0.5) / 0.5) ** 2
A_COST, A_L, A_SYM = 0.3, 2.0, 0.4
def Phi(cost, a_cost=A_COST, a_L=A_L, a_sym=A_SYM): return a_cost * cost + a_L * lamL - a_sym * pref
def gibbs(mu, phi, beta=1.0):
    w = mu * np.exp(-beta * (phi - phi.min())); return w / w.sum()
P0 = {"stamp": gibbs(mu_stamp, Phi(cost_stamp)), "stitch": gibbs(mu_stitch, Phi(cost_stitch))}
MU = {"stamp": mu_stamp, "stitch": mu_stitch}; COST = {"stamp": cost_stamp, "stitch": cost_stitch}
lab_mat = np.stack([p["lab"] for p in prog]); pow2 = (1 << np.arange(NC))
def sample_stamp(n, g):
    s = g.integers(0, len(prog), n); f = g.integers(0, 2, (n, NC))
    return (np.take_along_axis(f, lab_mat[s], axis=1) * pow2).sum(1)
def tile_of(bitvec): return int((np.asarray(bitvec) * pow2).sum())

# ---------------------------------------------------------------- drawing
FONTS = pathlib.Path(__file__).resolve().parent.parent / "fonts_full"
for f in FONTS.glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": "Crimson Pro", "font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8,
    "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "lines.linewidth": 0.8, "text.color": "black", "axes.edgecolor": "black", "axes.labelcolor": "black",
    "xtick.color": "black", "ytick.color": "black", "pdf.fonttype": 42, "savefig.dpi": 1200,
    "mathtext.fontset": "custom", "mathtext.rm": "Crimson Pro", "mathtext.it": "Crimson Pro:italic",
    "mathtext.bf": "Crimson Pro:bold", "mathtext.fallback": "cm",
})
TW_IN = 400 / 72          # text width in inches (141.1 mm)
TH_IN = 518 / 72          # plate height available under the \Plate macro

def band_img(tiles, reps=1, gap_rows=1, gap_cols=0, cols=1, pad=0):
    """Raster of bands: tiles listed in reading order, `cols` bands per row, each band `reps` repeats.
    1 = ink, 0 = paper."""
    tiles = list(tiles); n = len(tiles); rows = (n + cols - 1) // cols
    bw = W * reps; Ht = rows * H + (rows - 1) * gap_rows; Wt = cols * bw + (cols - 1) * gap_cols
    img = np.zeros((Ht + 2 * pad, Wt + 2 * pad), np.uint8)
    for k, x in enumerate(tiles):
        r, c = divmod(k, cols)
        t = bits[x].reshape(H, W)
        img[pad + r * (H + gap_rows): pad + r * (H + gap_rows) + H, pad + c * (bw + gap_cols): pad + c * (bw + gap_cols) + bw] = np.tile(t, (1, reps))
    return img

def show_bits(ax, img, extent=None):
    """Draw a 0/1 raster as pure black on white, no interpolation."""
    ax.imshow(1 - img, cmap="gray", vmin=0, vmax=1, interpolation="nearest", extent=extent, aspect="equal")

def clean(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)

def save(fig, name, outdir="plates"):
    pathlib.Path(outdir).mkdir(parents=True, exist_ok=True)
    fig.savefig(f"{outdir}/{name}.pdf", facecolor="white")
    fig.savefig(f"{outdir}/{name}.png", dpi=220, facecolor="white")
    plt.close(fig)
