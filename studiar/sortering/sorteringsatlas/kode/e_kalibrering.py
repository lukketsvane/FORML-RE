"""Plate E: Kalibreringa. Målt mot spådd klumping for 19 vilkår utan algotypar, og der Levin-blandingane hamnar."""
from felles import *
NS = [30, 50, 80, 120]
J = {n: json.load(open(LED / f'minne_{n}.json')) for n in NS}
FAM = lambda nm: 'o' if nm.startswith('b+b') else ('s' if nm.startswith('b+g') else '^')
fig = side('E')
overskrift(fig, 0.93, 'Kalibreringa', 'målt mot spådd klumping, prøve 4, 400 køyr per punkt')
pos = [(0.075, 0.565), (0.525, 0.565), (0.075, 0.245), (0.525, 0.245)]
for (x0, y0), n in zip(pos, NS):
    ax = fig.add_axes([x0, y0, 0.40, 0.40 * SIDE[0] / SIDE[1]])
    ax.plot([-1, 9], [-1, 9], color='k', lw=0.5)
    for f in J[n]['fam']:
        ax.scatter(f['fit'] * 100, f['E'] * 100, marker=FAM(f['name']), s=16, facecolor='white', edgecolor='k', lw=0.5, zorder=2)
    for i, (l, mk, nm) in enumerate([(J[n]['lev'][0], 'D', 'utval'), (J[n]['lev'][1], 'v', 'innsetjing')]):
        p, e = l['pred'] * 100, l['E'] * 100
        ax.plot([p, p], [p, e], color='k', lw=1.2, zorder=3)
        ax.scatter(p, e, marker=mk, s=34, color='k', zorder=4)
        yk = 0.15 - 0.085 * i
        ax.scatter([0.60], [yk], marker=mk, s=22, color='k', transform=ax.transAxes, clip_on=False)
        ax.text(0.64, yk, nm, transform=ax.transAxes, fontsize=8, style='italic', va='center')
        ax.text(0.99, yk, ('+' if l['rest'] > 0 else '') + nk(l['rest'] * 100), transform=ax.transAxes, fontsize=7.5, family=MONO, va='center', ha='right')
    ax.text(0.99, 0.235, 'rest', transform=ax.transAxes, fontsize=7.5, style='italic', va='center', ha='right')
    ax.set_xlim(-0.8, 8.8); ax.set_ylim(-0.8, 8.8); ax.set_aspect('equal')
    ax.set_xticks([0, 2, 4, 6, 8]); ax.set_yticks([0, 2, 4, 6, 8])
    ax.text(0.03, 0.97, f'{n} celler', transform=ax.transAxes, fontsize=11, fontweight='bold', va='top')
    if n == 120: ax.text(0.03, 0.89, 'aldri køyrd før', transform=ax.transAxes, fontsize=8, style='italic', va='top')
    if y0 < 0.3: ax.set_xlabel('spådd av betalarane, poeng')
    if x0 < 0.3: ax.set_ylabel('målt, poeng')
axl = fig.add_axes([0.075, 0.172, 0.85, 0.014]); axl.axis('off'); axl.set_xlim(0, 1); axl.set_ylim(0, 1)
for x, mk, fc, t in [(0.0, 'o', 'white', 'fart og forseinking'), (0.2, 's', 'white', 'port'), (0.31, '^', 'white', 'minneport'), (0.47, 'D', 'k', 'boble + utval'), (0.65, 'v', 'k', 'boble + innsetjing')]:
    axl.scatter([x + 0.008], [0.5], marker=mk, s=22 if fc == 'k' else 14, facecolor=fc, edgecolor='k', lw=0.5)
    axl.text(x + 0.025, 0.5, t, va='center', fontsize=8)
brodtekst(fig, 0.15, 'Opne merke: dei 19 vilkåra betalarane er kalibrerte på, alle utan algotypar. Svart: Levin-blandingane, spådde frå den same kalibreringa; streken er resten, talet i hjørnet er han i poeng. Ved 30 celler ligg utval over lina, ved 120 ligg båe under.', fs=8.8)
lagre(fig, 'e_kalibrering')
