
import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
try:
    _helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-figure-style/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
    exec(pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found").read_text(encoding="utf-8"))
except OSError:
    print("figure helpers not loaded")
    apply_figure_style = lambda **k: __import__('matplotlib').rcParams.update({'axes.labelsize': 11.0, 'axes.linewidth': 0.6, 'axes.spines.right': False, 'axes.spines.top': False, 'axes.titlelocation': 'left', 'axes.titlesize': 11.0, 'font.family': ['sans-serif'], 'font.sans-serif': ['Crimson Pro', 'DejaVu Sans'], 'font.size': 11.0, 'legend.fontsize': 10.0, 'legend.frameon': False, 'patch.linewidth': 0.6, 'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.bbox': 'tight', 'savefig.dpi': 400.0, 'xtick.labelsize': 9.0, 'xtick.major.size': 3.0, 'xtick.major.width': 0.6, 'ytick.labelsize': 9.0, 'ytick.major.size': 3.0, 'ytick.major.width': 0.6})   # utan hjelparane: det same som apply_figure_style(font='Crimson Pro', sizes=(11, 10, 9), frame='open') set
    set_frame = panel_letter = goodness_arrow = lambda *a, **k: None
    panel_crops = lambda *a, **k: {}
    render_check = lambda *a, **k: dict.fromkeys(("overlaps", "outside", "cut", "small", "on_data"), ())

import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; import matplotlib.font_manager as fm
from matplotlib.path import Path as MPath; from matplotlib.patches import PathPatch, FancyArrowPatch
for _f in sorted(pathlib.Path('/root/.fonts/crimsonpro').glob('*.ttf')): fm.fontManager.addfont(str(_f))
apply_figure_style(font='Crimson Pro', sizes=(11, 10, 9), frame='open')
plt.rcParams.update({'pdf.fonttype': 42, 'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.major.size': 3, 'ytick.major.size': 3, 'savefig.dpi': 300, 'figure.dpi': 100, 'axes.unicode_minus': True, 'font.family': 'Crimson Pro'})
TW = 5.55                                   # tekstbreidd 141 mm
BOK = RES / 'figurar'; BOK.mkdir(exist_ok=True)
def nk(v, d=2): return f'{v:.{d}f}'.replace('.', ',').replace('-', '−')
def canon_rings(rec, ud=None, tol=0.0015):
    """Ringar dreidde til vassrett lengdeakse, kjøl ned om ud er gjeve; einingar = del av lengda; y opp."""
    Q, s, _ = prep(rec['rings']); g = geom(Q); a = -g['th']; c = np.array([g['cx'], g['cy']]); Rm = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); P = [(q - c) @ Rm.T for q in Q]
    allp = np.vstack(P); lo, hi = allp.min(0), allp.max(0); L = (hi - lo)[0]; out = []
    for p in P:
        q = (p - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2]) / L; q[:, 1] *= (1 if ud else -1)
        if tol: q = cv2.approxPolyDP(q.astype(np.float32).reshape(-1, 1, 2), tol, True).reshape(-1, 2)
        if len(q) >= 3: out.append(q)
    return out, g['ext1'] / s, (hi - lo)[1] / L
def map_rings(rec, tol=0.002):
    out = []
    for r in rec['rings']:
        q = np.asarray(r, float)[:, :2]
        if tol: q0 = q[0].copy(); q = cv2.approxPolyDP((q - q0).astype(np.float32).reshape(-1, 1, 2), tol, True).reshape(-1, 2).astype(float) + q0
        if len(q) >= 3: out.append(q)
    return out
def put_rings(ax, rings, x=0.0, y=0.0, k=1.0, fc='k', ec='none', lw=0.0, ls='-', zorder=2, alpha=1.0):
    V, Cd = [], []
    for q in rings:
        V += (q * k + [x, y]).tolist() + [[0, 0]]; Cd += [MPath.MOVETO] + [MPath.LINETO] * (len(q) - 1) + [MPath.CLOSEPOLY]
    pa = PathPatch(MPath(V, Cd), fc=fc, ec=ec, lw=lw, ls=ls, zorder=zorder, alpha=alpha, fill=(fc != 'none')); pa.get_path().should_simplify = False; ax.add_patch(pa); return pa
def bare(ax): ax.set_aspect('equal'); ax.axis('off')
def lagre(fig, navn, sjekk=True):
    fig.savefig(BOK / (navn + '.pdf')); (CACHE / 'prev').mkdir(exist_ok=True); fig.savefig(CACHE / 'prev' / (navn + '.png'), dpi=130)
    rc = render_check(fig, final_width_in=TW, min_pt=7) if sjekk else {}; plt.close(fig); return {k: v for k, v in rc.items() if v}
