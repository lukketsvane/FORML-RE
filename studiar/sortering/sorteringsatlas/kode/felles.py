"""Stil for sorteringsatlaset: svartblekk, Crimson Pro, mono for tal (same som stolatlaset)."""
import os, json, pathlib, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.font_manager as fm, matplotlib.ticker as mt

FIG = pathlib.Path(os.environ.get('FIG', '/home/claude/atlas/fig')); FIG.mkdir(parents=True, exist_ok=True)
DATA = pathlib.Path('/home/claude/atlas'); LED = pathlib.Path('/home/claude/labtest')
SIDE = (6.496, 9.41)
for _f in sorted(pathlib.Path('/home/claude/fonts').glob('*.ttf')): fm.fontManager.addfont(str(_f))
plt.rcParams.update({'font.family': 'Crimson Pro', 'font.size': 9, 'axes.titlesize': 10, 'axes.labelsize': 9,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'savefig.dpi': 400, 'figure.dpi': 100, 'axes.unicode_minus': True, 'text.color': 'k',
    'axes.edgecolor': 'k', 'axes.labelcolor': 'k', 'xtick.color': 'k', 'ytick.color': 'k', 'legend.frameon': False,
    'mathtext.fontset': 'stix', 'hatch.linewidth': 0.5})
MONO = 'DejaVu Sans Mono'
def nk(v, d=1): return f'{v:.{d}f}'.replace('.', ',').replace('-', '−')
def tal(n): return f'{int(n):,}'.replace(',', ' ')
def komma(ax, axis='y', d=0):
    f = mt.FuncFormatter(lambda v, p: nk(v, d))
    (ax.yaxis if axis == 'y' else ax.xaxis).set_major_formatter(f)
def side(nr, tittel='Sorteringsatlas'):
    fig = plt.figure(figsize=SIDE)
    fig.text(0.075, 0.965, tittel, fontsize=8.5, ha='left', va='top', style='italic')
    fig.text(0.925, 0.965, str(nr), fontsize=8.5, ha='right', va='top')
    fig.add_artist(plt.Line2D([0.075, 0.925], [0.955, 0.955], lw=0.4, color='k'))
    return fig
def overskrift(fig, y, tekst, under=None, x=0.075):
    fig.text(x, y, tekst, fontsize=17, ha='left', va='top', fontweight='bold')
    if under: fig.text(x, y - 0.034, under, fontsize=10, ha='left', va='top', style='italic')
def bokstav(ax, b, tittel='', x=0.0, y=1.02, fs=10):
    ax.annotate(b, (x, y), xycoords='axes fraction', fontsize=fs + 1, fontweight='bold', ha='left', va='bottom')
    if tittel: ax.annotate(tittel, (x, y), xycoords='axes fraction', xytext=(11, 0), textcoords='offset points', fontsize=fs, ha='left', va='bottom', style='italic')
def brodtekst(fig, y, tekst, x=0.075, w=0.85, fs=9.2, lh=1.75):
    import textwrap
    # enkel ombrekking etter teiknbreidd (Crimson Pro ~ 0,45 em)
    chars = int(w * SIDE[0] * 72 / (fs * 0.405))
    linjer = []
    for avsnitt in tekst.split('\n'):
        linjer += textwrap.wrap(avsnitt, chars) or ['']
    fig.text(x, y, '\n'.join(linjer), fontsize=fs, ha='left', va='top', linespacing=lh)
def lagre(fig, namn):
    fig.savefig(FIG / f'{namn}.pdf'); fig.savefig(FIG / f'{namn}.png', dpi=200); plt.close(fig)
def agg(lab):
    """Del celler der båe naboane er av same slag (kant = same, som i laboratoriet)."""
    a = np.asarray(lab); N = len(a)
    l = np.r_[True, a[1:] == a[:-1]]; r = np.r_[a[:-1] == a[1:], True]
    return (l & r).mean()
def last_dump(N=50):
    d = json.load(open(DATA / f'dump_{N}.json'))
    for o in d:
        for r in o['runs']:
            r['L'] = np.array([[int(ch) for ch in s] for s in r['HL']], np.int8)
            if r['HV']: r['V'] = np.array(r['HV'], np.int16)
    return {o['name']: o for o in d}
NAMN = {'b+b (berre etikett)': 'berre etikett', 'b+s (Levin)': 'boble + utval', 'b+i (Levin)': 'boble + innsetjing'}
