"""Felles lasting, silhuettar og stil for stolatlaset (svartblekk, Crimson Pro, mono for tal)."""
import os, pathlib, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.font_manager as fm
from PIL import Image

UT = pathlib.Path(os.environ.get('UT', '/home/claude/stol'))
FIG = pathlib.Path(os.environ.get('FIG', '/home/claude/stol/fig')); FIG.mkdir(parents=True, exist_ok=True)
FONTAR = pathlib.Path(os.environ.get('FONTAR', '/home/claude/fonts'))
SEED = 20261205
SIDE = (6.496, 9.41)          # 165 x 239 mm, same som «Fem utforskingar»

META = pd.read_csv(UT / 'meta.csv')
META['gruppe'] = META.stil.map(lambda s: None)  # fyllt under
_npz = np.load(UT / 'sil.npz')
R64 = dict(zip(_npz['ids'], _npz['r']))

_cache = {}
def sil(oid):
    """Silhuett som bool-tabell (True = stol), beskoren, lengste side 512."""
    if oid not in _cache:
        _cache[oid] = ~np.asarray(Image.open(UT / 'sil' / f'{oid}.png').convert('1'))
    return _cache[oid]

def snu(m, cx):
    """Spegl slik at tyngda ligg til venstre."""
    return m[:, ::-1] if cx > 0.5 else m

def lerret(w, h):
    return np.zeros((h, w), np.float32)          # 0 = kvitt, 1 = svart

def lim(L, m, x, y, h, w=None, alpha=1.0, anker='botn'):
    """Lim silhuett m inn i lerretet L med høgd h px. (x, y) = midt-botn (anker='botn') eller midtpunkt."""
    hh, ww = m.shape
    h = max(1, int(round(h)))
    w = max(1, int(round(w if w else ww * h / hh)))
    im = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
    x0 = int(round(x - w / 2)); y0 = int(round(y - h)) if anker == 'botn' else int(round(y - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(L.shape[1], x0 + w), min(L.shape[0], y0 + h)
    if xb <= xa or yb <= ya:
        return
    sub = im[ya - y0:yb - y0, xa - x0:xb - x0] * alpha
    L[ya:yb, xa:xb] = 1 - (1 - L[ya:yb, xa:xb]) * (1 - sub)

def vis(ax, L, extent=None, **kw):
    ax.imshow(1 - L, cmap='gray', vmin=0, vmax=1, extent=extent, interpolation='antialiased', **kw)

def vis_a(ax, L, extent=None, **kw):
    """Silhuettlag med gjennomsiktig bakgrunn (svart blekk, alfa = dekning)."""
    rgba = np.zeros(L.shape + (4,), np.float32); rgba[..., 3] = L
    ax.imshow(rgba, extent=extent, interpolation='antialiased', **kw)

def nk(v, d=2): return f'{v:.{d}f}'.replace('.', ',').replace('-', '−')
def tal(n): return f'{int(n):,}'.replace(',', ' ')

GRUPPER = {
    'renessanse': ['Renessanse', 'Middelalder'],
    'barokk': ['Barokk', 'Régence', 'Queen Anne'],
    'rokokko': ['Rokokko', 'Chippendale / Rokokko', 'Chippendale'],
    'nyklassisisme': ['Nyklassisisme', 'Hepplewhite', 'Louis XVI', 'Sheraton', 'Klassisisme'],
    'empire': ['Empire', 'Regency', 'Biedermeier'],
    'historisme': ['Historisme', 'Nyrokokko', 'Nybarokk', 'Wiener bentwood / Historisme', 'Dragestil'],
    'viktorianisme': ['Viktorianisme'],
    'jugend': ['Jugend/Art Nouveau', 'Jugend / Art Nouveau', 'Jugend', 'Arts and Crafts'],
    'art deco': ['Art Deco / Tidleg modernisme'],
    'funksjonalisme': ['Funksjonalisme', 'Bauhaus', 'Nordisk funksjonalisme', 'Modernisme'],
    'modernisme': ['Modernisme / Midtjahrhundre', 'Midtjahrhundre modernisme', 'Skandinavisk modernisme', 'Etterkrigsmodernisme', 'Pop / Plastisk modernisme'],
    'postmodernisme': ['Postmodernisme', 'Memphis / Postmodernisme'],
    'samtid': ['Samtidsdesign']}
STIL_KORT = {v: k for k, vs in GRUPPER.items() for v in vs}
STILAR = list(GRUPPER)
def stil(s):
    return STIL_KORT.get(s, None) if isinstance(s, str) else None
META['gruppe'] = META.stil.map(stil)

# ---------- stil: svart blekk, Crimson Pro ----------
for _f in sorted(FONTAR.glob('*.ttf')): fm.fontManager.addfont(str(_f))
plt.rcParams.update({'font.family': 'Crimson Pro', 'font.size': 9, 'axes.titlesize': 10, 'axes.labelsize': 9,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'savefig.dpi': 400, 'figure.dpi': 100, 'axes.unicode_minus': True, 'text.color': 'k',
    'axes.edgecolor': 'k', 'axes.labelcolor': 'k', 'xtick.color': 'k', 'ytick.color': 'k', 'legend.frameon': False,
    'mathtext.fontset': 'stix', 'axes.formatter.use_locale': False})
MONO = 'DejaVu Sans Mono'

def side(tittel, nr, under=None):
    fig = plt.figure(figsize=SIDE)
    fig.text(0.075, 0.965, tittel, fontsize=8.5, ha='left', va='top', style='italic')
    fig.text(0.925, 0.965, str(nr), fontsize=8.5, ha='right', va='top')
    fig.add_artist(plt.Line2D([0.075, 0.925], [0.955, 0.955], lw=0.4, color='k'))
    return fig

def overskrift(fig, y, tekst, under=None, x=0.075):
    fig.text(x, y, tekst, fontsize=17, ha='left', va='top', fontweight='bold')
    if under:
        fig.text(x, y - 0.034, under, fontsize=10, ha='left', va='top', style='italic')

def bokstav(ax, b, tittel='', x=0.0, y=1.02):
    ax.annotate(b, (x, y), xycoords='axes fraction', fontsize=11, fontweight='bold', ha='left', va='bottom')
    if tittel:
        ax.annotate(tittel, (x, y), xycoords='axes fraction', xytext=(11, 0), textcoords='offset points',
                    fontsize=10, ha='left', va='bottom', style='italic')

def lagre(fig, namn):
    fig.savefig(FIG / f'{namn}.pdf')
    fig.savefig(FIG / f'{namn}.png', dpi=200)
    plt.close(fig)

import textwrap
def brodtekst(fig, x, y, s, breidd=112, size=8.5, **kw):
    """Biletekst: avsnitt skilde med \\n\\n, kvart avsnitt bryte til breidd teikn."""
    linjer = '\n\n'.join(textwrap.fill(a, breidd) for a in s.split('\n\n'))
    return fig.text(x, y, linjer, fontsize=size, va='top', linespacing=1.45, **kw)
