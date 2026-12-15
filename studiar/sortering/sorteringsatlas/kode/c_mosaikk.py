"""Plate C: 1 200 køyr. Kvart køyr som eit lite type-kymogram, sortert etter klumping."""
from felles import *
D = last_dump(50)
TH, TW, G = 50, 50, 6
KOL, RAD = 20, 5
fig = side('C')
overskrift(fig, 0.93, '300 av 1 200 køyr', 'kvart felt er eitt køyr: typane langs rekkja, tida nedover')
for k, (key, o) in enumerate(D.items()):
    alle = sorted(o['runs'], key=lambda r: r['ex']); runs = alle[2::4]
    C = np.zeros((RAD * (TH + G) - G, KOL * (TW + G) - G), np.float32)
    for n, r in enumerate(runs):
        L = r['L'].astype(np.float32); T = len(L)
        idx = np.minimum((np.arange(TH) / TH * T).astype(int), T - 1)
        th = L[idx]
        rr, cc = divmod(n, KOL)
        C[rr * (TH + G):rr * (TH + G) + TH, cc * (TW + G):cc * (TW + G) + TW] = th * 0.92 + 0.0
    # ramme: lys grå bakgrunn for kvart felt slik at kvite typar syner
    F = np.zeros_like(C)
    for n in range(len(runs)):
        rr, cc = divmod(n, KOL)
        F[rr * (TH + G):rr * (TH + G) + TH, cc * (TW + G):cc * (TW + G) + TW] = 1
    img = np.where(F > 0, 1 - C, 1.0)
    # tynn ramme
    y0 = 0.68 - k * 0.212
    ax = fig.add_axes([0.075, y0, 0.85, 0.85 * C.shape[0] / C.shape[1] * SIDE[0] / SIDE[1]])
    ax.imshow(img, cmap='gray', vmin=0, vmax=1, interpolation='antialiased')
    for n in range(len(runs)):
        rr, cc = divmod(n, KOL)
        ax.add_patch(plt.Rectangle((cc * (TW + G) - 0.5, rr * (TH + G) - 0.5), TW, TH, fill=False, lw=0.25, ec='0.45'))
    ax.axis('off')
    ex = np.array([r['ex'] for r in alle]) * 100
    ax.text(0, 1.03, NAMN[key], transform=ax.transAxes, ha='left', va='bottom', fontsize=11, fontweight='bold')
    ax.text(1, 1.03, f'snitt {nk(ex.mean())} poeng, frå {nk(ex.min())} til {nk(ex.max())}', transform=ax.transAxes, ha='right', va='bottom', fontsize=8, style='italic')
    if k == 0:
        ax.annotate('minst klumping', (0, 1.16), xycoords='axes fraction', fontsize=8, style='italic', va='bottom')
        ax.annotate('', (0.3, 1.175), (0.125, 1.175), xycoords='axes fraction', arrowprops=dict(arrowstyle='->', lw=0.5))
        ax.annotate('mest', (0.31, 1.16), xycoords='axes fraction', fontsize=8, style='italic', va='bottom')
brodtekst(fig, 0.2, 'Kvar regel set sitt eige merke. Med berre ulik etikett kryssar typane kvarandre i tette rutemønster utan band. Hjå boble og utval står loddrette band, avbrotne av lange hopp der ei utvalcelle byter plass med ei langt unna. Hjå boble og innsetjing skjer skrå frontar gjennom rekkja, éin for kvar celle som vert sett inn. Kvart felt er éi rekkje med 50 celler og tida pressa saman til same høgd; kvar fjerde av dei 400 per blanding er vist, frå minst til mest klumping, rad for rad.')
fig.savefig(FIG / 'c_mosaikk.pdf'); fig.savefig(FIG / 'c_mosaikk.png', dpi=300); plt.close(fig)
