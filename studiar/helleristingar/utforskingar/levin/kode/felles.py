"""Felles lasting, rastrering og stil for dei visuelle utforskingane (svartblekk, Crimson Pro)."""
import json, re, os, pathlib
import numpy as np, cv2
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.font_manager as fm

ATLAS = pathlib.Path(os.environ.get('ATLAS', '/mnt/user-data/uploads/petroglyf.iverfinne.no/website/atlas'))
STOYFIL = pathlib.Path(os.environ.get('STOY', '/mnt/user-data/uploads/petroglyf.iverfinne.no/database/research/helleristingar-som-sinn/stoy-fjerna.json'))
UT = pathlib.Path(os.environ.get('UT', '/home/claude/utf/ut')); UT.mkdir(parents=True, exist_ok=True)
CACHE = UT / 'cache'; CACHE.mkdir(exist_ok=True)
FONTAR = pathlib.Path(os.environ.get('FONTAR', '/home/claude/fonts'))
SEED = 20261205

_d = json.loads((ATLAS / 'figures.json').read_bytes()); ix = {f: i for i, f in enumerate(_d['fields'])}; rows = _d['rows']; N = len(rows)
def col(name, table=None):
    v = [r[ix[name]] for r in rows]
    return np.array([_d[table][x] for x in v], dtype=object) if table else np.array(v, dtype=object)
lat = col('lat').astype(float); lon = col('lon').astype(float)
cls = col('motif_class', 'motif_classes').astype(str); med = col('media_type', 'media_types').astype(str)
ctry = col('country', 'countries').astype(str); site = col('site').astype(str); fid = col('id').astype(str)
reg = col('region', 'regions').astype(str)
EX = set(json.loads((ATLAS / 'excluded-figures.json').read_bytes())) | set(json.loads((ATLAS / 'review-figures.json').read_bytes()))
STOY = set(json.loads(STOYFIL.read_bytes()))
keep = np.array([i not in EX and i not in STOY for i in fid])
SCENES = json.loads((ATLAS / 'scenes.json').read_bytes())['scenes']
ark = np.full(N, -1, int)                       # dokumentasjonsark (scene) for kvar figur
for _n, _s in enumerate(SCENES):
    for _m in _s['members']: ark[int(_m[0])] = _n

_T = None
def thumbs():
    global _T
    if _T is None:
        _T = []
        for s in range((N + 999) // 1000): _T += json.loads((ATLAS / f'thumbs-{s}.json').read_bytes())
        assert len(_T) == N
    return _T
def contours(path):
    cs = []
    for sub in re.split('M', path)[1:]:
        v = np.array(re.sub('[LZ,]', ' ', sub).split(), dtype=np.float64)
        if len(v) >= 6 and len(v) % 2 == 0: cs.append(v.reshape(-1, 2))
    return cs
def rast(i, size=96):
    m = np.zeros((size, size), np.uint8); cs = contours(thumbs()[i])
    if cs: cv2.fillPoly(m, [np.rint(p * (size - 1) / 100).astype(np.int32) for p in cs], 255)
    return m
def hav(la1, lo1, la2, lo2):
    p = np.pi / 180; a = np.sin((la2 - la1) * p / 2) ** 2 + np.cos(la1 * p) * np.cos(la2 * p) * np.sin((lo2 - lo1) * p / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(a))
def nk(v, d=2): return f'{v:.{d}f}'.replace('.', ',').replace('-', '−')
def tal(n): return f'{n:,}'.replace(',', ' ')

# ---------- stil: svart blekk, Crimson Pro, mono for tal ----------
for _f in sorted(FONTAR.glob('*.ttf')): fm.fontManager.addfont(str(_f))
plt.rcParams.update({'font.family': 'Crimson Pro', 'font.size': 10, 'axes.titlesize': 11, 'axes.labelsize': 10,
    'xtick.labelsize': 9, 'ytick.labelsize': 9, 'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5,
    'xtick.major.size': 3, 'ytick.major.size': 3, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'savefig.dpi': 300, 'figure.dpi': 100, 'axes.unicode_minus': True, 'text.color': 'k',
    'axes.edgecolor': 'k', 'axes.labelcolor': 'k', 'xtick.color': 'k', 'ytick.color': 'k', 'legend.frameon': False,
    'mathtext.fontset': 'stix'})
MONO = dict(family='DejaVu Sans Mono', size=7.5)
TW = 5.55                                        # tekstbreidd i boka, tommar
def bare(ax): ax.set_aspect('equal'); ax.axis('off')
def bokstav(ax, b, tittel, x=-0.02, y=1.06):
    ax.text(x, y, b, transform=ax.transAxes, fontsize=12, fontweight='bold', ha='left', va='bottom')
    ax.text(x + 0.06, y, tittel, transform=ax.transAxes, fontsize=11, ha='left', va='bottom')
def lagre(fig, navn):
    fig.savefig(UT / f'{navn}.pdf'); fig.savefig(UT / f'{navn}.png', dpi=200); plt.close(fig)
from matplotlib.ticker import FuncFormatter
def _kf(v, p=None):
    s = f'{v:.10g}'
    if 'e' in s: s = f'{v:.3f}'
    s = s.replace('-', '−').replace('.', ',')
    return '0' if s in ('0', '−0') else s
def komma(ax, x=True, y=True):
    if x: ax.xaxis.set_major_formatter(FuncFormatter(_kf))
    if y: ax.yaxis.set_major_formatter(FuncFormatter(_kf))
