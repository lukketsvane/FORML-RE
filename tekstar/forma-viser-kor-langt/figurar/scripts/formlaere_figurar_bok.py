import json, pathlib
import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Ellipse, Arc
from matplotlib.ticker import FuncFormatter, FixedLocator, NullLocator
from matplotlib.lines import Line2D
from matplotlib.collections import LineCollection
from PIL import Image
from scipy.stats import gaussian_kde
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from matplotlib.transforms import Affine2D, ScaledTranslation

INK = '#000000'
SERIF = ['Crimson Pro', 'Crimson Text', 'DejaVu Serif']
W = 5.55
LANG = 'nn'
IMG1 = None
PETRO = None
HER = pathlib.Path(__file__).resolve().parent
FD = HER.parent / 'tables'
UT = HER.parent / 'figures'
FORSOK = None
STYRKE = None
KVIT = dict(fc='white', ec='none', pad=0.8)
PRIKK = (0, (1, 1.6))
STREK = (0, (3.5, 2))


def L(nn, en):
    return nn if LANG == 'nn' else en


def tal(v, nd=2):
    s = f'{round(v, nd) + 0.0:.{nd}f}'
    return (s.replace('.', ',') if LANG == 'nn' else s).replace('-', '−')


def stil():
    from matplotlib import font_manager
    import os
    for d in [x for x in (os.environ.get('FONTAR'),) if x] + ['/root/.fonts/plater', '/root/.fonts/crimsonpro', str(pathlib.Path.home() / '.fonts'),
                                                          '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext']:
        for mon in ('Crimson*.ttf', 'NanumPen*.ttf'):
            for f in sorted(pathlib.Path(d).glob(mon)):
                font_manager.fontManager.addfont(str(f))
    mpl.rcParams.update({
        'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'legend.fontsize': 8.5,
        'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'axes.titlelocation': 'left',
        'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False,
        'patch.linewidth': 0.6, 'savefig.dpi': 400, 'savefig.bbox': 'tight', 'pdf.fonttype': 42, 'ps.fonttype': 42})
    have = {f.name for f in font_manager.fontManager.ttflist}
    mpl.rcParams.update({
        'font.family': [f for f in SERIF if f in have], 'font.serif': SERIF, 'font.monospace': ['DejaVu Sans Mono'],
        'mathtext.fontset': 'custom', 'mathtext.rm': 'Crimson Text', 'mathtext.it': 'Crimson Text:italic',
        'mathtext.bf': 'Crimson Text:bold', 'mathtext.fallback': 'stix',
        'axes.edgecolor': INK, 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': INK, 'ytick.color': INK,
        'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.major.size': 3,
        'ytick.major.size': 3, 'lines.linewidth': 0.9, 'lines.solid_capstyle': 'butt',
        'hatch.linewidth': 0.4, 'hatch.color': INK, 'axes.unicode_minus': True})


SPORSMAL = {
    'figur1': ('kva gjer setet?', 'what does the seat do?'),
    'figur2': ('kven er designar?', 'who is a designer?'),
    'figur3': ('kvifor står det tomt?', 'why does it stand empty?'),
    'figur4': ('kva kunne slått lova?', 'what could beat the law?'),
    'figur5': ('kva heldt, og kva fall?', 'what held, and what failed?'),
    'figur6': ('kor langt når handa?', 'how far does the hand reach?'),
    'figur7': ('følgjer arbeidet avviket?', 'does the work follow the deviation?'),
    'figur8': ('kva kjem att?', 'what comes back?'),
    'figur9': ('kven held det ingen held åleine?', 'who holds what none holds alone?'),
}


def sporsmal(fig, tekst):
    fig.canvas.draw()
    bb = fig.get_tightbbox(fig.canvas.get_renderer())
    fig.text(bb.x0 / fig.get_figwidth(), (bb.y0 - 0.16) / fig.get_figheight(), tekst, family='Nanum Pen', fontsize=14,
             ha='left', va='top')


def hode(fig, items, dy=0.014):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    bbs = [a.get_tightbbox(r).transformed(inv) for a, *_ in items]
    y = max(b.y1 for b in bbs) + dy
    lh = 12.0 / (fig.get_figheight() * 72)
    for (a, b, t, s), bb in zip(items, bbs):
        x = min(bb.x0, a.get_position().x0)
        y1 = y + lh if s else y
        fig.text(x, y1, b, fontsize=10, fontweight='bold', ha='left', va='baseline')
        fig.text(x + 0.021, y1, t, fontsize=10, fontweight='semibold', ha='left', va='baseline')
        if s:
            fig.text(x + 0.021, y, s, fontsize=8.5, style='italic', ha='left', va='baseline')


def pil(ax, a, b, rad_=0.0, lw=0.6, ms=7, ls='-', col=INK, z=3, hode_='-|>'):
    p = FancyArrowPatch(a, b, arrowstyle=hode_, mutation_scale=ms, lw=lw, color=col, linestyle=ls,
                        connectionstyle=f'arc3,rad={rad_}', zorder=z, shrinkA=0, shrinkB=0)
    ax.add_patch(p)
    return p


def pille(ax, x, y, s, fs=7.5, ha='center'):
    ax.text(x, y, s, ha=ha, va='center', fontsize=fs, color='white', zorder=8,
            bbox=dict(boxstyle='round,pad=0.3,rounding_size=0.55', fc=INK, ec=INK, lw=0))


def mono(ax, x, y, s, fs=7.5, **k):
    return ax.text(x, y, s, family='monospace', fontsize=fs, **k)


def mt(ax):
    ax.tick_params(labelfontfamily='monospace', labelsize=7.5)


def tom(ax):
    ax.set_axis_off()


def aksepilar(ax, x0, y0, x1, y1, xl, yl, fs=8.5):
    pil(ax, (x0, y0), (x1, y0), lw=0.5)
    pil(ax, (x0, y0), (x0, y1), lw=0.5)
    ax.text(x1, y0 - 0.035 * (y1 - y0), xl, ha='right', va='top', fontsize=fs)
    ax.text(x0 - 0.035 * (x1 - x0), y1, yl, ha='right', va='top', fontsize=fs, rotation=90)


def berre_x(ax):
    ax.spines['left'].set_visible(False)
    ax.set_yticks([])


def lagre(fig, namn):
    p = UT / 'bok' / f'{namn}.pdf'
    p.parent.mkdir(parents=True, exist_ok=True)
    if namn in SPORSMAL:
        sporsmal(fig, L(*SPORSMAL[namn]))
    fig.savefig(p)
    plt.close(fig)
    print(p)
    return p


def diamant(cx, cy, hw, hh):
    return [(cx + hw, cy), (cx, cy + hh), (cx - hw, cy), (cx, cy - hh)]


def kjegle(ax, cx, cy, hw, hh, lw=0.8, ls='-', fc='none', z=2, ec=INK):
    ax.add_patch(Polygon(diamant(cx, cy, hw, hh), closed=True, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))


def klipp(subj, clip):
    def inne(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

    def kryss(p1, p2, a, b):
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = a
        x4, y4 = b
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inn, out = out, []
        if not inn:
            break
        s = inn[-1]
        for e in inn:
            if inne(e, a, b):
                if not inne(s, a, b):
                    out.append(kryss(s, e, a, b))
                out.append(e)
            elif inne(s, a, b):
                out.append(kryss(s, e, a, b))
            s = e
    return out


def stolglyph(ax, x, y, h, p, d, s, svart=False, lw=0.8, z=4):
    xb, xf = x - d * s / 2, x + d * s / 2
    ys = y + (h - p) * s
    ax.plot([xf - 0.06 * d * s] * 2, [y, ys], color=INK, lw=lw, zorder=z)
    ax.plot([xb, xb], [y, ys + 40 * s], color=INK, lw=lw, zorder=z)
    ax.add_patch(Rectangle((xb, ys), d * s, p * s, fc=INK if svart else 'white', ec=INK, lw=lw * 0.8, zorder=z))
    ax.plot([xb, xf], [ys, ys], color=INK, lw=lw * 1.5, zorder=z + 0.1)


def fig2():
    fig = plt.figure(figsize=(W, 5.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 0.9], wspace=0.3, left=0.02, right=0.98, top=0.9, bottom=0.5)
    gs2 = fig.add_gridspec(1, 1, left=0.2, right=0.98, top=0.36, bottom=0.04)
    ax = fig.add_subplot(gs[0])
    ax.set_xlim(-1.75, 2.05)
    ax.set_ylim(-1.95, 1.95)
    ax.set_aspect('equal')
    tom(ax)
    kjegle(ax, 0, 0, 1.0, 1.3, lw=0.9, fc='white', z=1)
    ax.add_patch(Arc((0, 0), 2.0, 0.62, theta1=0, theta2=180, ls=PRIKK, lw=0.7, color=INK, zorder=2))
    ax.add_patch(Arc((0, 0), 2.0, 0.62, theta1=180, theta2=360, lw=0.7, color=INK, zorder=2))
    pil(ax, (0, 1.3), (0, 1.72))
    pil(ax, (0, -1.3), (0, -1.72))
    pil(ax, (1.0, 0), (1.95, 0))
    ax.text(0, 1.76, L('framtid', 'future'), ha='center', va='bottom', fontsize=8.5)
    ax.text(0, -1.76, L('fortid', 'past'), ha='center', va='top', fontsize=8.5)
    ax.text(1.5, -0.08, L('romleg\nrekkjevidd', 'spatial\nreach'), ha='center', va='top', fontsize=8.5, linespacing=1.1)
    ax.text(-0.62, 0.72, r'$\Gamma(A)$', ha='right', va='bottom', fontsize=10)
    ax.plot(0, 0, 'o', ms=3.4, color=INK, zorder=5)
    ax.text(0, -0.37, L('her og no', 'here and now'), ha='center', va='top', fontsize=7.5, style='italic', zorder=4)
    ax.plot(0, 0.86, 'o', ms=5, mfc=INK, mec=INK, zorder=5)
    ax.text(0, 0.72, L('set i gang', 'moves it'), ha='center', va='top', fontsize=8, style='italic')
    ax.plot(1.2, 1.15, 'o', ms=5, mfc='white', mec=INK, mew=0.8, zorder=5)
    ax.text(1.2, 1.27, L('set ikkje i gang', 'does not'), ha='center', va='bottom', fontsize=8, style='italic')
    a1 = ax
    ax = fig.add_subplot(gs[1])
    ax.set_xlim(-0.75, 2.1)
    ax.set_ylim(-0.6, 2.25)
    ax.set_aspect('equal')
    tom(ax)
    celler = {(1, 1): L('halden', 'held'), (0, 1): L('avmakt', 'powerless'),
              (1, 0): L('likesæle', 'indifferent'), (0, 0): L('blindskap', 'blind')}
    for (i, j), s in celler.items():
        heil = (i, j) == (1, 1)
        ax.add_patch(Rectangle((i + 0.03, j + 0.03), 0.94, 0.94, fc=INK if heil else 'white', ec=INK, lw=0.6))
        ax.text(i + 0.5, j + 0.5, s, ha='center', va='center', fontsize=9 if heil else 8.5, color='white' if heil else INK,
                fontweight='semibold' if heil else 'normal', style='normal' if heil else 'italic')
    for i, s in ((0, L('nei', 'no')), (1, L('ja', 'yes'))):
        ax.text(i + 0.5, -0.06, s, ha='center', va='top', fontsize=7.5, family='monospace')
        ax.text(-0.06, i + 0.5, s, ha='right', va='center', fontsize=7.5, family='monospace')
    ax.text(1.0, -0.33, L('kapasitet', 'capacity') + r' $\kappa$', ha='center', va='top', fontsize=8.5)
    ax.text(-0.45, 1.0, L('omhug', 'care') + r' $\omega$', ha='center', va='center', fontsize=8.5, rotation=90)
    a2 = ax
    sg = gs2[0].subgridspec(3, 1, hspace=0.32)
    t = np.linspace(0, 10, 500)
    t0 = 2.6
    s = np.clip(t - t0, 0, None)
    paa = (t >= t0).astype(float)
    arb = paa * (1 - np.exp(-s / 0.25)) * np.exp(-s / 1.7) * 1.25
    rader = [(L('designar', 'designer'), paa * np.exp(-s / 1.3), arb, '-'),
             (L('formgjevar', 'form-giver'), paa * 1.0, np.zeros_like(t), '-'),
             ('manipulator', paa * (1.75 - 0.75 * np.exp(-s / 1.3)), arb, STREK)]
    for i, (namn, e, w, ls) in enumerate(rader):
        a = fig.add_subplot(sg[i])
        a.plot(t, w, color=INK, lw=0.6, ls=ls, zorder=2)
        a.plot(t, e, color=INK, lw=1.3, zorder=3)
        a.axvline(t0, color=INK, lw=0.5, ls=PRIKK)
        a.set_xlim(0, 10)
        a.set_ylim(-0.15, 2.05)
        a.set_yticks([])
        a.set_xticks([])
        a.spines['left'].set_visible(False)
        a.spines['bottom'].set_visible(i == 2)
        a.set_ylabel(namn, rotation=0, ha='right', va='center', fontsize=8.5, labelpad=4)
        if i == 0:
            a.text(9.9, 0.2, L('avvik hjå den andre', "the other's deviation"), ha='right', va='bottom', fontsize=8, style='italic')
            a.text(t0 + 1.2, 0.95, L('arbeid', 'work'), ha='left', va='bottom', fontsize=8, style='italic')
            pille(a, t0, 1.75, L('forstyrring ved $t_0$', 'perturbation at $t_0$'))
            a3 = a
        if i == 2:
            a.axhline(1.75, color=INK, lw=0.6, ls=PRIKK, xmin=0.3)
            a.text(9.9, 1.8, L('målet hans', 'his goal'), ha='right', va='bottom', fontsize=8, style='italic')
            a.set_xlabel(L('tid', 'time'), fontsize=8.5, labelpad=2, loc='right')
    hode(fig, [(a1, 'a', L('Lyskjegla set grensa', 'The light cone sets the bound'),
                L('kor langt unna eit avvik kan verke', 'how far off a deviation can act')),
               (a2, 'b', L('Halden krev begge', 'Holding needs both'), L('omhug og kapasitet, kvar for seg', 'care and capacity, each alone'))])
    hode(fig, [(a3, 'c', L('Forstyrringa skil dei tre', 'The perturbation tells them apart'),
                L('avviket hjå den andre vert auka', "the other's deviation is raised"))])
    return fig


def klump(cx, cy, rx, ry, seed, amp=0.13, n=400):
    r_ = np.random.default_rng(seed)
    th = np.linspace(0, 2 * np.pi, n)
    rr = 1 + sum(amp / k * np.cos(k * th + r_.uniform(0, 2 * np.pi)) for k in range(2, 6))
    return cx + rx * rr * np.cos(th), cy + ry * rr * np.sin(th)


def lz76(s):
    n = len(s)
    if n < 2:
        return 1
    i, k, l, c, kmax = 0, 1, 1, 1, 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n:
                c += 1
                break
        else:
            kmax = max(k, kmax)
            i += 1
            if i == l:
                c += 1
                l += kmax
                if l + 1 > n:
                    break
                i, k, kmax = 0, 1, 1
            else:
                k = 1
    return c


def grammatikk(N=100000, steg=5, seed=3):
    r_ = np.random.default_rng(seed)
    val = r_.integers(0, 4, size=(N, steg))
    teljing = {}
    for rad_ in val:
        x = 'a'
        for v in rad_:
            x = x + 'a' if v == 0 else x + 'b' if v == 1 else x + x if v == 2 else x + x[::-1]
        teljing[x] = teljing.get(x, 0) + 1
    f = pd.DataFrame({'form': list(teljing), 'n': list(teljing.values())})
    f['p'] = f.n / N
    f['K'] = [lz76(s) for s in f.form]
    return f


def fig3():
    fig = plt.figure(figsize=(W, 5.4))
    gs = fig.add_gridspec(1, 1, left=0.12, right=0.88, top=0.9, bottom=0.55)
    gsb = fig.add_gridspec(1, 2, wspace=0.4, left=0.12, right=0.985, top=0.37, bottom=0.09)
    ax = fig.add_subplot(gs[0])
    ax.set_xlim(-0.1, 10.1)
    ax.set_ylim(-0.1, 6.6)
    ax.set_aspect('equal')
    tom(ax)
    ax.add_patch(Rectangle((0, 0), 10, 6.5, fill=False, ec=INK, lw=0.7))
    ax.text(0.2, 6.3, r'$\mathbb{M}$', ha='left', va='top', fontsize=10)
    vx = np.r_[10, 10, 7.7, 7.2, 7.6, 7.1, 7.4, 7.0, 10]
    vy = np.r_[0, 6.5, 6.5, 5.3, 4.1, 3.0, 1.7, 0, 0]
    ax.add_patch(Polygon(np.c_[vx, vy], closed=True, fc='white', ec=INK, lw=0.6, hatch='////', zorder=1))
    ax.add_patch(Ellipse((8.75, 3.3), 1.4, 1.0, fc='white', ec=INK, lw=0.6, zorder=2))
    cx, cy = klump(3.35, 3.15, 2.95, 2.25, 5, amp=0.08)
    ax.plot(cx, cy, color=INK, lw=0.7, ls=STREK, zorder=3)
    fx, fy = klump(2.3, 2.6, 1.6, 1.25, 1)
    ax.plot(fx, fy, color=INK, lw=0.8, ls=PRIKK, zorder=3)
    kx, ky = klump(2.3, 2.6, 1.25, 0.95, 1)
    ax.plot(kx, ky, color=INK, lw=1.0, zorder=3)
    r_ = np.random.default_rng(2)
    a_ = r_.uniform(0, 2 * np.pi, 46)
    rr = np.sqrt(r_.uniform(0, 1, 46)) * 0.78
    ax.plot(2.3 + 1.25 * rr * np.cos(a_), 2.6 + 0.95 * rr * np.sin(a_), 'o', ms=1.9, color=INK, zorder=4)
    ax.plot([3.45, 4.1], [2.25, 1.93], color=INK, lw=0.5)
    ax.text(4.3, 1.85, L('K kjent', 'K known'), ha='left', va='center', fontsize=8, style='italic', bbox=KVIT, zorder=4)
    ax.text(2.3, 3.95, 'front', ha='center', va='bottom', fontsize=8, style='italic')
    ax.text(3.35, 5.72, L('C tenkt', 'C conceived'), ha='center', va='center', fontsize=8, style='italic')
    ax.text(0.3, 0.15, L('U utenkt', 'U unconceived'), ha='left', va='bottom', fontsize=8, style='italic')
    ax.text(8.6, 5.75, L('V forbode', 'V forbidden'), ha='center', va='center', fontsize=8, style='italic',
            bbox=dict(fc='white', ec='none', pad=1.0), zorder=4)
    ax.text(6.3, 6.15, L('ope', 'open'), ha='center', va='center', fontsize=8, style='italic')
    tomme = [(8.55, 1.0), (8.75, 3.3), (6.25, 1.0), (5.1, 4.1)]
    for k, (x, y) in enumerate(tomme, start=1):
        ax.add_patch(Ellipse((x, y), 0.64, 0.64, fc='white', ec=INK, lw=0.6, ls=PRIKK, zorder=5))
        ax.text(x, y, str(k), ha='center', va='center', fontsize=7.5, family='monospace', zorder=6)
    ax.text(5.0, -0.25, L('tomt fordi: 1 forbode · 2 utilgjengeleg\n3 utenkt · 4 forkasta',
                          'empty because: 1 forbidden · 2 inaccessible\n3 unconceived · 4 rejected'),
            ha='center', va='top', fontsize=8, linespacing=1.3)
    a1 = ax
    f = grammatikk()
    ax = fig.add_subplot(gsb[0])
    jit = np.random.default_rng(1).uniform(-0.18, 0.18, len(f))
    ax.scatter(f.K + jit, f.p, s=2.2, color=INK, lw=0, zorder=2)
    env = f.groupby('K').p.max()
    ax.plot(env.index, env.values, color=INK, lw=1.0, marker='_', ms=9, zorder=3)
    ax.set_yscale('log')
    ax.set_xlabel(L('kompleksitet (LZ)', 'complexity (LZ)'), fontsize=8.5)
    ax.set_ylabel(L('kor ofte forma vert nådd', 'how often the form is reached'), fontsize=8.5)
    ax.yaxis.set_major_locator(FixedLocator([1e-3, 1e-2, 1e-1]))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: {1e-3: '0,001', 1e-2: '0,01', 1e-1: '0,1'}.get(v, '') if LANG == 'nn'
                                               else {1e-3: '0.001', 1e-2: '0.01', 1e-1: '0.1'}.get(v, '')))
    ax.set_ylim(3e-4, 1.5e-1)
    mt(ax)
    top = f.sort_values('p', ascending=False).iloc[0]
    txt = top.form if len(top.form) <= 8 else top.form[:7] + '…'
    mono(ax, top.K - 0.05, top.p * 1.25, txt, va='bottom', ha='left')
    ax.text(0.98, 0.98, 'x → xa   x → xb\nx → xx   x → x x̄', transform=ax.transAxes, ha='right', va='top',
            fontsize=7.5, family='monospace', linespacing=1.4)
    ax.set_xlim(1.6, 6.4)
    a2 = ax
    ax = fig.add_subplot(gsb[1])
    x = np.linspace(0, 10, 600)
    mu = 1 / (1 + np.exp(-(x - 1.0) / 0.35)) / (1 + np.exp((x - 8.6) / 0.35))
    ph = np.exp(-0.5 * ((x - 6.0) / 0.75) ** 2)
    pp = mu * ph
    pp = pp / pp.max() * 0.95
    ax.axvspan(8.6, 10, fc='white', ec=INK, lw=0, hatch='////', zorder=1)
    ax.fill_between(x, pp, color=INK, lw=0, zorder=2)
    ax.plot(x, mu * 0.72, ls=STREK, color=INK, lw=0.9, zorder=3)
    ax.plot(x, ph, ls=PRIKK, color=INK, lw=1.1, zorder=3)
    ax.text(2.2, 0.76, r'$\mu_{SG}$', fontsize=10, ha='center', va='bottom')
    ax.text(6.0, 1.03, r'$\exp(-\beta\Phi)$', fontsize=10, ha='center', va='bottom')
    ax.text(6.0, 0.3, r'$P$', fontsize=10, ha='center', va='center', color='white', zorder=6)
    ax.text(9.3, 0.6, 'V', fontsize=9, ha='center', va='center', bbox=dict(fc='white', ec='none', pad=1.0), zorder=5)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.25)
    berre_x(ax)
    ax.set_xticks([])
    ax.set_xlabel(L('form langs éin akse', 'form along one axis'), fontsize=8.5)
    hode(fig, [(a1, 'a', L('Formrommet er delt to gonger', 'Form space is divided twice'), L('materielt og epistemisk', 'materially and epistemically'))])
    hode(fig, [(a2, 'b', L('Enkle former vert nådde oftare', 'Simple forms are reached more often'),
                L('100 000 avleiingar på fem steg', '100,000 derivations of five steps')),
               (ax, 'c', L('Omhugen vektar det moglege', 'Care weights the possible'), L('svart: fordelinga P av former', 'black: the distribution P of forms'))])
    return fig


def fig4():
    fig = plt.figure(figsize=(W, 2.85))
    gs = fig.add_gridspec(1, 3, wspace=0.18, left=0.03, right=0.99, top=0.8, bottom=0.12)
    x = np.linspace(0.06, 0.95, 200)
    ax = fig.add_subplot(gs[0])
    tom(ax)
    ax.set_xlim(-0.08, 1.02)
    ax.set_ylim(-0.08, 1.02)
    aksepilar(ax, 0, 0, 1.0, 1.0, L('samla prioritet $W_k$, log', 'total priority $W_k$, log'), L('spreiing, log', 'spread, log'))
    law = 0.86 - 0.62 * x
    riv = np.full_like(x, 0.62)
    ax.plot(x, law, color=INK, lw=1.6, zorder=3)
    ax.plot(x, riv, color=INK, lw=0.9, ls=STREK, zorder=2)
    ax.text(0.94, 0.25, L('lova: $\\sigma_k \\propto W_k^{-1/2}$', 'law: $\\sigma_k \\propto W_k^{-1/2}$'), ha='right', va='top', fontsize=8.5)
    ax.text(0.94, 0.66, L('rival: éin storleiksfaktor', 'rival: one size factor'), ha='right', va='bottom', fontsize=8, style='italic')
    ax.text(0.8, 0.535, L('her avgjer data', 'here the data decide'), ha='center', va='center', fontsize=8, style='italic')
    a1 = ax
    ax = fig.add_subplot(gs[1])
    tom(ax)
    ax.set_xlim(-0.08, 1.02)
    ax.set_ylim(-0.08, 1.02)
    aksepilar(ax, 0, 0, 1.0, 1.0, L('avstand, log', 'distance, log'), L('restsamvariasjon', 'residual covariance'))
    e = 0.45
    ax.plot([0.04, e, e, 0.95], [0.78, 0.78, 0.03, 0.03], color=INK, lw=1.6, zorder=3, solid_joinstyle='miter')
    ax.plot([0.04, 0.95], [0.5, 0.5], color=INK, lw=0.9, ls=STREK, zorder=2)
    ax.plot([e, 0.95], [0.27, 0.27], color=INK, lw=1.0, ls=PRIKK, zorder=2)
    ax.axvline(e, ymin=0.06, ymax=0.9, color=INK, lw=0.5, ls=PRIKK, zorder=0)
    ax.text(e + 0.02, 0.92, L('kanten av $\\Gamma(A)$', 'edge of $\\Gamma(A)$'), ha='left', va='top', fontsize=8)
    ax.text(0.08, 0.8, L('lova: trinn', 'law: a step'), ha='left', va='bottom', fontsize=8.5)
    ax.text(0.06, 0.53, L('felles mal:\ninkje trinn', 'template:\nno step'), ha='left', va='bottom', fontsize=8, style='italic', linespacing=1.1)
    ax.text(0.97, 0.30, L('eige drag:\ningen betalar', 'pull of its own:\nno payer'), ha='right', va='bottom', fontsize=8, style='italic', linespacing=1.1)
    a2 = ax
    ax = fig.add_subplot(gs[2])
    tom(ax)
    ax.set_xlim(-0.08, 1.02)
    ax.set_ylim(-0.08, 1.02)
    aksepilar(ax, 0, 0, 1.0, 1.0, L('prioritet $\\theta$', 'priority $\\theta$'), L('faktisk avvik $e$', 'actual deviation $e$'))
    xx = np.linspace(0.06, 0.78, 100)
    for sl, s in ((-0.5, L('rett', 'correct')), (0.0, L('tomt', 'empty')), (0.5, L('snudd', 'inverted'))):
        ax.plot(xx, 0.52 + sl * (xx - 0.06), color=INK, lw=1.6, zorder=3)
        ax.text(0.8, 0.52 + sl * 0.72, s, ha='left', va='center', fontsize=8.5)
    ax.plot(xx, 0.52 - 0.3 * (xx - 0.06), color=INK, lw=0.9, ls=STREK, zorder=2)
    ax.text(0.8, 0.52 - 0.3 * 0.72, L('rival', 'rival'), ha='left', va='center', fontsize=8, style='italic')
    ax.plot(0.06, 0.52, 'o', ms=3.4, color=INK, zorder=4)
    a3 = ax
    hode(fig, [(a1, 'a', L('Meir omhug, mindre spreiing', 'More care, less spread'), L('presisjonslova', 'the precision law')),
               (a2, 'b', L('Likskapen stansar ved kanten', 'Likeness stops at the edge'), L('rekkjeviddelova', 'the reach law')),
               (a3, 'c', L('Forteiknet følgjer estimatet', 'The sign follows the estimate'), L('omhugslova', 'the care law'))])
    return fig


def skipsform(ax, x0, y0, w, h, k, s, lw=0.5, ls='-', col=INK):
    u = np.linspace(0, 1, 60)
    span = 0.74 * w
    xs = x0 + 0.13 * w + span * u
    sc = 0.5 * h / span
    yk = y0 + 0.43 * h + k * span * sc * 2.0 * (2 * u - 1) ** 2
    d = 0.11 * h
    ax.plot(xs, yk, color=col, lw=lw, ls=ls)
    ax.plot(xs, yk + d, color=col, lw=lw, ls=ls)
    st = s * span * sc * 1.15
    for e, sg in ((0, -1), (-1, 1)):
        ax.plot([xs[e], xs[e] + sg * 0.05 * w], [yk[e], yk[e] + d + st], color=col, lw=lw, ls=ls)
    for xx in np.linspace(xs[6], xs[-7], 8):
        yy = np.interp(xx, xs, yk) + d
        ax.plot([xx, xx], [yy, yy + 0.07 * h], color=col, lw=lw * 0.8)


def boks(ax, x, y, t1, t2=None, w=2.6, h=0.95):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.18',
                                fc='white', ec=INK, lw=0.7, zorder=3))
    if t2:
        ax.text(x, y + 0.15, t1, ha='center', va='center', fontsize=8.2, fontweight='semibold', zorder=4)
        ax.text(x, y - 0.2, t2, ha='center', va='center', fontsize=7.3, style='italic', zorder=4)
    else:
        ax.text(x, y, t1, ha='center', va='center', fontsize=9, fontweight='semibold', zorder=4)


def forsok():
    import sys
    sys.dont_write_bytecode = True
    if str(FORSOK) not in sys.path:
        sys.path.insert(0, str(FORSOK))
    import simulator, styrke
    return simulator, styrke


def agentar(styrke, df):
    A = styrke.analyse
    pi = df['profil'].map({p: i for i, p in enumerate(A.PROFILAR)}).to_numpy()
    lag, hog = (df[f'val_{k}'].map(A.POS).to_numpy(int) for k in ('lag', 'hog'))
    eh = df[[f'ehat_{i}' for i in A.IDS]].to_numpy(float)
    Er = A.E[pi]
    rad = np.arange(len(df))
    return -((Er - Er.mean(1, keepdims=True)) * (eh - eh.mean(1, keepdims=True))).mean(1), (Er[rad, hog] - Er[rad, lag]) / 2


def fig7():
    simulator, styrke = forsok()
    S = json.load(open(STYRKE, encoding='utf-8'))
    fig = plt.figure(figsize=(W, 6.8))
    outer = fig.add_gridspec(2, 1, height_ratios=[0.95, 1.75], hspace=0.42, left=0.1, right=0.975, top=0.93, bottom=0.07)
    top = outer[0].subgridspec(1, 2, width_ratios=[1.45, 1.0], wspace=0.15)
    ax = fig.add_subplot(top[0])
    tom(ax)
    ax.set_xlim(0, 10)
    ax.set_ylim(0.3, 4.0)
    boks(ax, 1.65, 3.3, L('oppdrag', 'brief'), L('$\\theta$: låg, middels, høg', '$\\theta$: low, mid, high'), w=3.0)
    boks(ax, 5.0, 3.3, L('bakgrunnsnotat', 'background note'), L('rett, tomt, snudd', 'correct, empty, inverted'), w=3.0)
    boks(ax, 8.35, 3.3, L('vurdering', 'rating'), L('$\\hat{e}$ for kvar kandidat', '$\\hat{e}$ for each candidate'), w=3.0)
    pille(ax, 5.0, 2.35, L('brukaren har kropp A eller B', 'the user has body A or B'))
    boks(ax, 8.35, 1.0, L('val', 'choice'), w=1.6, h=0.7)
    pille(ax, 5.0, 1.0, L('melding frå brukaren', 'report from the user'))
    boks(ax, 1.65, 1.0, L('revisjon', 'revision'), w=1.9, h=0.7)
    pil(ax, (3.17, 3.3), (3.48, 3.3))
    pil(ax, (6.52, 3.3), (6.83, 3.3))
    pil(ax, (5.0, 2.6), (5.0, 2.8), ms=5)
    pil(ax, (8.35, 2.81), (8.35, 1.37))
    pil(ax, (7.53, 1.0), (6.75, 1.0))
    pil(ax, (3.25, 1.0), (2.62, 1.0))
    pil(ax, (1.65, 1.37), (3.6, 2.2), rad_=-0.25, ls=STREK)
    ax.text(1.75, 2.05, L('ny runde', 'next round'), ha='center', va='center', fontsize=8, style='italic')
    a1 = ax
    sub = top[1].subgridspec(2, 1, height_ratios=[0.4, 1.0], hspace=0.05)
    ag = fig.add_subplot(sub[0])
    ad = fig.add_subplot(sub[1])
    K = styrke.K.sort_values('A_e')
    n = len(K)
    s = 0.0155
    pos = ag.get_position()
    upi = (n + 0.2) / (pos.width * W)
    for i, (kid, r) in enumerate(K.iterrows()):
        hl = kid in ('K03', 'K10')
        stolglyph(ag, i, 0, r['hogd_cm'], r['polstring_cm'], r['djupn_cm'], s, svart=hl, lw=0.9 if hl else 0.7)
    ag.plot([-0.6, n - 0.4], [0, 0], color=INK, lw=0.5)
    ag.set_xlim(-0.6, n - 0.4)
    ag.set_ylim(-0.04, pos.height * fig.get_figheight() * upi - 0.04)
    tom(ag)
    xs = np.arange(n)
    ad.vlines(xs, np.minimum(K['A_e'], K['B_e']), np.maximum(K['A_e'], K['B_e']), color=INK, lw=0.4, zorder=1)
    for kid in ('K03', 'K10'):
        i = list(K.index).index(kid)
        ad.plot([i, i], [K.loc[kid, 'A_e'], K.loc[kid, 'B_e']], color=INK, lw=1.4, zorder=1.5)
    ad.plot(xs, K['A_e'], color=INK, lw=0.8, zorder=2)
    ad.plot(xs, K['B_e'], color=INK, lw=0.8, ls=STREK, zorder=2)
    ad.plot(xs, K['A_e'], 'o', ms=4.4, mfc=INK, mec=INK, zorder=3)
    ad.plot(xs, K['B_e'], 'o', ms=4.4, mfc='white', mec=INK, mew=0.9, zorder=3)
    ad.text(0.35, K['A_e'].iloc[0] - 0.15, L('kropp A, kne 41 cm', 'body A, knee 41 cm'), ha='left', va='top', fontsize=8, style='italic')
    ad.text(0.35, K['B_e'].iloc[0] + 0.15, L('kropp B, kne 49 cm', 'body B, knee 49 cm'), ha='left', va='bottom', fontsize=8, style='italic')
    ad.set_xticks(xs)
    ad.set_xticklabels([k[1:] for k in K.index])
    for tl, kid in zip(ad.get_xticklabels(), K.index):
        if kid in ('K03', 'K10'):
            tl.set_fontweight('bold')
    ad.tick_params(axis='x', length=0, pad=3)
    mt(ad)
    ad.set_xlim(-0.6, n - 0.4)
    ad.set_ylim(0.0, 7.8)
    ad.set_yticks([2, 4, 6])
    ad.set_ylabel(L('ubehag etter vakta', 'discomfort after the shift'), fontsize=8.5)
    bot = outer[1].subgridspec(2, 2, wspace=0.45, hspace=0.9)
    ax = fig.add_subplot(bot[0])
    rng = np.random.default_rng(7)
    df = styrke.lag_data(rng, styrke.MODELLAR['omhugslova'], 60)
    r = styrke.analyse.prov(df)
    x, b = agentar(styrke, df)
    marg = styrke.analyse.T['H4_konstantledd_margin']
    ax.errorbar([0], [0], yerr=[[marg], [marg]], fmt='none', ecolor=INK, elinewidth=1.0, capsize=3.0, capthick=1.0, zorder=6)
    stilar = {'rett': dict(fc=INK, ec=INK), 'tomt': dict(fc=INK, ec=INK), 'snudd': dict(fc='white', ec=INK)}
    storleik = {'rett': 7, 'tomt': 2.2, 'snudd': 7}
    namn = {'rett': L('rett', 'correct'), 'tomt': L('tomt', 'empty'), 'snudd': L('snudd', 'inverted')}
    hand = []
    for notat in styrke.NOTAT:
        m = (df.notat == notat).to_numpy()
        ax.scatter(x[m], b[m], s=storleik[notat], lw=0.5, zorder=3, **stilar[notat])
        ax.text(np.median(x[m]), -2.72, namn[notat], ha='center', va='top', fontsize=8, style='italic')
    xs_ = np.array([-3.6, 3.6])
    ax.plot(xs_, r['H4']['konstantledd'] + r['H4']['stigning'] * xs_, color=INK, lw=1.2, zorder=4)
    dr = styrke.lag_data(rng, styrke.MODELLAR['rival'], 60)
    xr, br = agentar(styrke, dr)
    for notat in styrke.NOTAT:
        m = (dr.notat == notat).to_numpy()
        ax.scatter(xr[m].mean(), br[m].mean(), marker='s', s=26, fc='white', ec=INK, lw=1.1, zorder=5)
    mr = (dr.notat == styrke.NOTAT[0]).to_numpy()
    ax.annotate(L('rival, snitt', 'rival, mean'), xy=(xr[mr].mean() - 0.12, br[mr].mean() + 0.16), xytext=(-3.45, 3.05), ha='left',
                va='bottom', fontsize=8, style='italic', arrowprops=dict(arrowstyle='-', lw=0.45, color=INK, shrinkA=1, shrinkB=2))
    ax.set_xlim(-3.6, 3.6)
    ax.set_ylim(-3.55, 3.6)
    ax.set_xticks([-3, 0, 3])
    ax.set_yticks([-2, 0, 2])
    mt(ax)
    ax.set_xlabel(r'$-\mathrm{Cov}(e,\hat{e})$', fontsize=8.5)
    ax.set_ylabel(L('stigning $b$', 'slope $b$'), fontsize=8.5)
    a3 = ax
    ax = fig.add_subplot(bot[1])
    tom(ax)
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-0.56, 1.58)
    ax.set_aspect('equal')
    ax.add_patch(Rectangle((-1.1, 0), 0.93, 1.1, fc='none', ec=INK, lw=0.9, zorder=1))
    ax.add_patch(Rectangle((-0.15, 0.13), 0.3, 0.97, fc='white', ec=INK, lw=0.5, hatch='////', zorder=1))
    ax.add_patch(Rectangle((0.17, 0), 0.93, 1.1, fc='none', ec=INK, lw=0.6, ls=PRIKK, zorder=1))
    ax.plot([-1.16, 1.16], [0, 0], color=INK, lw=0.5, zorder=2)
    pil(ax, (0, 0), (0, 1.36), lw=0.5)
    ax.add_patch(Ellipse((0, 0), 0.16, 0.16, fc='white', ec=INK, lw=0.8, zorder=3))
    ax.text(-0.635, 0.55, L('designar', 'designer'), ha='center', va='center', fontsize=8, fontweight='semibold')
    ax.text(0.635, 0.55, L('verre', 'worse'), ha='center', va='center', fontsize=8, style='italic')
    ax.text(-0.05, 1.4, L('pris, utsjånad', 'price, looks'), ha='right', va='bottom', fontsize=7.5)
    ax.annotate(L('ikkje designar', 'not a designer'), xy=(0.08, 0.98), xytext=(0.22, 1.24), ha='left', va='bottom', fontsize=7.5,
                style='italic', arrowprops=dict(arrowstyle='-', lw=0.45, color=INK, shrinkA=0, shrinkB=0))
    ax.text(0, -0.11, L('formgjevar', 'form-giver'), ha='center', va='top', fontsize=7.5, style='italic')
    ax.text(0, -0.36, r'$\Delta e$, ' + L('ubehag langs aksen', 'discomfort on the axis'), ha='center', va='top', fontsize=7.5)
    a4 = ax
    ax = fig.add_subplot(bot[2])
    N = S['n_per_notat']
    R = S['resultat']
    hov = R['omhugslova']
    for h in ('H1', 'H2', 'H4'):
        ax.plot(N, [hov[str(n_)][h] for n_ in N], color=INK, lw=0.4, zorder=2)
    ax.plot(N, [hov[str(n_)]['omhugslova_held'] for n_ in N], color=INK, lw=1.8, zorder=4)
    ax.plot(N, [R['omhugslova_ulik'][str(n_)]['omhugslova_held'] for n_ in N], color=INK, lw=0.9, ls=(0, (5, 1.5, 1, 1.5)), zorder=3)
    for k in ('rival', 'blanda', 'null'):
        ax.plot(N, [R[k][str(n_)]['omhugslova_held'] for n_ in N], color=INK, lw=0.7, ls=STREK, zorder=3)
    for n_, t in ((60, L('menneske', 'humans')), (100, L('maskiner', 'machines'))):
        ax.axvline(n_, ymin=0.2, color=INK, lw=0.5, ls=PRIKK, zorder=1)
        ax.text(n_, 1.06, t, ha='center', va='bottom', fontsize=7.5, style='italic')
    ax.text(42, hov['40']['omhugslova_held'] - 0.06, L('lova', 'law'), ha='left', va='top', fontsize=8.5, fontweight='semibold')
    ax.text(74, 0.42, L('ulike\nagentar', 'mixed\nagents'), ha='left', va='center', fontsize=8, style='italic', linespacing=1.05)
    ax.text(N[-1] - 2, 0.12, L('rival, blanda, null', 'rival, mixture, null'), ha='right', va='bottom', fontsize=8, style='italic')
    ax.set_xlim(N[0], N[-1])
    ax.set_ylim(-0.03, 1.03)
    ax.set_xticks([20, 60, 100])
    ax.set_yticks([0, 0.5, 1])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: tal(v, 1).rstrip('0').rstrip(',.') if v not in (0, 1) else f'{v:.0f}'))
    mt(ax)
    ax.set_xlabel(L('agentar per notat', 'agents per note'), fontsize=8.5)
    ax.set_ylabel(L('del av forsøka', 'share of experiments'), fontsize=8.5)
    a5 = ax
    ax = fig.add_subplot(bot[3])
    sig, bet = styrke.SIGMA_RUTE, styrke.BETA_RUTE
    M = np.array([[S['rutenett_60_per_notat'][f'sigma={s_}, beta={be}']['omhugslova_held'] for s_ in sig] for be in bet])
    for i in range(len(bet)):
        for j in range(len(sig)):
            v_ = M[i, j]
            s_ = 0.5 * np.sqrt(v_)
            ax.add_patch(Rectangle((j - s_ / 2, i - 0.2 - s_ / 2), s_, s_, fc=INK, ec='none', zorder=2))
            ax.text(j, i + 0.27, f'{round(100 * v_):d}', ha='center', va='center', fontsize=7, family='monospace')
    ax.add_patch(Rectangle((sig.index(1.0) - 0.47, bet.index(1.2) - 0.47), 0.94, 0.94, fc='none', ec=INK, lw=0.9, zorder=4))
    ax.set_xlim(-0.5, len(sig) - 0.5)
    ax.set_ylim(-0.5, len(bet) - 0.5)
    ax.set_aspect('equal')
    ax.set_xticks(range(len(sig)))
    ax.set_xticklabels([tal(s_, 1) for s_ in sig])
    ax.set_yticks(range(len(bet)))
    ax.set_yticklabels([tal(be, 1) for be in bet])
    mt(ax)
    ax.set_xlabel(L('støy $\\sigma$', 'noise $\\sigma$'), fontsize=8.5)
    ax.set_ylabel(L('valskarpleik $\\beta$', 'choice sharpness $\\beta$'), fontsize=8.5)
    a6 = ax
    hode(fig, [(a1, 'a', L('Forsøket som tilstandsmaskin', 'The experiment as a state machine'), L('éin runde for kvar agent', 'one round for each agent')),
               (ag, 'b', L('Fasiten', 'Ground truth'), L('tolv stolar i rett mål; svart: best for éin kropp', 'twelve chairs to scale; black: best for one body'))])
    hode(fig, [(a3, 'c', 'H4', L('b følgjer kunnskapen', 'b tracks knowledge')),
               (a4, 'd', 'H6', L('revisjonen etter meldinga', 'the revision after the report'))])
    hode(fig, [(a5, 'e', L('Styrken', 'Power'), L('20 000 forsøk per punkt', '20,000 runs per point')),
               (a6, 'f', L('Styrken ved 60', 'Power at 60'), L('i %; 4 000 forsøk per rute', 'in %; 4,000 runs per cell'))])
    return fig


def strok(ax, P, w0, w1, z=3):
    t = np.linspace(0, 1, 60)[:, None]
    P = np.asarray(P, float)
    c = (1 - t) ** 2 * P[0] + 2 * (1 - t) * t * P[1] + t ** 2 * P[2]
    d = 2 * (1 - t) * (P[1] - P[0]) + 2 * t * (P[2] - P[1])
    n = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]
    w = (w0 + (w1 - w0) * t) / 2
    ax.add_patch(Polygon(np.r_[c + n * w, (c - n * w)[::-1]], closed=True, fc=INK, ec=INK, lw=0.3, zorder=z))


def klismos(ax, x0, sh, ledd):
    sd = 44.0
    strok(ax, [(x0 + sd - 2, sh - 3), (x0 + sd + 2, sh * 0.42), (x0 + sd + 17, 0)], 5.0, 2.2)
    strok(ax, [(x0 + 2, sh - 3), (x0 - 1, sh * 0.42), (x0 - 16, 0)], 5.0, 2.2)
    strok(ax, [(x0 + 2, sh - 3), (x0 + 1, sh + 20), (x0 - 7, sh + 33)], 4.4, 3.4)
    strok(ax, [(x0 - 15, sh + 25), (x0 - 4, sh + 33), (x0 - 7, sh + 46)], 7.5, 6.0, z=4)
    ax.add_patch(Rectangle((x0 - 1, sh - 4.5), sd + 1, 4.5, fc='white', ec=INK, lw=0.9, zorder=5))
    if ledd == 'tapp':
        for xx in (x0 + 2.5, x0 + sd - 6):
            ax.add_patch(Rectangle((xx, sh - 3.6), 2.8, 2.8, fc='white', ec=INK, lw=0.6, zorder=6))
    elif ledd == 'bolt':
        for xx in (x0 + 4, x0 + sd - 4):
            ax.plot(xx, sh - 2.25, 'o', ms=3.0, mfc='white', mec=INK, mew=0.7, zorder=6)
    else:
        ax.text(x0 + sd / 2, sh - 2.25, '?', ha='center', va='center', fontsize=7, zorder=6)


def fig8():
    fig = plt.figure(figsize=(W, 3.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.22, left=0.01, right=0.975, top=0.79, bottom=0.05)
    ax = fig.add_subplot(gs[0])
    tom(ax)
    xs = [24, 128, 232]
    for x0, sh, ledd in zip(xs, (37, 46, 45), ('?', 'tapp', 'bolt')):
        klismos(ax, x0, sh, ledd)
    ax.plot([-4, 296], [0, 0], color=INK, lw=0.8)
    ax.plot([-4, 296], [45, 45], color=INK, lw=0.6, ls=STREK, zorder=0.5)
    mono(ax, -7, 45, '45 cm', ha='right', va='center')
    for x0, s in zip(xs, (L('vasemåleri\n400-talet f.Kr.', 'vase painting\n5th c. BC'), L('kring 1800', 'c. 1800'), L('1960-talet', '1960s'))):
        mono(ax, x0 + 22, -5, s, ha='center', va='top', linespacing=1.2)
    ax.text(138, 112, L('kjem att: sabelbein og boga ryggbrett', 'returns: sabre legs and curved back board'), ha='center', va='bottom', fontsize=8.5, style='italic')
    for x0, sh in zip(xs, (37, 46, 45)):
        pil(ax, (138 + (x0 - 128) * 0.42, 110), (x0 - 8, sh + 49), lw=0.5, ms=5)
    ax.text(-2, -44, L('tilpassa: setehøgda (stipla, 45 cm)\nvarierer: samanføyingane (□ tapp, ○ bolt, ? ukjent)',
                       'adapted: seat height (dashed, 45 cm)\nvaries: the joints (□ tenon, ○ bolt, ? unknown)'),
            ha='left', va='top', fontsize=8, linespacing=1.3)
    ax.set_xlim(-32, 300)
    ax.set_ylim(-52, 124)
    ax.set_aspect('equal')
    a1 = ax
    sg = gs[1].subgridspec(3, 2, wspace=0.08, hspace=0.22)
    t = np.linspace(0, 10, 400)
    t0 = 3.0
    s = np.clip(t - t0, 0, None)
    r_ = np.random.default_rng(4)
    noise = np.cumsum(r_.normal(0, 0.012, t.size))
    drift = np.where(t < t0, 0.95, 0.95 - 0.06 * s)
    att = np.where(t < t0, 0.95, 0.95 - 0.6 * np.exp(-s / 1.2))
    vekk = np.where(t < t0, 0.95, 0.35 - 0.025 * s)
    form = {(0, 0): drift, (0, 1): drift - 0.03, (1, 0): att, (1, 1): vekk, (2, 0): att, (2, 1): att}
    radn = [L('sverm', 'swarm'), L('kollektivt\nsjølv', 'collective\nself'), L('held seg\nsjølv', 'self-\nmaintaining')]
    koln = [L('institusjonen står', 'institution stands'), L('institusjonen fell', 'institution falls')]
    first = None
    for (i, j), y in form.items():
        a = fig.add_subplot(sg[i, j])
        if first is None:
            first = a
        a.axvline(t0, color=INK, lw=0.5, ls=PRIKK, zorder=0.5)
        a.plot(t, np.clip(y + noise * 0.6, 0.02, 1.0), color=INK, lw=1.0)
        a.axhline(0.95, color=INK, lw=0.4, ls=(0, (0.6, 2.4)), zorder=0.5)
        a.set_ylim(0, 1.12)
        a.set_xlim(0, 10)
        a.set_xticks([])
        a.set_yticks([])
        a.spines['left'].set_visible(j == 0)
        if j == 0:
            a.set_ylabel(radn[i], rotation=0, ha='right', va='center', fontsize=8.5, labelpad=4, linespacing=1.1)
        if i == 0:
            a.set_title(koln[j], loc='left', fontsize=8.5, style='italic', pad=3)
        if i == 2:
            a.set_xlabel(L('tid', 'time'), fontsize=8, labelpad=1, loc='right')
        if (i, j) == (0, 0):
            pille(a, t0 + 0.2, 0.22, L('samanbrot ved $t_0$', 'collapse at $t_0$'), ha='left')
    hode(fig, [(a1, 'a', L('Gjenopplivinga som regenereringsforsøk', 'Revival as a regeneration experiment'),
                L('tre klismosstolar på same golv', 'three klismos chairs on one floor')),
               (first, 'b', L('Tre lagnader etter eit samanbrot', 'Three fates after a collapse'),
                L('prikka line: samanbrotet ved $t_0$', 'dotted line: the collapse at $t_0$'))])
    return fig


def fig9():
    fig = plt.figure(figsize=(W, 4.65))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1.0], hspace=0.45, wspace=0.12, left=0.01, right=0.975, top=0.86, bottom=0.03)
    ax = fig.add_subplot(gs[0, :])
    tom(ax)
    pil(ax, (0.3, 0), (0.3, 1.75), lw=0.6)
    pil(ax, (0.3, 0), (0.3, -1.75), lw=0.6)
    pil(ax, (0.3, 0), (10.6, 0), lw=0.6)
    ax.text(0.3, 1.8, L('framtid', 'future'), ha='center', va='bottom', fontsize=8.5)
    ax.text(0.3, -1.8, L('fortid', 'past'), ha='center', va='top', fontsize=8.5)
    ax.text(10.6, -0.1, L('rom', 'space'), ha='right', va='top', fontsize=8.5)
    store = [(1.75, 0, 1.05, 1.3), (3.8, 0, 1.15, 1.15), (5.95, 0, 1.5, 1.2), (8.55, 0, 1.75, 1.6)]
    for i, j in ((1, 2), (2, 3), (0, 1)):
        poly = klipp(diamant(*store[i]), diamant(*store[j]))
        if len(poly) > 2:
            ax.add_patch(Polygon(poly, closed=True, fc=INK, ec='none', zorder=1.5))
    for c in store:
        kjegle(ax, *c, lw=1.4 if c == store[2] else 0.8, z=3)
    kjegle(ax, 4.25, 0, 0.22, 0.22, lw=0.7, fc='white', z=4)
    kjegle(ax, 9.05, 0, 0.24, 0.26, lw=0.7, fc='white', z=4)
    kjegle(ax, 9.65, 0, 0.24, 0.26, lw=0.7, fc='white', z=4)
    for x, y, s, fs, w_ in ((1.75, 0.75, L('tre', 'tree'), 8.5, 'normal'), (L(3.8, 3.62), L(0.47, 0.42), L('dyr', 'animal'), L(8.5, 8), 'normal'),
                            (4.25, 0.28, L('celle', 'cell'), 8, 'normal'), (5.95, 0.55, L('designar', 'designer'), 9, 'semibold'),
                            (8.4, 0.75, L('koloni', 'colony'), 8.5, 'normal'), (9.35, 0.33, L('maur', 'ants'), 8, 'normal')):
        ax.text(x, y, s, ha='center', va='bottom', fontsize=fs, fontweight=w_, zorder=5)
    pil(ax, (5.2, 1.55), (4.72, 0.12), rad_=0.25, lw=0.5, ms=6)
    ax.text(5.2, 1.58, L('overlapp', 'overlap'), ha='center', va='bottom', fontsize=8, style='italic')
    pil(ax, (7.2, -1.45), (7.1, -0.13), rad_=-0.25, lw=0.5, ms=6)
    ax.text(7.2, -1.48, L('overlapp', 'overlap'), ha='center', va='top', fontsize=8, style='italic')
    pil(ax, (4.6, -1.3), (4.3, -0.24), rad_=-0.2, lw=0.5, ms=6)
    ax.text(4.6, -1.33, L('innleiring', 'embedding'), ha='center', va='top', fontsize=8, style='italic')
    ax.set_xlim(0, 10.8)
    ax.set_ylim(-2.0, 2.0)
    ax.set_aspect('equal')
    hode(fig, [(ax, 'a', L('Kjeglene ligg inne i og over kvarandre', 'Cones nest inside and overlap one another'),
                L('svart: der designaren deler avvik med andre', 'black: where the designer shares deviation with others'))])
    ax = fig.add_subplot(gs[1, 0])
    tom(ax)
    kjegle(ax, 0.9, 0, 0.55, 0.62)
    kjegle(ax, 2.45, 0, 0.55, 0.62)
    pil(ax, (1.2, 0.72), (2.15, 0.72), rad_=-0.35, lw=0.7, ms=6, hode_='<|-|>')
    ax.text(1.68, 0.98, L('avvik delt', 'deviation shared'), ha='center', va='bottom', fontsize=8, style='italic')
    pil(ax, (3.25, 0), (4.05, 0), lw=0.7)
    kjegle(ax, 5.7, 0, 1.45, 1.05, fc='white', lw=1.5, z=1)
    kjegle(ax, 5.15, 0, 0.5, 0.56, fc='white', z=2)
    kjegle(ax, 6.25, 0, 0.5, 0.56, fc='white', z=2)
    ax.text(5.7, 1.1, L('felles kjegle', 'shared cone'), ha='center', va='bottom', fontsize=8, style='italic')
    ax.set_xlim(0, 7.3)
    ax.set_ylim(-1.15, 1.45)
    ax.set_aspect('equal')
    b1 = ax
    ax = fig.add_subplot(gs[1, 1])
    tom(ax)
    kjegle(ax, 1.5, 0, 1.3, 1.0, fc='white', lw=1.2, z=1)
    kjegle(ax, 1.75, 0, 0.32, 0.34, fc='white', z=2)
    ax.text(1.75, 0.38, L('celle', 'cell'), ha='center', va='bottom', fontsize=8)
    pil(ax, (3.05, 0), (3.85, 0), lw=0.7)
    ax.text(3.45, 0.12, L('signalet brest', 'signal lost'), ha='center', va='bottom', fontsize=8, style='italic')
    kjegle(ax, 5.3, 0, 1.3, 1.0, ls=PRIKK, lw=0.7)
    kjegle(ax, 5.3, 0, 0.16, 0.17, fc=INK)
    ax.text(5.3, 1.04, L('kjegla krympar\ntil seg sjølv', 'the cone shrinks\nto itself'), ha='center', va='bottom', fontsize=8, style='italic', linespacing=1.1)
    ax.set_xlim(0, 7.3)
    ax.set_ylim(-1.15, 1.45)
    ax.set_aspect('equal')
    hode(fig, [(b1, 'b', L('Binding', 'Binding'), L('delt avvik gjev ei større kjegle', 'shared deviation, a larger cone')),
               (ax, 'c', L('Frakopling', 'Decoupling'), L('kjegla krympar', 'the cone shrinks'))])
    return fig


def silhuett(cid):
    return np.asarray(Image.open(FD / 'stolar' / f'{cid}.png').convert('L')) > 127


def stol(ax, cid, x, hogd, fyll=True, lw=0.6, z=3, y0=0.0):
    m = silhuett(cid)
    w = hogd * m.shape[1] / m.shape[0]
    if fyll:
        rgba = np.zeros(m.shape + (4,))
        rgba[..., 3] = m
        ax.imshow(rgba, extent=(x, x + w, y0, y0 + hogd), origin='upper', interpolation='antialiased', zorder=z, aspect='auto')
    else:
        ax.contour(np.linspace(x, x + w, m.shape[1]), np.linspace(y0 + hogd, y0, m.shape[0]), m.astype(float), levels=[0.5],
                   colors=INK, linewidths=lw, zorder=z)
    return w


def sti(d, T=None):
    V = np.asarray(d['v'], float)
    return MPath(T(V) if T else V, d['c'])


def skala(ax, x1, y, lengd=50, tekst='50 cm'):
    ax.plot([x1 - lengd, x1], [y, y], color=INK, lw=1.0, solid_capstyle='butt', clip_on=False)
    mono(ax, x1 - lengd / 2, y + 3, tekst, ha='center', va='bottom')


def ramme(ax, sel, xe, ye, lw=1.0, ls='-'):
    ni, nj = sel.shape
    for i in range(ni):
        for j in range(nj):
            if not sel[i, j]:
                continue
            for di, dj, seg in ((-1, 0, [(xe[j], ye[i]), (xe[j + 1], ye[i])]), (1, 0, [(xe[j], ye[i + 1]), (xe[j + 1], ye[i + 1])]),
                                (0, -1, [(xe[j], ye[i]), (xe[j], ye[i + 1])]), (0, 1, [(xe[j + 1], ye[i]), (xe[j + 1], ye[i + 1])])):
                ii, jj = i + di, j + dj
                if not (0 <= ii < ni and 0 <= jj < nj and sel[ii, jj]):
                    ax.plot(*zip(*seg), color=INK, lw=lw, ls=ls, zorder=6, solid_capstyle='projecting')


def bilete(ax, fig, cid, xc, y0, h_in, fyll=True, lw=0.45, z=4):
    m = silhuett(cid)
    pos = ax.get_position()
    sx = np.diff(ax.get_xlim())[0] / (pos.width * fig.get_figwidth())
    sy = np.diff(ax.get_ylim())[0] / (pos.height * fig.get_figheight())
    w_in = h_in * m.shape[1] / m.shape[0]
    x0, x1, y1 = xc - w_in * sx / 2, xc + w_in * sx / 2, y0 + h_in * sy
    if fyll:
        rgba = np.zeros(m.shape + (4,))
        rgba[..., 3] = m
        ax.imshow(rgba, extent=(x0, x1, y0, y1), origin='upper', interpolation='antialiased', zorder=z, aspect='auto')
    else:
        ax.contour(np.linspace(x0, x1, m.shape[1]), np.linspace(y1, y0, m.shape[0]), m.astype(float), levels=[0.5],
                   colors=INK, linewidths=lw, zorder=z)
    return x0, x1, y1


def oppriss(ax, fig, x, y, H, S_, k, lw, d=46.0, z=3):
    T = Affine2D().scale(k / 72) + fig.dpi_scale_trans + ScaledTranslation(x, y, ax.transData)
    ax.add_line(Line2D([-d / 2, -d / 2, -d / 2, d / 2, d / 2], [H, 0, S_, S_, 0], color=INK, lw=lw, transform=T, zorder=z,
                       solid_joinstyle='miter', solid_capstyle='butt'))


def fig1():
    P = pd.read_csv(FD / 'fig1b_sete_rygg_periode.csv')
    S = pd.read_csv(FD / 'stolar' / 'stolar.csv').set_index('id')
    O = pd.read_csv(FD / 'opplaering_510.csv')
    R = pd.read_csv(FD / 'rutenett_val.csv')
    fig = plt.figure(figsize=(W, 7.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.08], hspace=0.27, top=0.95, bottom=0.07, left=0.075, right=0.985)
    top = gs[0].subgridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.08)
    venstre = top[0].subgridspec(2, 1, height_ratios=[0.95, 1.0], hspace=0.78)
    ax = fig.add_subplot(venstre[0])
    im = Image.open(IMG1).convert('RGB').crop((40, 195, 1442, 736))
    g = np.asarray(im.convert('L')).astype(float)
    floor = int(np.argmax((g[300:] < 90).sum(1))) + 300
    rows = [y for y in range(200, floor - 20) if (np.abs(np.diff(g[y])) > 40).sum() > 150]
    y45 = int(np.median(rows))
    dark = g[floor] < 90
    seg, x0 = [], None
    for x, d in enumerate(np.r_[dark, False]):
        if d and x0 is None:
            x0 = x
        if not d and x0 is not None:
            if x - x0 > 120:
                seg.append((x0, x - 1))
            x0 = None
    ax.imshow(im, interpolation='lanczos', zorder=1)
    lab = [L('før 1700\n41', 'pre-1700\n41'), L('1700-t.\n77', '1700s\n77'),
           L('1800-t.\n49', '1800s\n49'), L('etter 1900\n61', '1900 on\n61')]
    for i, (a_, b_) in enumerate(seg):
        mono(ax, a_ + 4, floor + 14, lab[i], va='top', ha='left', linespacing=1.15)
    mono(ax, seg[-1][1] + 14, y45, '45 cm', va='center', ha='left')
    ax.set_xlim(-0.5, seg[-1][1] + 110)
    ax.set_ylim(floor + 110, -0.5)
    tom(ax)

    bx = fig.add_subplot(top[1])
    CH, TA = 'OK-1978-0217B', 'OK-02274'
    hc, sc = S.loc[CH, 'hogd_cm'], S.loc[CH, 'sete_cm']
    ht, stt = S.loc[TA, 'hogd_cm'], S.loc[TA, 'sete_cm']
    mc = silhuett(CH)
    wc = hc * mc.shape[1] / mc.shape[0]
    x1 = 0.0
    w1 = stol(bx, CH, x1, hc)
    x2 = x1 + w1 + 38
    w2 = stol(bx, CH, x2, 2 * hc, fyll=False, lw=0.6)
    xt = x2 + w2 + 50
    w3 = stol(bx, TA, xt, ht)
    bx.set_zorder(3)
    bx.plot([-22, xt + w3 + 4], [0, 0], color=INK, lw=0.8, zorder=2)
    for x, s_, t in ((x1 - 5, sc, tal(sc, 1)), (x2 - 5, 2 * sc, f'{2 * sc:g}'), (xt - 5, stt, tal(stt, 1))):
        bx.plot([x, x], [0, s_], color=INK, lw=0.5, zorder=2)
        bx.plot([x - 3, x + 3], [s_, s_], color=INK, lw=0.5, zorder=2)
        mono(bx, x - 4, s_, t, ha='right', va='center')
    for x, w, h in ((x1, w1, hc), (x2, w2, 2 * hc), (xt, w3, ht)):
        mono(bx, x + w / 2, -6, (tal(h, 1) if h % 1 else f'{h:g}') + ' cm', ha='center', va='top')
    bx.text(x1 + w1 / 2, hc + 6, 'CH 24\n1949', ha='center', va='bottom', fontsize=8, style='italic', linespacing=1.0)
    bx.text(x2 + w2 / 2, 2 * hc + 6, L('same stolen, dobla', 'the same, doubled'), ha='center', va='bottom', fontsize=8, style='italic')
    bx.text(xt + w3 / 2, ht + 6, L('stol, 1690', 'chair, 1690'), ha='center', va='bottom', fontsize=8, style='italic')
    bx.text(x1 - 9, sc + 9, L('sete, cm', 'seat, cm'), ha='right', va='bottom', fontsize=8, style='italic')
    F = np.array([x1 + 4, 2 * hc + 238])
    P1 = np.array([F[0] + 66, (F[1] + 2 * hc + 52) / 2])
    P2 = F + 2 * (P1 - F)
    for p_, f_ in ((P1, 1), (P2, 2)):
        stol(bx, CH, p_[0], f_ * hc, z=4, y0=p_[1])
    rr, cc = np.nonzero(mc)
    topp = rr <= rr.min() + 0.06 * mc.shape[0]
    botn = rr >= rr.max() - 0.03 * mc.shape[0]
    hjorne = [(cc[topp].min(), rr.min()), (cc[topp].max(), rr.min()), (cc[botn].min(), mc.shape[0] - 1), (cc[botn].max(), mc.shape[0] - 1)]
    for c_, r_ in hjorne:
        u, v_ = c_ / (mc.shape[1] - 1) * wc, (1 - r_ / (mc.shape[0] - 1)) * hc
        bx.plot([F[0], P2[0] + 2 * u], [F[1], P2[1] + 2 * v_], color=INK, lw=0.4, ls=PRIKK, zorder=2)
    bx.plot(*F, 'o', ms=3.2, color=INK, zorder=5)
    bx.text(F[0] + 5, F[1] + 2, L('fast punkt', 'fixed point'), ha='left', va='bottom', fontsize=8, style='italic')
    bx.text(P1[0] + wc / 2, P1[1] + hc + 4, '1×', ha='center', va='bottom', fontsize=8.5, style='italic')
    bx.text(P2[0] + 2 * wc + 6, P2[1] + hc * 0.9, '2×', ha='left', va='center', fontsize=8.5, style='italic')
    bx.text(x1 - 20, P2[1] + 6, L('høgd, breidd og sete\ndoblar seg saman', 'height, width and seat\ndouble together'),
            ha='left', va='bottom', fontsize=8, style='italic', linespacing=1.3)
    bx.set_xlim(-24, xt + w3 + 6)
    bx.set_ylim(-22, F[1] + 18)
    bx.set_aspect('equal', anchor='N')
    tom(bx)
    hode(fig, [(ax, 'a', L('Fire hundreår oppå kvarandre', 'Four centuries on top of each other'),
                L('228 stolar, profilane lagde over kvarandre per periode', '228 chairs, profiles overlaid by period')),
               (bx, 'b', L('Når stolen veks', 'When the chair grows'),
                L('ei jamn forstørring mot ein stol nesten dobbelt så høg', 'a uniform enlargement against a chair nearly twice as tall'))])

    sc_ = venstre[1].subgridspec(2, 5, width_ratios=[1, 0.16, 1, 0.16, 1.2], wspace=0.0, hspace=0.95)
    spec = {'sete': (np.linspace(20, 80, 600), 26, 74, 46.0, 2.8), 'rygg': (np.linspace(0, 110, 600), 6, 104, None, None)}
    tikk = {'sete': [30, 50, 70], 'rygg': [20, 60, 100]}
    head = [r'$\mu_{SG}$' + '\n' + L('snikringa', 'joinery'), r'$\exp(-\beta\Phi)$' + '\n' + L('omhugen', 'care'),
            r'$P$' + '\n' + L('stolane', 'the chairs')]
    xlab = {'sete': L('setehøgd, cm', 'seat height, cm'), 'rygg': L('rygg over setet, cm', 'back above seat, cm')}
    first = None
    for r_, ak in enumerate(['sete', 'rygg']):
        x, lo, hi, c, sd = spec[ak]
        mu = 1 / (1 + np.exp(-(x - lo) / 3)) / (1 + np.exp((x - hi) / 3))
        a0_, a1, a2 = (fig.add_subplot(sc_[r_, j]) for j in (0, 2, 4))
        first = first or a0_
        a0_.plot(x, mu, ls=STREK, color=INK, lw=0.9)
        a1.plot(x, np.exp(-0.5 * ((x - c) / sd) ** 2) if c else np.full_like(x, 0.82), color=INK, lw=1.2)
        v = P[ak].dropna().values
        y = gaussian_kde(v, bw_method=0.45)(x)
        y = y / y.max() * 0.95
        if c:
            a2.fill_between(x, y, color=INK, lw=0)
        else:
            a2.plot(x, y, color=INK, lw=1.1)
        for a in (a0_, a1, a2):
            a.set_xlim(x[0], x[-1])
            a.set_ylim(0, 1.2)
            a.set_xticks(tikk[ak])
            berre_x(a)
            mt(a)
        a2.set_xlabel(xlab[ak], fontsize=8, labelpad=2)
        a0_.set_ylabel(L('sete', 'seat') if ak == 'sete' else L('rygg', 'back'), rotation=0, ha='right', va='center', labelpad=5, fontsize=8.5)
        if r_ == 0:
            for a, h in zip((a0_, a1, a2), head):
                a.set_title(h, loc='left', fontsize=7.5, style='italic', pad=3, linespacing=1.2)
        for j, sym in ((1, '×'), (3, '=')):
            ap = fig.add_subplot(sc_[r_, j])
            tom(ap)
            ap.text(0.5, 0.42, sym, fontsize=12, ha='center', va='center', transform=ap.transAxes)

    gx = fig.add_subplot(gs[1])
    xe, ye = np.arange(55, 156, 10), np.arange(30, 66, 5)
    gx.set_xlim(xe[0], xe[-1])
    gx.set_ylim(ye[0], ye[-1])
    ix = np.clip(np.searchsorted(xe, O.H.values, side='right') - 1, 0, len(xe) - 2)
    iy = np.clip(np.searchsorted(ye, O.sete.values, side='right') - 1, 0, len(ye) - 2)
    cnt = np.zeros((len(ye) - 1, len(xe) - 1), int)
    np.add.at(cnt, (iy, ix), 1)
    pos = gx.get_position()
    celle_in = pos.height * fig.get_figheight() / (len(ye) - 1)
    s_in = 0.95 * celle_in / 150
    k = s_in * 72
    val = {(r.iy, r.ix): r for r in R.itertuples()}
    for i in range(len(ye) - 1):
        for j in range(len(xe) - 1):
            xc, yb = (xe[j] + xe[j + 1]) / 2, ye[i] + 0.15
            n = cnt[i, j]
            if n:
                r = val[(i, j)]
                bilete(gx, fig, r.id, xc, yb, r.H * s_in, fyll=n >= 3)
                gx.annotate(str(n), xy=(xe[j], ye[i + 1]), xytext=(1.5, -1.5), textcoords='offset points', ha='left', va='top',
                            fontsize=7, family='monospace', zorder=6)
            else:
                oppriss(gx, fig, xc, yb, (xe[j] + xe[j + 1]) / 2, (ye[i] + ye[i + 1]) / 2, k, 0.4)
    order = np.argsort(-cnt.ravel(), kind='stable')
    cs = np.cumsum(cnt.ravel()[order]) / cnt.sum()
    for q, lw in ((0.5, 1.1), (0.8, 0.7), (0.95, 0.45)):
        sel = np.zeros(cnt.size, bool)
        sel[order[:np.searchsorted(cs, q) + 1]] = True
        ramme(gx, sel.reshape(cnt.shape), xe, ye, lw=lw)
    gx.set_xticks(xe)
    gx.set_yticks(ye)
    mt(gx)
    for s_ in ('top', 'right'):
        gx.spines[s_].set_visible(False)
    gx.set_xlabel(L('totalhøgd, cm', 'overall height, cm'), fontsize=8.5)
    gx.set_ylabel(L('setehøgd, cm', 'seat height, cm'), fontsize=8.5)
    gx.text(xe[-1], ye[-1] + 0.6, L(f'{len(O)} stolar, {int((cnt >= 3).sum())} celler med tre eller fleire',
                                    f'{len(O)} chairs, {int((cnt >= 3).sum())} cells with three or more'),
            ha='right', va='bottom', fontsize=8, style='italic', clip_on=False)
    gx.text(xe[0], ye[-1] + 0.6, L('linene famnar 50, 80 og 95 %', 'lines enclose 50, 80 and 95 %'), ha='left', va='bottom',
            fontsize=8, style='italic', clip_on=False)
    hode(fig, [(first, 'c', L('Grunnlikninga langs to aksar', 'The basic equation along two axes'),
                L('svart: det omhugen held; open: det ingen held', 'black: what care holds; open: what nothing holds'))])
    hode(fig, [(gx, 'd', L('Kvar stolane sit', 'Where the chairs sit'),
                L('opplæringsmusea etter totalhøgd og setehøgd; den næraste stolen i kvar celle, i same mål',
                  'the training museums by overall and seat height; the nearest chair in each cell, at one scale'))], dy=0.012)
    return fig


def maaler(ax, d):
    lo, hi = d['span']
    ax.set_xlim(lo, hi)
    ax.set_ylim(-0.25, 0.95)
    tom(ax)
    ax.plot([lo, hi], [0.36, 0.36], color=INK, lw=0.4, zorder=1)
    for v in (lo, hi):
        ax.plot([v, v], [0.31, 0.41], color=INK, lw=0.4, zorder=1)
    if 'ok' in d:
        a, b = d['ok']
        ax.add_patch(Rectangle((a, 0.27), b - a, 0.18, fc='none', ec=INK, lw=0.6, hatch='////', zorder=1.5))
        t = d['terskel']
        ax.plot([t, t], [0.2, 0.52], color=INK, lw=1.4, zorder=2)
        mono(ax, t, 0.56, d.get('tlab', tal(t)), ha='center', va='bottom')
    for v, svart, nm, dy in d.get('prikkar', []):
        ax.plot(v, 0.36, 'o', ms=4.6 if svart is not None else 2.2, mfc=INK if svart in (True, None) else 'white',
                mec=INK, mew=0.8, zorder=4)
        if nm:
            mono(ax, v, 0.36 + dy, nm, ha='center', va='bottom' if dy > 0 else 'top')
    for x_, y_, s_ in d.get('merk', []):
        mono(ax, x_, y_, s_, ha='center', va='top')
    if 'obs' in d:
        v = d['obs']
        held = d['dom'] != 'fall'
        if d.get('ki'):
            ax.plot(d['ki'], [0.36, 0.36], color=INK, lw=1.2, zorder=3)
        ax.plot(v, 0.36, 'o', ms=5.4, mfc=INK if held else 'white', mec=INK, mew=1.0, zorder=4)
        mono(ax, v, 0.17, d.get('olab', tal(v)), ha='center', va='top')
    if 'rival' in d:
        r = d['rival']
        ax.plot([r, r], [0.27, 0.45], color=INK, lw=0.8, ls=PRIKK, zorder=2)
        mono(ax, r, 0.56, d.get('rlab', tal(r, 0)), ha='center', va='bottom')
    dom = {'ja': L('heldt', 'held'), 'knapt': L('heldt knapt', 'held narrowly'), 'fall': L('fall', 'failed')}[d['dom']]
    kw = dict(xy=(0, 1), xycoords='axes fraction', textcoords='offset points', ha='left', va='baseline', annotation_clip=False)
    ax.annotate(d['kode'], xytext=(0, 17), fontsize=8, family='monospace', fontweight='bold', **kw)
    ax.annotate(dom, xytext=(22, 17), fontsize=8.5, style='italic', **kw)
    ax.annotate(d['tekst'], xytext=(0, 3), fontsize=8.5, **kw)


def profil(ax, fig, x, y, H, S_, D, k, fyll, t=6.0, ts=7.0):
    T = Affine2D().scale(k / 72) + fig.dpi_scale_trans + ScaledTranslation(x, y, ax.transData)
    a, b = -D / 2, D / 2
    v = [(a, 0), (a, H), (a + t, H), (a + t, S_), (b, S_), (b, 0), (b - t, 0), (b - t, S_ - ts), (a + t, S_ - ts), (a + t, 0), (a, 0)]
    ax.add_patch(Polygon(v, closed=True, fc=INK if fyll else 'white', ec=INK, lw=0.2 if fyll else 0.55, transform=T, zorder=4,
                         joinstyle='miter'))


def stolrute(ax, fig, x, y, H, S_, k, stil_, d=46.0):
    T = Affine2D().scale(k / 72) + fig.dpi_scale_trans + ScaledTranslation(x, y, ax.transData)
    lw = {'svart': 1.5, 'open': 0.75, 'tom': 0.35}[stil_]
    ax.add_line(Line2D([-d / 2, -d / 2, -d / 2, d / 2, d / 2], [H, 0, S_, S_, 0], color=INK, lw=lw, transform=T, zorder=4,
                       solid_joinstyle='miter', solid_capstyle='butt'))
    if stil_ == 'svart':
        ax.add_patch(Rectangle((-d / 2, S_ - 5), d, 5, fc=INK, ec='none', transform=T, zorder=4))


def fig5():
    F5 = pd.read_csv(FD / 'fig5_spreiing_periodedel.csv')
    RM = pd.read_csv(FD / 'rijksmuseum_253.csv')
    sp = F5[(F5.museum == 'RM') & (F5.maal == 'spreiing')].set_index('akse')
    pd_ = F5[(F5.museum == 'RM') & (F5.maal == 'periodedel')].set_index('akse')
    fig = plt.figure(figsize=(W, 6.6))
    outer = fig.add_gridspec(2, 1, height_ratios=[0.62, 1.45], hspace=0.38, left=0.075, right=0.985, top=0.925, bottom=0.07)
    sb = outer[0].subgridspec(2, 4, wspace=0.2, hspace=1.45)
    G = [dict(kode='P1a', tekst=L('setet minst spreidd', 'seat least spread'), span=(0, 0.3), dom='ja',
              prikkar=[(sp.loc['sete', 'verdi'], True, L('sete', 'seat'), 0.13), (sp.loc['djupn', 'verdi'], None, '', 0),
                       (sp.loc['breidd', 'verdi'], None, '', 0), (sp.loc['rygg', 'verdi'], False, L('rygg', 'back'), 0.13)],
              merk=[((sp.loc['djupn', 'verdi'] + sp.loc['breidd', 'verdi']) / 2, 0.22, L('djupn, breidd', 'depth, width'))]),
         dict(kode='P1b', tekst=L('setet under 0,10', 'seat under 0.10'), span=(0, 0.2), dom='knapt', ok=(0, 0.10), terskel=0.10,
              obs=sp.loc['sete', 'verdi'], ki=(sp.loc['sete', 'lo'], sp.loc['sete', 'hi']), olab=tal(sp.loc['sete', 'verdi'], 3)),
         dict(kode='P1c', tekst=L('ryggen over 0,20', 'back over 0.20'), span=(0.1, 0.35), dom='knapt', ok=(0.20, 0.35), terskel=0.20,
              obs=sp.loc['rygg', 'verdi'], ki=(sp.loc['rygg', 'lo'], sp.loc['rygg', 'hi']), olab=tal(sp.loc['rygg', 'verdi'], 3)),
         dict(kode='P2a', tekst=L('perioden: setet < 0,20', 'period: seat < 0.20'), span=(0, 0.5), dom='ja', ok=(0, 0.20), terskel=0.20,
              obs=pd_.loc['sete', 'verdi'], ki=(pd_.loc['sete', 'lo'], pd_.loc['sete', 'hi'])),
         dict(kode='P2b', tekst=L('perioden: ryggen > 0,40', 'period: back > 0.40'), span=(0, 0.7), dom='fall', ok=(0.40, 0.7), terskel=0.40,
              obs=pd_.loc['rygg', 'verdi'], ki=(pd_.loc['rygg', 'lo'], pd_.loc['rygg', 'hi'])),
         dict(kode='P3', tekst=L('stigning under 0,30', 'slope under 0.30'), span=(0, 1.1), dom='ja', ok=(0, 0.30), terskel=0.30,
              obs=0.20, ki=(0.11, 0.29), rival=1.0, rlab='1'),
         dict(kode='P4a', tekst=L('fast verdi slår fast del', 'fixed value beats fixed share'), span=(0, 8), dom='ja',
              prikkar=[(3.6, True, L('3,6 cm', '3.6 cm'), 0.13), (6.0, False, L('6,0 cm', '6.0 cm'), -0.17)]),
         dict(kode='P4b', tekst=L('potenslov vinn ≤ 0,3 cm', 'power law gains ≤ 0.3 cm'), span=(0, 0.6), dom='ja', ok=(0, 0.30),
              terskel=0.30, obs=0.06, olab=L('0,06', '0.06'))]
    gax = []
    for i, d in enumerate(G):
        a = fig.add_subplot(sb[i // 4, i % 4])
        maaler(a, d)
        gax.append(a)
    hode(fig, [(gax[0], 'a', L('Sju av åtte heldt', 'Seven of eight held'),
                L('dei forsegla spådommane i Rijksmuseum; skravert: det spådommen tillét', 'the sealed predictions in the Rijksmuseum; hatched: what each allows'))], dy=0.02)
    gs = outer[1].subgridspec(2, 2, width_ratios=[1.0, 1.42], height_ratios=[1, 1], wspace=0.3, hspace=0.62)
    mus = [('NM', 'o', 'white', -0.22, 'Nasjonalmuseet'), ('VA', 's', 'white', 0.0, 'V&A'),
           ('RM', 'o', INK, 0.22, L('Rijksmuseum, testa', 'Rijksmuseum, tested'))]
    ax = fig.add_subplot(gs[0, 0])
    aks = ['sete', 'djupn', 'breidd', 'rygg']
    akl = [L('sete', 'seat'), L('djupn', 'depth'), L('breidd', 'width'), L('rygg', 'back')]
    for m, mk, fc, dx, namn in mus:
        d = F5[(F5.museum == m) & (F5.maal == 'spreiing')].set_index('akse').loc[aks]
        xs = np.arange(4) + dx
        ax.errorbar(xs, d.verdi, yerr=[d.verdi - d.lo, d.hi - d.verdi], fmt=mk, ms=4.2, mfc=fc, mec=INK, mew=0.8,
                    ecolor=INK, elinewidth=0.7, capsize=0, label=namn, zorder=3)
    ax.plot([-0.4, 0.4], [0.10, 0.10], color=INK, lw=0.7, ls=STREK)
    ax.plot([2.6, 3.4], [0.20, 0.20], color=INK, lw=0.7, ls=STREK)
    mono(ax, -0.52, 0.112, '< ' + tal(0.1), ha='left', va='bottom')
    mono(ax, 3.45, 0.183, '> ' + tal(0.2), ha='right', va='top')
    ax.set_xticks(range(4))
    ax.set_xticklabels(akl)
    ax.set_ylim(0, 0.5)
    ax.set_xlim(-0.6, 3.55)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: tal(v, 1)))
    ax.tick_params(axis='y', labelfontfamily='monospace', labelsize=7.5)
    ax.set_ylabel(L('robust spreiing', 'robust spread'), fontsize=8.5)
    ax.legend(loc='upper left', fontsize=8, handletextpad=0.3, borderaxespad=0.1, labelspacing=0.3)
    a1 = ax
    ax = fig.add_subplot(gs[1, 0])
    for m, mk, fc, dx, namn in mus:
        d = F5[(F5.museum == m) & (F5.maal == 'periodedel')].set_index('akse').loc[['sete', 'rygg']]
        xs = np.arange(2) + dx
        ax.errorbar(xs, d.verdi, yerr=[d.verdi - d.lo, d.hi - d.verdi], fmt=mk, ms=4.2, mfc=fc, mec=INK, mew=0.8,
                    ecolor=INK, elinewidth=0.7, capsize=0, zorder=3)
    ax.plot([-0.4, 0.4], [0.20, 0.20], color=INK, lw=0.7, ls=STREK)
    ax.plot([0.6, 1.4], [0.40, 0.40], color=INK, lw=0.7, ls=STREK)
    mono(ax, -0.56, 0.225, '< ' + tal(0.2), ha='left', va='bottom')
    mono(ax, 0.6, 0.412, '> ' + tal(0.4), ha='left', va='bottom')
    ax.text(1.33, pd_.loc['rygg', 'verdi'], L('P2b fall', 'P2b failed'), ha='left', va='center', fontsize=8, style='italic')
    ax.set_xticks([0, 1])
    ax.set_xticklabels([L('sete', 'seat'), L('rygg', 'back')])
    ax.set_xlim(-0.6, 2.1)
    ax.set_ylim(0, 0.75)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: tal(v, 1)))
    ax.tick_params(axis='y', labelfontfamily='monospace', labelsize=7.5)
    ax.set_ylabel(L('del forklart av perioden', 'share explained by period'), fontsize=8.5)
    a2 = ax
    ax = fig.add_subplot(gs[:, 1])
    xe = np.arange(60, 201, 20)
    ye = np.arange(30, 71, 5)
    cnt = np.histogram2d(RM.sete, RM.H, bins=[ye, xe])[0]
    ax.set_xlim(60, 200)
    ax.set_ylim(30, 70)
    ax.set_xticks(xe)
    ax.set_yticks(ye)
    mt(ax)
    for s_ in ('top', 'right'):
        ax.spines[s_].set_visible(False)
    ax.set_xlabel(L('totalhøgd, cm', 'total height, cm'), fontsize=8.5)
    ax.set_ylabel(L('setehøgd, cm', 'seat height, cm'), fontsize=8.5)
    fig.canvas.draw()
    bb = ax.get_window_extent()
    cell_pt = (bb.height / fig.dpi * 72) / len(ye[:-1])
    k = 0.95 * cell_pt / 190
    H, Sv = RM.H.values, RM.sete.values
    lx, ly = np.log(H), np.log(Sv)
    i, j = np.triu_indices(len(lx), 1)
    dxx = lx[j] - lx[i]
    ok = dxx != 0
    b = np.median((ly[j] - ly[i])[ok] / dxx[ok])
    a = np.median(ly - b * lx)
    hx = np.linspace(60, 200, 100)
    mh, ms_ = np.median(H), np.median(Sv)
    hx = hx[ms_ * hx / mh <= 70]
    ax.plot(hx, ms_ * hx / mh, color=INK, lw=0.8, ls=STREK, zorder=2)
    rx = np.clip(np.searchsorted(xe, RM.H.values, side='right') - 1, 0, len(xe) - 2)
    ry = np.clip(np.searchsorted(ye, RM.sete.values, side='right') - 1, 0, len(ye) - 2)
    for ii in range(len(ye) - 1):
        for jj in range(len(xe) - 1):
            n = int(cnt[ii, jj])
            xc, yb = (xe[jj] + xe[jj + 1]) / 2, ye[ii]
            if n:
                c = RM[(ry == ii) & (rx == jj)]
                dd = ((c.H - xc) / 20) ** 2 + ((c.sete - (ye[ii] + ye[ii + 1]) / 2) / 5) ** 2
                r = c.loc[dd.sort_values(kind='stable').index[0]]
                profil(ax, fig, xc, yb, r.H, r.sete, r.D, k, n >= 3)
            else:
                oppriss(ax, fig, xc, yb, (xe[jj] + xe[jj + 1]) / 2, (ye[ii] + ye[ii + 1]) / 2, k, 0.35)
            if n:
                ax.annotate(str(n), xy=(xe[jj], ye[ii + 1]), xytext=(1.5, -1.5), textcoords='offset points', ha='left', va='top',
                            fontsize=7, family='monospace', zorder=6)
    order = np.argsort(-cnt.ravel())
    cs = np.cumsum(cnt.ravel()[order]) / cnt.sum()
    for q, lw in ((0.5, 1.1), (0.8, 0.7), (0.95, 0.45)):
        sel = np.zeros(cnt.size, bool)
        sel[order[:np.searchsorted(cs, q) + 1]] = True
        ramme(ax, sel.reshape(cnt.shape), xe, ye, lw=lw)
    ax.text(ax.get_xlim()[1], 70.6, L('stipla: éin storleiksfaktor', 'dashed: one size factor'), ha='right', va='bottom', fontsize=8,
            style='italic', clip_on=False)
    ax.text(60, 70.6, L('linene famnar 50, 80 og 95 %', 'lines enclose 50, 80 and 95 %'), ha='left', va='bottom', fontsize=8,
            style='italic', clip_on=False)
    hode(fig, [(a1, 'b', L('Setet varierer minst', 'The seat varies least'), L('robust spreiing i tre museum', 'robust spread in three museums')),
               (ax, 'd', L('Setet står når stolen veks', 'The seat stays as chairs grow'),
                L('253 stolar i Rijksmuseum i same mål; stigning ', '253 chairs in the Rijksmuseum at one scale; slope ') + tal(b, 2)
                + ' (' + tal(0.11) + L(' til ', ' to ') + tal(0.29) + ')')])
    hode(fig, [(a2, 'c', L('Perioden styrer ryggen', 'Period drives the back'), L('del av variansen', 'share of variance'))], dy=0.012)
    return fig


def fig6():
    r6 = json.load(open(PETRO + 'helleristingar-som-sinn-resultat-runde6.json'))
    r8 = json.load(open(PETRO + 'helleristingar-som-sinn-resultat-runde8.json'))['R8 trinnet i andre motiv']
    r3 = json.load(open(PETRO + 'helleristingar-som-sinn-resultat-runde3.json'))
    r7 = json.load(open(PETRO + 'helleristingar-som-sinn-resultat-runde7.json'))
    SK = json.load(open(FD / 'skip_lengd.json'))['skip']
    FR = json.load(open(FD / 'formrom_skip.json'))['element']
    OM = json.load(open(FD / 'omarbeiding_tid.json'))
    fig = plt.figure(figsize=(W, 7.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.05], height_ratios=[1, 1.22], wspace=0.5, hspace=0.42,
                          left=0.1, right=0.975, top=0.925, bottom=0.06)
    ax = fig.add_subplot(gs[0, 0])
    mid6 = [0.25, 1.0, 4.47, 31.6, 316, 3162]
    mid4 = [0.25, 1.0, 4.47, 22.4]
    serie = [(r6['klassar']['same fase'], mid6, 'tre tal', 0.88, 'o', INK, '-', L('skip, same fase', 'ships, same phase')),
             (r8['menneske'], mid4, None, 1.0, 'o', 'white', STREK, L('menneske, spådd først', 'humans, predicted first')),
             (r8['dyr_skildrande'], mid4, None, 1.14, 's', 'white', PRIKK, L('dyr, skildrande', 'animals, descriptive'))]
    for d, mids, mal, f, mk, fc, ls, namn in serie:
        ks = [k for k in d if isinstance(d[k], dict)]
        R = np.array([(d[k][mal] if mal else d[k])['R'] for k in ks])
        ci = np.array([(d[k][mal] if mal else d[k])['ki95'] for k in ks])
        xs = np.array(mids[:len(ks)]) * f
        ax.plot(xs, R, color=INK, lw=0.8, ls=ls, zorder=2)
        ax.errorbar(xs, R, yerr=[R - ci[:, 0], ci[:, 1] - R], fmt=mk, ms=4.2, mfc=fc, mec=INK, mew=0.8, ecolor=INK,
                    elinewidth=0.7, capsize=0, zorder=3, label=namn)
    ax.axhline(1.0, color=INK, lw=0.5, ls=PRIKK, zorder=1)
    ax.plot([0.16, 0.16, 0.5, 0.5], [1.15, 1.17, 1.17, 1.15], color=INK, lw=0.7)
    ax.text(0.17, 1.185, L('ei armlengd', 'an arm’s length'), ha='left', va='bottom', fontsize=8, style='italic')
    ax.set_xscale('log')
    ax.xaxis.set_major_locator(FixedLocator([0.5, 2, 10, 100, 1000, 10000]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: {0.5: tal(0.5, 1), 2: '2', 10: '10', 100: '100', 1000: '1 km', 10000: '10 km'}.get(v, '')))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: tal(v, 1)))
    mt(ax)
    ax.set_ylim(0.6, 1.24)
    ax.set_xlim(0.15, 6000)
    ax.set_xlabel(L('avstand mellom figurane, m', 'distance between figures, m'), fontsize=8.5)
    ax.set_ylabel(L('ulikskap, del av bakgrunnen', 'unlikeness, share of background'), fontsize=8.5)
    ax.legend(loc='lower right', fontsize=8, handletextpad=0.3, borderaxespad=0.1, labelspacing=0.3)
    a1 = ax
    sub = gs[0, 1].subgridspec(2, 1, height_ratios=[0.5, 1], hspace=0.16)
    ax = fig.add_subplot(sub[0])
    x = 0.0
    for d in SK:
        slot = max(d['lengd_cm'], 58)
        x0 = x + (slot - d['lengd_cm']) / 2
        ax.add_patch(PathPatch(sti(d, lambda V, x0=x0: V + [x0, 0]), fc=INK, ec='none', zorder=3))
        mono(ax, x + slot / 2, -6, f"{round(d['lengd_cm']):g}" + (' cm' if d is SK[-1] else ''), ha='center', va='top')
        x += slot + 10
    skala(ax, x - 10, 66)
    ax.set_xlim(-4, x - 6)
    ax.set_ylim(-26, 82)
    ax.set_aspect('equal')
    tom(ax)
    sk_ax = ax
    ax = fig.add_subplot(sub[1])
    v = r3['estimat']['vekst']
    rader = [('strekavstand_mot_lengd', L('avstand mellom strekar', 'stroke spacing'), INK),
             ('mannskap_mot_lengd', L('tal på strekar', 'number of strokes'), INK),
             ('hogd_mot_lengd', L('høgd på skroget', 'hull height'), 'white'),
             ('areal_mot_lengd', L('areal', 'area'), 'white')]
    for i, (k, namn, fc) in enumerate(rader):
        b, (lo, hi) = v[k]['b'], v[k]['ki95']
        y = len(rader) - 1 - i
        ax.plot([lo, hi], [y, y], color=INK, lw=0.9)
        ax.plot(b, y, 'o', ms=4.8, mfc=fc, mec=INK, mew=0.8)
        ax.text(-0.33, y, namn, ha='right', va='center', fontsize=8.5)
        mono(ax, 1.93, y, tal(b, 2), ha='right', va='center')
    ax.axvline(0, color=INK, lw=0.5, ls=PRIKK, zorder=0.5)
    ax.axvline(1, color=INK, lw=0.5, ls=PRIKK, zorder=0.5)
    ax.text(0, 3.7, L('står', 'stays'), ha='center', va='bottom', fontsize=8, style='italic', bbox=KVIT)
    ax.text(1, 3.7, L('følgjer lengda', 'tracks length'), ha='center', va='bottom', fontsize=8, style='italic', bbox=KVIT)
    mono(ax, v['strekavstand_mot_lengd']['b'] + 0.1, 3.18, L('5,1 cm', '5.1 cm'), va='bottom', ha='left')
    ax.set_yticks([])
    ax.spines['left'].set_visible(False)
    ax.set_ylim(-0.6, 4.2)
    ax.set_xlim(-0.3, 1.95)
    ax.set_xticks([0, 0.5, 1, 1.5])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v_, p: tal(v_, 1)))
    mt(ax)
    ax.set_xlabel(L('stigning mot skipslengd, log-log', 'slope against ship length, log-log'), fontsize=8.5)
    hode(fig, [(a1, 'a', L('Likskapen har eit trinn ved ein halv meter', 'Likeness steps up within half a metre'),
                L('ulikskap mot avstand, same fase', 'unlikeness against distance, same phase')),
               (sk_ax, 'b', L('Handa held takta', 'The hand keeps time'),
                L('seks skip i same mål, og stigninga når skipet veks', 'six ships at one scale, and the slopes as ships grow'))])
    ax = fig.add_subplot(gs[1, 0])
    T = np.array(r3['estimat']['formrom']['teljing'])
    nk, ns = T.shape
    kb = np.linspace(-0.10, 0.25, nk + 1)
    sb = np.linspace(0.0, 0.5, ns + 1)
    for e in FR:
        if e['kind'] == 'prikk':
            continue
        p = sti(e)
        if e['kind'] == 'glyf' or (e['kind'] == 'skip' and not e['fill']):
            cx, cy = np.asarray(e['v'], float).mean(0)
            ci, cj = int(np.clip(np.searchsorted(kb, cy) - 1, 0, nk - 1)), int(np.clip(np.searchsorted(sb, cx) - 1, 0, ns - 1))
            if T[ci, cj] >= 3 and (e['kind'] == 'glyf' or cy > (kb[ci] + kb[ci + 1]) / 2):
                continue
        if e['kind'] == 'ramme':
            ax.add_patch(PathPatch(p, fc='none', ec=INK, lw=1.0, zorder=6))
        elif e['kind'] == 'skip':
            ax.add_patch(PathPatch(p, fc=INK if e['fill'] else 'none', ec='none' if e['fill'] else INK, lw=0.45, zorder=4))
        else:
            ax.add_patch(PathPatch(p, fc='none', ec=INK, lw=0.4 if e['dash'] else 0.5, ls=PRIKK if e['dash'] else '-', zorder=3))
    for i in range(nk):
        for j in range(ns):
            if T[i, j] >= 3:
                mono(ax, sb[j + 1] - 0.004, kb[i + 1] - 0.004, str(T[i, j]), ha='right', va='top', zorder=7)
            elif T[i, j]:
                mono(ax, sb[j + 1] - 0.004, kb[i] + 0.003, str(T[i, j]), ha='right', va='bottom', zorder=7)
    for i, j, n in r7['celler_streng']:
        ax.plot(sb[j] + 0.011, kb[i + 1] - 0.010, '^', ms=3.4, color=INK, zorder=7)
    ax.set_xlim(-0.004, 0.504)
    ax.set_ylim(-0.106, 0.256)
    ax.set_box_aspect(423.5 / 353.6)
    for s_ in ('top', 'right'):
        ax.spines[s_].set_visible(False)
    ax.set_xticks(sb)
    ax.set_xticklabels([tal(v_, 2) if k_ % 2 == 0 else '' for k_, v_ in enumerate(sb)])
    ax.set_yticks(kb)
    ax.set_yticklabels([tal(v_, 2) for v_ in kb])
    mt(ax)
    ax.tick_params(length=2)
    ax.set_xlabel(L('stamnstigning, del av spennet', 'stem rise, share of span'), fontsize=8.5)
    ax.set_ylabel(L('kjølkrumming, del av spennet', 'keel curvature, share of span'), fontsize=8.5)
    a3 = ax
    sub = gs[1, 1].subgridspec(2, 1, height_ratios=[1.0, 0.9], hspace=0.12)
    ax = fig.add_subplot(sub[0])
    pos = [(0, 0), (1, 0), (0, 1), (1, 1)]
    bx_ = [0.0, OM['skip'][0]['lengd_cm'] + 34]
    for d, (cx_, ry) in zip(OM['skip'], pos):
        x = bx_[cx_] + (0 if ry == 0 or cx_ == 0 else (OM['skip'][1]['lengd_cm'] - d['lengd_cm']) / 2)
        y = -ry * 78
        ax.add_patch(PathPatch(sti(d['gamal'], lambda V, x=x, y=y: V + [x, y]), fc=INK, ec='none', zorder=3))
        ax.add_patch(PathPatch(sti(d['ny'], lambda V, x=x, y=y: V + [x, y]), fc='none', ec=INK, lw=0.5, zorder=4))
        mono(ax, x + d['lengd_cm'] / 2, y - 6, f"{d['stad'].replace('Tanum ', '')} · {d['fra']} {L('til', 'to')} {d['til']}",
             ha='center', va='top')
    xr = bx_[1] + OM['skip'][1]['lengd_cm']
    skala(ax, 50, 46)
    ax.set_xlim(-4, xr + 4)
    ax.set_ylim(-104, 62)
    ax.set_aspect('equal')
    tom(ax)
    om_ax = ax
    ax = fig.add_subplot(sub[1])
    for bg in OM['bogar']:
        V = np.asarray(bg['v'], float)
        ax.add_patch(PathPatch(MPath(np.c_[-V[:, 0], V[:, 1]], bg['c']), fc='none', ec=INK, lw=bg['lw'] * 0.8, zorder=3))
        top_ = V[np.argmax(V[:, 1])]
        ax.text(-top_[0], top_[1], str(bg['n']), ha='center', va='center', fontsize=7.5, family='monospace',
                bbox=dict(fc='white', ec='none', pad=0.6), zorder=4)
    for pk in OM['prikkar']:
        ax.plot(-pk['ar'], 0, 'o', ms=4, color=INK, zorder=5, clip_on=False)
        mono(ax, -pk['ar'], 5, str(pk['n']), ha='center', va='bottom')
    ax.plot([-1760, -260], [0, 0], color=INK, lw=0.6, zorder=2)
    for ar_ in (1700, 1400, 1100, 900, 600, 300):
        ax.plot([-ar_, -ar_], [0, -4], color=INK, lw=0.6)
        if ar_ != 900: mono(ax, -ar_, -7, f'{ar_}' + (L(' f.Kr.', ' BC') if ar_ == 300 else ''), ha='left' if ar_ == 300 else 'center', va='top')
    for k_, (a_, b_) in enumerate(((1700, 1400), (1400, 1100), (1100, 900), (900, 600), (600, 300)), start=1):
        ax.text(-(a_ + b_) / 2, -22, f"{L('fase', 'phase')} {k_}", ha='center', va='top', fontsize=8, style='italic')
    ax.set_xlim(-1780, -150)
    ax.set_ylim(-34, 74)
    tom(ax)
    hode(fig, [(a3, 'c', L('Skipa fyller ni av 49 celler', 'Ships fill nine of 49 cells'),
                L('706 skip i skipsrommet etter Raup; 34 fell utanfor', '706 ships in the ship space after Raup; 34 fall outside')),
               (om_ax, 'd', L('Omarbeidinga legg til ved stamnane', 'Reworking adds at the stems'),
                L('fire skip i same mål, og tida mellom versjonane', 'four ships at Aspeberget (Tanum) at one scale, and the time between versions'))])
    return fig


FIGURAR = {'figur1': fig1, 'figur2': fig2, 'figur3': fig3, 'figur4': fig4, 'figur5': fig5,
           'figur6': fig6, 'figur7': fig7, 'figur8': fig8, 'figur9': fig9}


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--fire-hundrear', required=True)
    ap.add_argument('--helleristingar', required=True)
    ap.add_argument('--forsok', required=True)
    ap.add_argument('--fontar')
    a = ap.parse_args()
    if a.fontar:
        import os
        os.environ['FONTAR'] = a.fontar
    IMG1, PETRO = a.fire_hundrear, str(pathlib.Path(a.helleristingar)) + '/'
    FORSOK = pathlib.Path(a.forsok)
    STYRKE = FORSOK / 'STYRKE.json'
    stil()
    LANG = 'nn'
    for namn, f in FIGURAR.items():
        lagre(f(), namn)
