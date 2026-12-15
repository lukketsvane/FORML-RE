"""Plate G: Éin rekneskap for alle storleikar (prøve 5). Les rest5.json, frosen5.json, koyr5_200.json frå LED."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path('/home/claude/labtest')))
from felles import *
from modell5 import rad
U = json.load(open(LED / 'rest5.json')); F = json.load(open(LED / 'frosen5.json')); c0 = np.array(F['koeff']); form = F['vald']
ALLE = [30, 50, 80, 120, 200]
fig = side('G')
overskrift(fig, 0.93, 'Éin rekneskap for alle storleikar', 'prøve 5: modellen vald på kalibreringa åleine og frosen før 200 celler')
# a: rest mot storleik
ax = fig.add_axes([0.11, 0.555, 0.815, 0.27])
ax.axhline(0, color='0.55', lw=0.5, zorder=0)
ax.axvspan(np.log(160), np.log(250), color='0.93', lw=0, zorder=0)
ax.text(np.log(200), 2.55, 'aldri køyrd før', fontsize=7.5, style='italic', ha='center', va='bottom')
for k, mk, dx, nm in [('b+s (Levin)', 'D', -0.035, 'boble + utval'), ('b+i (Levin)', 'v', 0.035, 'boble + innsetjing')]:
    d = U['lev'][k]; xs = np.log(ALLE) + dx; ys = [d[str(N)]['rest'] for N in ALLE]
    for x, N in zip(xs, ALLE):
        r = d[str(N)]; ny = N == 200
        ax.plot([x, x], [r['lo'], r['hi']], color='k', lw=1.2 if ny else 0.6, solid_capstyle='butt', zorder=2)
        ax.scatter(x, r['rest'], marker=mk, s=40 if ny else 22, facecolor='k' if ny else 'white', edgecolor='k', lw=0.8, zorder=3)
    s = d['stigning']['s']; b0 = np.mean(ys) - s * np.mean(np.log(np.array(ALLE) / 50))
    xl = np.linspace(np.log(27), np.log(225), 50); ax.plot(xl + dx, b0 + s * (xl - np.log(50)), color='k', lw=0.6, ls=(0, (4, 2)) if mk == 'D' else (0, (1, 1.5)), zorder=1)
    r = d['200']; ax.annotate(f"{nm}\n{'+' if r['rest'] > 0 else ''}{nk(r['rest'], 2)} [{nk(r['lo'], 2)}, {nk(r['hi'], 2)}]", (np.log(200) + dx, r['rest']),
        xytext=(14, -18 if mk == 'D' else 10), textcoords='offset points', fontsize=7.5, va='center', ha='left', style='italic',
        arrowprops=dict(arrowstyle='-', lw=0.4, color='k'))
ax.set_xlim(np.log(26), np.log(330)); ax.set_ylim(-2.6, 2.9)
ax.set_xticks(np.log(ALLE)); ax.set_xticklabels([str(n) for n in ALLE]); ax.set_xlabel('celler i rekkja (logaritmisk)')
ax.set_yticks([-2, -1, 0, 1, 2]); komma(ax); ax.set_ylabel('rest, poeng')
bokstav(ax, 'a', 'rest for Levin-blandingane med den frosne modellen; stipla = stigning mot ln N', y=1.03)
for x, mk, t in [(0.14, 'D', 'utval'), (0.25, 'v', 'innsetjing')]:
    ax.scatter([x], [0.93], marker=mk, s=16, facecolor='white', edgecolor='k', lw=0.7, transform=ax.transAxes); ax.text(x + 0.015, 0.93, t, va='center', fontsize=8, transform=ax.transAxes)
ax.text(0.39, 0.93, 'opne: sette storleikar · svarte: prøva', va='center', fontsize=8, style='italic', transform=ax.transAxes)
# b: kalibreringssjekk ved 200
d200 = json.load(open(LED / 'koyr5_200.json'))['conds']
axb = fig.add_axes([0.11, 0.215, 0.36, 0.36 * SIDE[0] / SIDE[1]])
axb.plot([-1, 10], [-1, 10], color='k', lw=0.5)
FAM = lambda nm: 'o' if nm.startswith('b+b') else ('s' if nm.startswith('b+g') else '^')
for c in d200:
    m = np.array(c['rs']).mean(0); p = float(np.dot(rad(m, 200, form), c0)) * 100; e = m[0] * 100
    if c['fam']: axb.scatter(p, e, marker=FAM(c['name']), s=14, facecolor='white', edgecolor='k', lw=0.5, zorder=2)
    else:
        mk = 'D' if 'b+s' in c['name'] else 'v'
        axb.plot([p, p], [p, e], color='k', lw=1.1, zorder=3); axb.scatter(p, e, marker=mk, s=30, color='k', zorder=4)
axb.set_xlim(-0.8, 9.3); axb.set_ylim(-0.8, 9.3); axb.set_aspect('equal'); axb.set_xticks([0, 2, 4, 6, 8]); axb.set_yticks([0, 2, 4, 6, 8])
axb.set_xlabel('spådd, poeng'); axb.set_ylabel('målt, poeng')
axb.text(0.04, 0.96, '200 celler', transform=axb.transAxes, fontsize=9.5, fontweight='bold', va='top')
axb.text(0.04, 0.88, 'opne: 19 kalibreringsvilkår\nsvarte: Levin', transform=axb.transAxes, fontsize=7, style='italic', va='top', linespacing=1.3)
bokstav(axb, 'b', 'kalibreringa ber over, Levin ikkje', y=1.03)
# c: modellvalet
axc = fig.add_axes([0.62, 0.215, 0.305, 0.36 * SIDE[0] / SIDE[1]])
cv = F['cv_rmse_poeng']; rader = [('F1', cv['F1']), ('F2', cv['F2']), ('F3', cv['F3']), ('F4', cv['F4'])]
yy = [5, 4, 3, 2]
for y, (f, v) in zip(yy, rader):
    axc.barh(y, v, height=0.55, facecolor='k' if f == form else 'white', edgecolor='k', lw=0.6)
    axc.text(v + 0.03, y, nk(v, 2), fontsize=7, family=MONO, va='center')
best = min(cv.values()); axc.axvspan(best, best + 0.05, ymin=0.25, ymax=0.97, color='0.85', lw=0, zorder=0)
axc.barh(0.6, U['rmse200'], height=0.55, facecolor='k', edgecolor='k', lw=0.6)
axc.plot([U['grense']] * 2, [0.15, 1.05], color='k', lw=1.2); axc.text(U['grense'], 1.2, 'grense', fontsize=7, style='italic', ha='center', va='bottom')
axc.text(U['rmse200'] - 0.03, 0.6, nk(U['rmse200'], 2), fontsize=7, family=MONO, va='center', ha='right', color='white')
axc.set_yticks(yy + [0.6]); axc.set_yticklabels(['F1  6 ledd', 'F2  10', 'F3  8', 'F4  12', 'F3 ved 200'], fontsize=7.5)
axc.set_xlim(0, 1.5); axc.set_ylim(-0.2, 5.6); axc.set_xticks([0, 0.5, 1, 1.5]); komma(axc, 'x', 1); axc.set_xlabel('RMSE, poeng')
axc.tick_params(axis='y', length=0)
bokstav(axc, 'c', 'regelen vel, ikkje eg', y=1.03)
r = U['lev']
brodtekst(fig, 0.135, f"Kalibreringa ber over til 200 celler: modellen bommar med {nk(U['rmse200'], 1)} poeng i snitt, under grensa på {nk(U['grense'], 1)}. Levin-blandingane gjer det ikkje. Utval klumpar seg {nk(-r['b+s (Levin)']['200']['rest'], 1)} poeng mindre enn betalarane spår, innsetjing {nk(-r['b+i (Levin)']['200']['rest'], 1)}, og for innsetjing ligg kvart av dei fire måla innanfor det kalibreringa spenner over. Ein rekneskap som ber over storleik for kalibreringa, ber altså ikkje over for algotypane: om lag eitt poeng mindre for utval og tre kvart poeng for innsetjing for kvar dobling av rekkja. H5 fall.", fs=8.8)
lagre(fig, 'g_storleik')
