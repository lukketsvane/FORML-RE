"""Plate F: Resten. Rest med 95 %-intervall for prøve 1–4 og alle storleikar, og morgonen prøvene vart registrerte og køyrde.
Tal frå RESULTAT.md (bootstrap 4000); tider frå filstempla (UTC + 1, Oslo)."""
from felles import *
# rest [lo, hi] i prosentpoeng: R[prøve][blanding] = {N: (rest, lo, hi)}
R = {1: {'s': {30: (2.70, 1.95, 3.46), 50: (1.28, 0.64, 1.89), 80: (-2.36, -3.30, -1.45)},
         'i': {30: (0.73, -0.47, 1.88), 50: (1.93, 1.13, 2.70), 80: (2.90, 2.30, 3.51)}},
     2: {'s': {30: (1.28, 0.60, 2.00), 50: (0.37, -0.20, 0.95), 80: (-0.14, -0.69, 0.39)},
         'i': {30: (1.76, 0.86, 2.63), 50: (2.46, 1.71, 3.19), 80: (1.31, 0.69, 1.91)}},
     3: {'s': {30: (1.07, 0.39, 1.77), 50: (0.68, 0.07, 1.29), 80: (0.05, -0.51, 0.60)},
         'i': {30: (0.11, -0.83, 1.07), 50: (-0.37, -1.16, 0.37), 80: (-0.48, -1.20, 0.21)}},
     4: {'s': {30: (1.90, 0.91, 2.90), 50: (0.09, -0.86, 1.06), 80: (-0.07, -0.92, 0.76), 120: (-1.35, -2.10, -0.53)},
         'i': {30: (0.51, -0.42, 1.45), 50: (-0.68, -1.49, 0.12), 80: (-0.78, -1.49, -0.08), 120: (-1.05, -1.68, -0.42)}}}
KOL = {1: 'rørsle', 2: '+ tidspunkt', 3: '+ lyskjegle', 4: '+ minne'}
RAD = {'s': 'boble + utval', 'i': 'boble + innsetjing'}
XN = {30: 0, 50: 1, 80: 2, 120: 3}
fig = side('F')
overskrift(fig, 0.93, 'Resten', 'det ingen betalar står for, etter kvar prøve, med 95 %-intervall')
bw, bh, gx = 0.188, 0.155, 0.0107
for r, m in enumerate('si'):
    for k in range(1, 5):
        x0 = 0.115 + (k - 1) * (bw + gx); y0 = 0.675 - r * (bh + 0.03)
        ax = fig.add_axes([x0, y0, bw, bh])
        ax.axhline(0, color='0.55', lw=0.5, zorder=0)
        d = R[k][m]; ns = sorted(d)
        xs = [XN[n] for n in ns]; ys = [d[n][0] for n in ns]
        ax.plot(xs, ys, color='k', lw=0.6, zorder=1)
        ut = 0
        for n in ns:
            v, lo, hi = d[n]; x = XN[n]; ex = lo > 0 or hi < 0; ut += ex
            ax.plot([x, x], [lo, hi], color='k', lw=1.1 if ex else 0.6, solid_capstyle='butt', zorder=2)
            if n == 120: ax.scatter(x, v, marker='D', s=20, facecolor='white', edgecolor='k', lw=0.8, zorder=3)
            else: ax.scatter(x, v, marker='o', s=16, facecolor='k' if ex else 'white', edgecolor='k', lw=0.7, zorder=3)
        ax.set_xlim(-0.5, 3.5); ax.set_ylim(-3.6, 3.8)
        ax.set_xticks([0, 1, 2, 3]); ax.set_xticklabels(['30', '50', '80', '120'] if r == 1 else [])
        ax.set_yticks([-3, -2, -1, 0, 1, 2, 3])
        if k == 1: komma(ax, 'y'); ax.set_ylabel('rest, poeng', fontsize=8)
        else: ax.set_yticklabels([])
        ax.text(0.97, 0.04, f'{ut} av {len(ns)}', transform=ax.transAxes, fontsize=7, family=MONO, ha='right', va='bottom')
        if r == 0: ax.text(0.0, 1.06, f'{k}', transform=ax.transAxes, fontsize=11, fontweight='bold', va='bottom'); ax.text(0.12, 1.06, KOL[k], transform=ax.transAxes, fontsize=9, style='italic', va='bottom')
        if k == 4: ax.text(1.04, 0.5, RAD[m], transform=ax.transAxes, rotation=270, fontsize=8.5, style='italic', va='center', ha='left')
        if r == 1 and k == 1: ax.set_xlabel('celler', fontsize=8, labelpad=2)
fig.text(0.075, 0.675 + bh + 0.155 * 0.06 + 0.001, 'a', fontsize=11, fontweight='bold', va='bottom')
# forklaring
axl = fig.add_axes([0.115, 0.418, 0.8, 0.014]); axl.axis('off'); axl.set_xlim(0, 1); axl.set_ylim(0, 1)
axl.scatter([0.008], [0.5], marker='o', s=14, facecolor='k', edgecolor='k', lw=0.7); axl.text(0.025, 0.5, 'intervallet utelukkar null', va='center', fontsize=8)
axl.scatter([0.30], [0.5], marker='o', s=14, facecolor='white', edgecolor='k', lw=0.7); axl.text(0.317, 0.5, 'gjer det ikkje', va='center', fontsize=8)
axl.scatter([0.47], [0.5], marker='D', s=16, facecolor='white', edgecolor='k', lw=0.8); axl.text(0.487, 0.5, '120 celler, ny storleik', va='center', fontsize=8)
axl.text(0.75, 0.5, 'n av m', va='center', fontsize=7.5, family=MONO); axl.text(0.835, 0.5, 'utelukkar null', va='center', fontsize=8)
# b: tidslina, Oslo-tid (UTC + 1)
def mn(hms):
    h, m, s = map(int, hms.split(':')); return h * 60 + m + s / 60
axt = fig.add_axes([0.075, 0.235, 0.85, 0.15]); axt.set_xlim(mn('05:36:00'), mn('06:36:00')); axt.set_ylim(-1.2, 1.6)
for s in ['left', 'top', 'right']: axt.spines[s].set_visible(False)
axt.spines['bottom'].set_position(('data', 0)); axt.set_yticks([])
tk = [mn(f'{h:02d}:{m:02d}:00') for h, m in [(5, 45), (6, 0), (6, 15)]]
axt.set_xticks(tk); axt.set_xticklabels(['05.45', '06.00', '06.15'], fontsize=7.5)
axt.tick_params(axis='x', pad=3)
REG = [('05:52:13', 'prøve 2 registrert', 1.25, None), ('05:53:57', 'prøve 3 registrert', 0.75, None), ('06:29:21', 'prøve 4 registrert', 1.25, '45d9ced0…')]
KOY = [('05:41:04', '05:41:11', 'prøve 1 køyrd', 0.75, 'ikkje registrert'), ('05:53:16', '05:53:23', 'prøve 2 køyrd', -0.55, 'H2 fall'),
       ('05:54:25', '05:54:44', 'prøve 3 køyrd', -1.0, 'H3 fall'), ('06:30:16', '06:31:28', 'prøve 4 køyrd', -0.55, 'H4 fall')]
for t, lab, y, h in REG:
    x = mn(t); axt.plot([x, x], [0, y - 0.1], color='k', lw=0.4)
    axt.scatter(x, 0, marker='o', s=22, facecolor='white', edgecolor='k', lw=0.8, zorder=3)
    hoyre = lab.startswith('prøve 3'); xx = x + 0.3 if hoyre else x - 0.3; ha = 'left' if hoyre else 'right'
    axt.text(xx, y, lab, fontsize=7.5, style='italic', ha=ha, va='center')
    axt.text(xx, y - 0.27, t.replace(':', '.'), fontsize=6.5, family=MONO, ha=ha, va='center')
    if h: axt.text(xx, y - 0.52, f'sha256 {h}', fontsize=6.5, family=MONO, ha=ha, va='center')
for t0, t1, lab, y, utf in KOY:
    a, b = mn(t0), mn(t1); xm = (a + b) / 2
    axt.add_patch(plt.Rectangle((a, -0.09), max(b - a, 0.25), 0.18, facecolor='k', edgecolor='k', lw=0, zorder=3))
    axt.plot([xm, xm], [0, y + (0.12 if y < 0 else -0.1)], color='k', lw=0.4)
    ha = 'left' if lab[6] in '13' else 'right'; xx = xm + 0.3 if ha == 'left' else xm - 0.3
    axt.text(xx, y, lab, fontsize=7.5, style='italic', ha=ha, va='center')
    axt.text(xx, y - 0.27, utf, fontsize=7, ha=ha, va='center', fontweight='bold' if 'fall' in utf else 'normal')
axt.text(mn('06:12:00'), -0.55, '35 minutt: målet for minnet\nog ein ny kalibreringsfamilie\nvart skrivne', fontsize=7, style='italic', ha='center', va='top', color='0.35')
axt.scatter([mn('06:05:30')], [1.25], marker='o', s=18, facecolor='white', edgecolor='k', lw=0.8); axt.text(mn('06:06:30'), 1.25, 'registrert', fontsize=7.5, va='center')
axt.add_patch(plt.Rectangle((mn('06:05:00'), 0.66), 1.0, 0.18, facecolor='k', lw=0)); axt.text(mn('06:06:30'), 0.75, 'køyrd', fontsize=7.5, va='center')
bokstav(axt, 'b', 'morgonen 5. desember, Oslo-tid', y=1.0)
brodtekst(fig, 0.175, 'Kvar betalar tok ein bit av resten, men ikkje den same biten ved kvar storleik. Etter fire prøver søkk resten med storleiken i båe blandingane: over null ved 30 celler, under null ved 120. Ein stabil, positiv rest hadde vore ingression. Ein rest som skiftar forteikn med storleiken, er ein rekneskap som manglar eit ledd. Kvar kodefil er yngre enn registreringa si, med 20 til 56 sekund. Berre den fjerde registreringa har ein hash; dei to første har berre tidsstempel i fila.', fs=8.8)
lagre(fig, 'f_rest')
