"""Plansjane til innstigingsprøvene: klumpete eller jamt (I1), gratis lunsj i tal (I2) og rekneskapen (I3). Svart blekk."""
import json
from felles import *
from scipy.stats import gaussian_kde
import matplotlib.gridspec as gs

RI = json.load(open(UT / 'i_resultat.json')); A = np.load(CACHE / 'i_aspekt.npz')
z = np.load(CACHE / 'skip.npz', allow_pickle=True); kap, rho, sid = z['kap'].astype(float), z['rho'].astype(float), z['ids']
lo_ = lon[sid]; W, E = lo_ < 12, lo_ > 16

def tettleik(ax, x, h, grid, ls, lab, lw=1.1):
    k = gaussian_kde(x, bw_method=h / np.std(x, ddof=1)); ax.plot(grid, k(grid), color='k', ls=ls, lw=lw, label=lab)

def i1():
    fig = plt.figure(figsize=(TW, 6.4)); g = gs.GridSpec(2, 3, height_ratios=[1, 1.35], hspace=0.5, wspace=0.32, left=0.08, right=0.98, top=0.88, bottom=0.08)
    for j, (nm, x, rng, lab) in enumerate([('kjolboge', kap, (-0.08, 0.22), 'kjølboge'), ('stamnreising', rho, (0, 0.5), 'stamnreising'),
                                           ('log_aspekt_skip', np.log(A['skip'][A['skip'] > 1.2]), (np.log(1.5), np.log(9)), 'lengd / høgd')]):
        ax = fig.add_subplot(g[0, j]); grid = np.linspace(*rng, 400); h = RI['I1'][nm]['k1']['h']
        if j < 2:
            tettleik(ax, x[W], RI['I1'][nm + '_vest']['h'], grid, '-', 'vest'); tettleik(ax, x[E], RI['I1'][nm + '_aust']['h'], grid, (0, (3, 2)), 'aust')
            ax.set_xlim(*rng); komma(ax, y=False)
        else:
            tettleik(ax, x, h, grid, '-', 'alle')
            ax.set_xlim(*rng); tk = [2, 3, 4, 6, 8]; ax.set_xticks(np.log(tk)); ax.set_xticklabels([str(t) for t in tk])
        ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.set_xlabel(lab)
        ax.text(0.5, 1.03, f'p = {nk(RI["I1"][nm]["k1"]["p"], 2)}' if j == 2 else f'p = {nk(RI["I1"][nm + "_vest"]["p"], 2)} og {nk(RI["I1"][nm + "_aust"]["p"], 2)}', transform=ax.transAxes, ha='center', va='bottom', fontsize=8)
        if j == 0: ax.legend(fontsize=7.5, loc='center right', handlelength=2.5, bbox_to_anchor=(1.0, 0.55))
    fig.axes[0].text(-0.05, 1.2, 'a', transform=fig.axes[0].transAxes, fontsize=12, fontweight='bold', ha='left', va='bottom')
    fig.axes[0].text(0.08, 1.2, 'Éin topp, ved bandbreidda der ein andre topp ville kome', transform=fig.axes[0].transAxes, fontsize=11, ha='left', va='bottom')
    ax = fig.add_subplot(g[1, :]); KE = np.linspace(-0.10, 0.25, 8); RE = np.linspace(0, 0.5, 8)
    for v in KE: ax.axvline(v, color='k', lw=0.2)
    for v in RE: ax.axhline(v, color='k', lw=0.2)
    gx, gy = np.meshgrid(np.linspace(-0.1, 0.25, 140), np.linspace(0, 0.5, 140))
    for m, ls in ((W, '-'), (E, (0, (3, 2)))):
        k = gaussian_kde(np.vstack([kap[m], rho[m]]), bw_method=0.25); Z = k(np.vstack([gx.ravel(), gy.ravel()])).reshape(gx.shape); Z /= Z.max()
        ax.contour(gx, gy, Z, levels=[0.1, 0.3, 0.5, 0.7, 0.9], colors='k', linewidths=0.7 if ls == '-' else 0.8, linestyles=[ls] * 5)
    ax.plot([], [], 'k-', lw=0.8, label=f'vest, {tal(W.sum())} skip'); ax.plot([], [], 'k', ls=(0, (3, 2)), lw=0.8, label=f'aust, {tal(E.sum())} skip')
    ax.set_xlim(-0.1, 0.25); ax.set_ylim(0, 0.5); ax.set_aspect(0.7 * 0.35 / 0.5 * 1.0); ax.set_xlabel('kjølboge'); ax.set_ylabel('stamnreising'); komma(ax)
    ax.legend(fontsize=8, loc='upper right'); bokstav(ax, 'b', 'Formrommet: éin haug, same stad', x=-0.02, y=1.03)
    lagre(fig, 'i1-klumpar')

def i2():
    fig = plt.figure(figsize=(TW, 7.0)); KL = ['skip', 'steinalderbåt', 'menneske', 'firfotingar', 'elg']
    g = gs.GridSpec(len(KL), 2, width_ratios=[2.3, 1], hspace=0.35, wspace=0.12, left=0.13, right=0.98, top=0.95, bottom=0.08)
    for i, k in enumerate(KL):
        a = A[k]; a = a[(a > 1.5) & (a < 6.5)]; ax = fig.add_subplot(g[i, 0])
        b = np.arange(1.5, 6.51, 0.05); hst, _ = np.histogram(a, b); dens = hst / hst.sum() / 0.05
        ax.step(b[:-1], dens, where='post', color='k', lw=0.6)
        la = np.log(a); kd = gaussian_kde(la, bw_method=0.12 / la.std(ddof=1)); xx = np.linspace(1.5, 6.5, 500)
        ax.plot(xx, kd(np.log(xx)) / xx, color='k', lw=1.1, ls=(0, (3, 1.5)))
        for n in range(2, 7):
            ax.axvspan(n - 0.1, n + 0.1, color='w', ec='k', lw=0, hatch='....', zorder=0)
        ax.set_xlim(1.5, 6.5); ax.set_yticks([]); ax.spines['left'].set_visible(False)
        ax.text(-0.02, 0.5, f'{k}\n{tal(len(a))}', transform=ax.transAxes, ha='right', va='center', fontsize=8.5)
        if i < len(KL) - 1: ax.set_xticklabels([])
        else: ax.set_xlabel('lengd / høgd'); komma(ax, y=False)
    fig.axes[0].text(0, 1.18, 'a', transform=fig.axes[0].transAxes, fontsize=12, fontweight='bold', ha='left', va='bottom')
    fig.axes[0].text(0.05, 1.18, 'Fordeling og heile forhold (prikka)', transform=fig.axes[0].transAxes, fontsize=11, ha='left', va='bottom')
    ax = fig.add_subplot(g[:, 1])
    for i, k in enumerate(KL):
        r = RI['I2'][k]; ax.hlines(i, r['ki'][0], r['ki'][1], color='k', lw=0.6); ax.plot(r['ratio'], i, 'ko', ms=5, mfc='k')
    ax.axvline(1, color='k', lw=0.4, ls=(0, (1, 2))); ax.set_ylim(len(KL) - 0.5, -0.5); ax.set_yticks(range(len(KL))); ax.set_yticklabels([])
    ax.set_xlim(0.5, 1.5); komma(ax, y=False); ax.set_xlabel('innan ±0,1 av heilt forhold,\nmot glatt fordeling')
    bokstav(ax, 'b', 'Overvekt', x=0.08, y=1.0)
    lagre(fig, 'i2-tal')

def i3():
    TEO = ['sverm', 'båt', 'éi form', 'klumpar', 'tal']
    RAD = [  # (prøve, funn, merke per lære: ● passar, × mot, tomt: seier ikkje noko)
        ('Formnaboar (U5)', '1,9× innan 1 km', ['●', '', '', '', '']),
        ('Same ark (U1)', '0,94; sokna 1,02', ['●', '', '', '', '']),
        ('Grunnlikninga (U2)', 'handa betaler ikkje stamnen', ['×', '●', '●', '', '']),
        ('Typar (R4-2)', 'eitt felt', ['', '', '●', '×', '']),
        ('Klumpar (I1)', 'éin topp, p 0,44 til 0,80', ['', '●', '●', '×', '']),
        ('Heile forhold (I2)', '0,88 til 1,10', ['', '', '', '', '×']),
        ('Isolerte berg (L3)', '0,59 mot spådd over 1', ['×', '×', '×', '×', '']),
        ('Aust og vest (L4)', '0,011; sverm 1,4 %', ['×', '●', '●', '×', '']),
        ('Kontakt (L5)', 'sverm treng 1 av 10', ['×', '', '', '', '']),
        ('Parametrar (L6)', '36 av 36 bommar', ['×', '', '', '', '']),
        ('Ein annan båt (D1)', 'nord = sør, 0,007; sverm 12 %', ['×', '(×)', '●', '', '']),
        ('Strekkalkert nord (D2)', 'fire berg; treng 35 til 60', ['', '?', '?', '', '']),
        ('Ornament utan førebilete (U4)', 'to hjul i aust', ['', '?', '?', '', '']),
    ]
    fig = plt.figure(figsize=(TW, 6.6)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
    x0, xf, xs = 2, 33, [64, 72, 80, 88, 96]; y0, dy = 90, 5.8
    for x, t in zip(xs, TEO): ax.text(x, y0 + 3.2, t, rotation=0, ha='center', va='bottom', fontsize=9)
    ax.text(x0, y0 + 3.2, 'prøve', ha='left', va='bottom', fontsize=9, style='italic'); ax.text(xf, y0 + 3.2, 'funn', ha='left', va='bottom', fontsize=9, style='italic')
    ax.plot([x0, 99], [y0 + 2.4] * 2, color='k', lw=0.6)
    for i, (p, f, mk) in enumerate(RAD):
        y = y0 - i * dy; ax.text(x0, y, p, ha='left', va='center', fontsize=9); ax.text(xf, y, f, ha='left', va='center', fontsize=8.5)
        for x, m in zip(xs, mk):
            if m == '●': ax.plot(x, y, 'ko', ms=6)
            elif m == '×': ax.plot(x, y, 'kx', ms=7, mew=1.4)
            elif m == '?': ax.text(x, y, '?', ha='center', va='center', fontsize=11)
            elif m == '(×)': ax.plot(x, y, 'kx', ms=5, mew=0.9); ax.text(x - 2.2, y, '(', ha='center', va='center', fontsize=11); ax.text(x + 2.2, y, ')', ha='center', va='center', fontsize=11)
        if i == 9: ax.plot([x0, 99], [y - dy / 2] * 2, color='k', lw=0.4, ls=(0, (1, 2)))
    yb = y0 - len(RAD) * dy + 1.5; ax.plot([x0, 99], [yb + 1.5] * 2, color='k', lw=0.6)
    ax.text(x0, yb - 2, 'mot', ha='left', va='center', fontsize=9, style='italic')
    for j, x in enumerate(xs):
        n = sum(r[2][j] == '×' for r in RAD); ax.text(x, yb - 2, str(n), ha='center', va='center', fontsize=10, family='DejaVu Sans Mono')
    lagre(fig, 'i3-rekneskapen')

if __name__ == '__main__':
    i1(); i2(); i3(); print('ok')
