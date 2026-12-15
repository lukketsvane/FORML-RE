"""Plansjane til dei fire Levin-inngrepa: kniven, pulsen, blokka samtale og kaotisk start. Svart blekk."""
import pickle, json
from felles import *
from l_modell import LAERER, SP, LO, HI, FSTJ, G, P
from l_inngrep import DOSAR, SEG, VARE
import matplotlib.gridspec as gs

R = pickle.load(open(CACHE / 'l_inngrep.pkl', 'rb')); DR = json.load(open(UT / 'l_data_resultat.json'))
NAMN = {'sverm': 'sverm', 'attraksjon': 'attraksjon', 'innstiging': 'innstiging', 'to former': 'to former'}
MK = {'sverm': dict(marker='o', mfc='k'), 'attraksjon': dict(marker='o', mfc='w'), 'innstiging': dict(marker='s', mfc='w'), 'to former': dict(marker='^', mfc='w')}
LS = {'sverm': '-', 'attraksjon': (0, (4, 2)), 'innstiging': (0, (1, 1.5)), 'to former': (0, (5, 1.5, 1, 1.5))}
LW = {'sverm': 1.3, 'attraksjon': 0.9, 'innstiging': 0.9, 'to former': 0.9}
XG = np.linspace(0, P['kyst'], 400)

def profilar(Xs):
    """median øvre og nedre kant per kolonne for retta skip (96 x 160)"""
    ink = Xs > 0.5; har = ink.any(1); H = ink.shape[1]
    top = np.where(har, np.argmax(ink, 1), np.nan); bot = np.where(har, H - 1 - np.argmax(ink[:, ::-1, :], 1), np.nan)
    ok = har.mean(0) > 0.5; k = np.ones(5) / 5
    def g(v): v = np.where(ok, v, np.nan); s = np.convolve(np.nan_to_num(v, nan=np.nanmean(v)), k, 'same'); s[:2] = v[:2]; s[-2:] = v[-2:]; return np.where(ok, s, np.nan)
    return g(np.nanmedian(top, 0)), g(np.nanmedian(bot, 0)), g(np.nanpercentile(top, 25, 0)), g(np.nanpercentile(bot, 75, 0))
def skipspar(ax, par):
    """teikn medianskipet (tjukk) og kvartilane (tynn) for kvar gruppe"""
    xs = np.arange(160)
    for Xs, ls, lab in par:
        t, b, t25, b75 = profilar(Xs)
        ax.plot(xs, t, color='k', ls=ls, lw=1.1, label=lab); ax.plot(xs, b, color='k', ls=ls, lw=1.1)
        ax.plot(xs, t25, color='k', ls=ls, lw=0.4); ax.plot(xs, b75, color='k', ls=ls, lw=0.4)
    ax.set_xlim(-2, 162); ax.set_ylim(80, 12); ax.set_aspect('equal'); ax.axis('off')

def glatt(x, p, s=6.0):
    w = np.exp(-0.5 * ((XG[:, None] - x[None]) / s) ** 2); return (w @ p) / w.sum(1)
def rygg(ax, x, prof, merk=(), amp=4.0, dy=1.0, seg=SEG, tekst=None, s=6.0):
    """kymogram som ryggliner: stamnreisinga langs kysten (glatta over 6 km), éi line per 10 steg, nedover i tid"""
    n = len(prof); ref = np.median(prof[0])
    for i, p in enumerate(prof):
        b = -i * dy; y = b + amp * (glatt(x, p, s) - ref)
        ax.fill_between(XG, b - 0.2, y, color='w', lw=0, zorder=2 * i + 1)
        ax.plot(XG, y, color='k', lw=1.1 if i in merk else 0.45, zorder=2 * i + 2)
    top = 2.2
    ax.plot(seg, [top, top], color='k', lw=0.8, solid_capstyle='butt', clip_on=False)
    for s in seg: ax.plot([s, s], [top - 0.35, top], color='k', lw=0.8, clip_on=False)
    if tekst: ax.text(np.mean(seg), top + 0.25, tekst, ha='center', va='bottom', fontsize=8)
    ax.set_xlim(0, P['kyst']); ax.set_ylim(-(n - 1) * dy - 0.6, top + 1.4); ax.axis('off')

def tidsakse(ax, n, dy, steg, tekst='steg'):
    """liten tidspil til venstre for ryggline-panela"""
    ax.annotate('', xy=(-14, -(n - 1) * dy), xytext=(-14, 0), arrowprops=dict(arrowstyle='-|>', lw=0.5, color='k', mutation_scale=6), annotation_clip=False)
    ax.text(-20, -(n - 1) * dy / 2, f'{steg} {tekst}', rotation=90, ha='right', va='center', fontsize=7.5)

def km_skala(ax, y):
    ax.plot([0, 100], [y, y], color='k', lw=0.8, solid_capstyle='butt', clip_on=False)
    ax.text(50, y - 0.4, '100 km', ha='center', va='top', fontsize=7.5)

# ---------------- L1 kniven ----------------
def l1():
    K = R['kniven']; fig = plt.figure(figsize=(TW, 7.2))
    g = gs.GridSpec(2, 4, height_ratios=[2.5, 1], hspace=0.28, wspace=0.08, left=0.09, right=0.99, top=0.93, bottom=0.08)
    for j, l in enumerate(LAERER):
        ax = fig.add_subplot(g[0, j]); sp = K[l]['spor']; prof = np.r_[[sp['m0']], sp['prof']]
        rygg(ax, sp['x'], prof, merk=(0, 1), tekst='skore bort' if j == 0 else None)
        ax.set_title(NAMN[l], fontsize=10, pad=14)
        if j == 0: bokstav(ax, 'a', '', x=-0.12, y=1.04); tidsakse(ax, len(prof), 1.0, 300); km_skala(ax, -len(prof) - 0.4)
    ax = fig.add_subplot(g[1, :]); bins = np.array([0, 10, 20, 30, 40, 50.01]); xc = (bins[:-1] + bins[1:]) / 2
    for k, l in enumerate(LAERER):
        t, d = K[l]['tid'], K[l]['djup']; med, q1, q3 = [], [], []
        for a, b in zip(bins[:-1], bins[1:]):
            v = t[(d >= a) & (d < b)]; med.append(np.median(v)); q1.append(np.percentile(v, 25)); q3.append(np.percentile(v, 75))
        xo = xc + (k - 1.5) * 1.3
        ax.vlines(xo, q1, q3, color='k', lw=0.5); ax.plot(xo, med, color='k', ls=LS[l], lw=LW[l], ms=4.5, mew=0.7, label=NAMN[l], **MK[l])
    ax.set_xlabel('km inn frå kanten av såret'); ax.set_ylabel('steg til grodd'); ax.set_xticks([0, 10, 20, 30, 40, 50]); ax.set_ylim(0, None)
    ax.legend(loc='upper left', fontsize=8, ncol=4, handlelength=3.2); komma(ax)
    bokstav(ax, 'b', 'Svermen gror frå kantane, dei andre over alt på ein gong', x=-0.06, y=1.04)
    lagre(fig, 'l1-kniven')

# ---------------- L2 pulsen ----------------
def l2():
    Pu = R['pulsen']; d0 = 0.4; fig = plt.figure(figsize=(TW, 7.6))
    g = gs.GridSpec(2, 4, height_ratios=[2.3, 1], hspace=0.30, wspace=0.08, left=0.09, right=0.97, top=0.93, bottom=0.075)
    for j, l in enumerate(LAERER):
        ax = fig.add_subplot(g[0, j]); sp = Pu[l]['spor'][d0]
        rygg(ax, sp['x'], sp['prof'], merk=(0, 1), tekst='puls' if j == 0 else None)
        ax.set_title(NAMN[l], fontsize=10, pad=14)
        if j == 0: bokstav(ax, 'a', '', x=-0.12, y=1.04); tidsakse(ax, len(sp['prof']), 1.0, 330); km_skala(ax, -len(sp['prof']) - 0.4)
    g2 = gs.GridSpecFromSubplotSpec(1, 2, g[1, :], wspace=0.32)
    ax = fig.add_subplot(g2[0]); ax2 = fig.add_subplot(g2[1]); tt = np.arange(10, 301, 10); di = int(np.argmin(np.abs(DOSAR - d0)))
    for l in LAERER:
        F = Pu[l]['Fnetto']; m = np.median(F[:, :, 9], 0); q = np.percentile(F[:, :, 9], [25, 75], 0)
        ax.vlines(DOSAR, q[0], q[1], color='k', lw=0.5); ax.plot(DOSAR, m, color='k', ls=LS[l], lw=LW[l], ms=4, mew=0.7, label=NAMN[l], **MK[l])
        ax2.plot(tt, np.median(F[:, di, :], 0), color='k', ls=LS[l], lw=LW[l])
    ax.set_xlabel('dose (drag mot G per steg i 15 steg)'); ax.set_ylabel('flytt mot G, 100 steg etter'); ax.legend(fontsize=7.5, loc='upper left', handlelength=3)
    ax2.set_xlabel('steg etter pulsen'); ax2.set_ylabel(f'flytt mot G, dose {nk(d0, 1)}'); ax2.set_xlim(0, 305); ax2.set_xticks([0, 100, 200, 300]); ax2.set_ylim(-0.02, None); ax.set_ylim(-0.02, None)
    for a in (ax, ax2): komma(a)
    bokstav(ax, 'b', 'Dose og svar', x=-0.14, y=1.06); bokstav(ax2, 'c', 'Kor lenge det sit', x=-0.14, y=1.06)
    lagre(fig, 'l2-pulsen')

# ---------------- L3 blokka samtale ----------------
def l3():
    from mpl_toolkits.basemap import Basemap
    B = R['blokka']; fig = plt.figure(figsize=(TW, 6.9))
    g = gs.GridSpec(2, 2, height_ratios=[1, 1.25], hspace=0.42, wspace=0.34, left=0.10, right=0.98, top=0.94, bottom=0.07)
    ax = fig.add_subplot(g[0, 0]); tt = np.arange(0, 600, 10)
    for l in LAERER:
        S = B[l]['SD'] / B[l]['SD'][:, :1]; ax.plot(tt, np.median(S, 0), color='k', ls=LS[l], lw=LW[l], label=NAMN[l])
    Sk = B['sverm']['SDk'] / B['sverm']['SDk'][:, :1]; ax.plot(tt, np.median(Sk, 0), color='k', lw=0.4)
    ax.text(300, 1.12, 'utan blokk (sverm)', ha='center', va='bottom', fontsize=7.5)
    ax.set_xlabel('steg etter at lyskjegla vart 0'); ax.set_ylabel('spreiing mellom berg, mot før'); ax.set_ylim(0.7, 2.2); ax.set_xlim(0, 600)
    ax.legend(fontsize=7.5, loc='upper left', handlelength=3, ncol=2); komma(ax)
    bokstav(ax, 'a', 'Modellen: blokka samtale', x=-0.2, y=1.06)
    ax = fig.add_subplot(g[0, 1]); xs = []
    for k, l in enumerate(LAERER):
        r = B[l]['ratio']; r = r[np.isfinite(r) & (r > 0)]; m = np.median(r); q = np.percentile(r, [25, 75])
        ax.vlines(k, q[0], q[1], color='k', lw=0.6); ax.plot(k, m, color='k', ms=5, mew=0.7, ls='none', **MK[l]); xs.append(NAMN[l])
    for k, (nm, lab) in enumerate([('silhuett_2km', '2'), ('silhuett_5km', '5'), ('silhuett_10km', '10'), ('kjol_stamn_2km', '2'), ('kjol_stamn_5km', '5'), ('kjol_stamn_10km', '10')]):
        v = DR['isolasjon'][nm]; xk = 5 + k + (k >= 3) * 0.6
        ax.vlines(xk, max(v['ki'][0], 0.05), v['ki'][1], color='k', lw=0.6); ax.plot(xk, v['ratio'], 'kD', ms=4.5, mfc='k' if k < 3 else 'w', mew=0.7); xs.append(lab)
    ax.axhline(1, color='k', lw=0.4, ls=(0, (1, 2))); ax.set_yscale('log'); ax.set_ylim(0.05, 12)
    ax.set_yticks([0.1, 0.3, 1, 3, 10]); ax.set_yticklabels(['0,1', '0,3', '1', '3', '10']); ax.minorticks_off()
    ax.set_xticks([0, 1, 2, 3, 5, 6, 7, 8.6, 9.6, 10.6]); ax.set_xticklabels(['S', 'A', 'I', 'T', '2', '5', '10', '2', '5', '10'], fontsize=8)
    ax.set_ylabel('spreiing, isolerte mot tette berg')
    for xm, t in [(1.5, 'modell'), (6, 'silhuett'), (9.6, 'kjøl, stamn')]: ax.text(xm, 0.03, t, ha='center', va='top', fontsize=8)
    bokstav(ax, 'b', 'Isolerte berg i modell og data', x=-0.2, y=1.06)
    # kart: isolerte og tette berg (5 km)
    from l_data import inv, nsh, sla, slo, D
    ok = np.nonzero(nsh >= 2)[0]; nb = (D <= 5).sum(1); q = np.quantile(nb[ok], [1 / 3, 2 / 3])
    g3 = gs.GridSpecFromSubplotSpec(1, 2, g[1, :], width_ratios=[1, 1.35], wspace=0.08)
    ax = fig.add_subplot(g3[0]); ext = (10.95, 58.30, 11.95, 59.12)
    m = Basemap(projection='lcc', lat_1=56, lat_2=60, lat_0=(ext[1] + ext[3]) / 2, lon_0=(ext[0] + ext[2]) / 2, llcrnrlon=ext[0], llcrnrlat=ext[1], urcrnrlon=ext[2], urcrnrlat=ext[3], resolution='h', ax=ax)
    m.drawcoastlines(linewidth=0.4, color='k'); m.drawcountries(linewidth=0.3, color='k', linestyle=(0, (1, 2)))
    for k in ok:
        X, Y = m(slo[k], sla[k]); sz = 4 + 2.2 * np.sqrt(nsh[k])
        if nb[k] <= q[0]: ax.plot(X, Y, 'o', ms=sz * 0.5, mfc='w', mec='k', mew=0.6, zorder=3)
        elif nb[k] > q[1]: ax.plot(X, Y, 'o', ms=sz * 0.5, mfc='k', mec='k', mew=0.3, zorder=3)
        else: ax.plot(X, Y, 'o', ms=1.2, color='k', zorder=3)
    X0, Y0 = m(11.02, 58.36); X1, _ = m(11.02 + 10 / (111.32 * np.cos(np.radians(58.36))), 58.36)
    ax.plot([X0, X1], [Y0, Y0], color='k', lw=1.0, solid_capstyle='butt'); ax.text((X0 + X1) / 2, Y0 + 1200, '10 km', ha='center', va='bottom', fontsize=7.5)
    for i, (lab, kw) in enumerate([('isolerte', dict(mfc='w', mec='k', mew=0.6)), ('tette', dict(mfc='k', mec='k', mew=0.3))]):
        ax.plot([], [], 'o', ms=5, label=lab, **kw)
    ax.legend(loc='upper right', fontsize=8, frameon=True, framealpha=1, edgecolor='w')
    bokstav(ax, 'c', 'Isolerte og tette berg', x=0.0, y=1.02)
    from l_data import X
    iso = np.isin(inv, ok[nb[ok] <= q[0]]); tett = np.isin(inv, ok[nb[ok] > q[1]])
    ax = fig.add_subplot(g3[1]); skipspar(ax, [(X[iso], (0, (3, 2)), f'isolerte, {tal(iso.sum())} skip'), (X[tett], '-', f'tette, {tal(tett.sum())} skip')])
    ax.legend(loc='upper center', ncol=1, fontsize=8, bbox_to_anchor=(0.5, 0.02), handlelength=3)
    bokstav(ax, 'd', 'Medianskipet i kvar gruppe', x=0.0, y=0.92)
    lagre(fig, 'l3-blokka')

# ---------------- L4 kaotisk start ----------------
def l4():
    Pi = R['picasso']; AV = DR['aust_vest']; fig = plt.figure(figsize=(TW, 7.0))
    g = gs.GridSpec(3, 4, height_ratios=[1.05, 0.95, 1.05], hspace=0.62, wspace=0.12, left=0.14, right=0.98, top=0.95, bottom=0.07)
    KE = np.linspace(-0.10, 0.25, 8); RE = np.linspace(0, 0.5, 8)
    for j, l in enumerate(LAERER):
        ax = fig.add_subplot(g[0, j])
        for v in KE: ax.axvline(v, color='k', lw=0.2)
        for v in RE: ax.axhline(v, color='k', lw=0.2)
        E = Pi[l]['ende']; ax.plot(E[:, 0], E[:, 1], ls='none', ms=3.2, mew=0.5, color='k', **MK[l])
        ax.plot(*AV['vest'], 'k+', ms=9, mew=1.0); ax.plot(*AV['aust'], 'kx', ms=6, mew=1.0)
        if l == 'to former': ax.plot(*G, marker='*', ms=7, mfc='w', mec='k', mew=0.6, ls='none')
        ax.set_xlim(-0.10, 0.25); ax.set_ylim(0, 0.5); ax.set_aspect(0.7); ax.set_title(NAMN[l], fontsize=10)
        ax.set_xticks([-0.1, 0, 0.1, 0.2]); ax.set_yticks([0, 0.25, 0.5]); komma(ax)
        if j: ax.set_yticklabels([])
        else: ax.set_ylabel('stamnreising')
        ax.set_xlabel('kjølboge', fontsize=8.5)
    fig.axes[0].text(-0.1, 1.27, 'a', transform=fig.axes[0].transAxes, fontsize=12, fontweight='bold', ha='left', va='bottom')
    fig.axes[0].text(0.05, 1.27, 'Kvar 24 kystar endar frå kaos (+ vest og × aust i atlaset)', transform=fig.axes[0].transAxes, fontsize=11, ha='left', va='bottom')
    ax = fig.add_subplot(g[1, :]); rng = np.random.default_rng(3)
    for k, l in enumerate(LAERER):
        d = Pi[l]['d']; ax.plot(d, k + rng.uniform(-0.28, 0.28, len(d)), 'k.', ms=1.6)
        ax.plot(np.median(d), k, '|', color='k', ms=13, mew=1.4)
    for v in AV['ki']: ax.axvline(v, color='k', lw=0.5, ls=(0, (1, 1.5)))
    ax.axvline(AV['d'], color='k', lw=1.4); ax.text(AV['d'] * 1.06, -0.45, 'aust mot vest i atlaset', ha='left', va='center', fontsize=8)
    ax.set_xscale('log'); ax.set_xlim(0.002, 0.5); ax.set_ylim(-0.75, 3.5); ax.set_yticks(range(4)); ax.set_yticklabels([NAMN[l] for l in LAERER]); ax.invert_yaxis()
    ax.set_xticks([0.003, 0.01, 0.03, 0.1, 0.3]); ax.set_xticklabels(['0,003', '0,01', '0,03', '0,1', '0,3']); ax.minorticks_off()
    ax.set_xlabel('avstand mellom snitta på to kystar utan kontakt (del av formromet)')
    bokstav(ax, 'b', 'To kystar utan kontakt, 276 par i modellen', x=-0.13, y=1.06)
    # c: middelskipa aust og vest
    from l_data import X, lo
    W, Eh = lo < 12, lo > 16; ax = fig.add_subplot(g[2, :])
    skipspar(ax, [(X[W], '-', f'vest, {tal(AV["n_vest"])} skip'), (X[Eh], (0, (3, 2)), f'aust, {tal(AV["n_aust"])} skip')])
    ax.legend(loc='lower center', ncol=2, fontsize=8, bbox_to_anchor=(0.5, -0.18), handlelength=3)
    bokstav(ax, 'c', f'Middelskipa i vest og aust, {nk(AV["avstand_km"] / 10, 0)} mil frå kvarandre', x=-0.0, y=1.0)
    lagre(fig, 'l4-picasso')

if __name__ == '__main__':
    import sys
    for f in (sys.argv[1:] or ['l1', 'l2', 'l3', 'l4']): globals()[f](); print(f, 'ok', flush=True)
