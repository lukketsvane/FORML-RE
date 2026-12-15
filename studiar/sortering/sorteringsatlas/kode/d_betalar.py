"""Plate D: Kven betaler? Rekneskapen for kvar blanding etter fire betalarar, og kvar blandingane ligg mellom kalibreringane."""
from felles import *
NS = [30, 50, 80, 120]
J = {n: json.load(open(LED / f'minne_{n}.json')) for n in NS}
POST = [('rørsle', dict(facecolor='k')), ('tidspunkt', dict(facecolor='white', hatch='//////')),
        ('lyskjegle', dict(facecolor='0.62')), ('minne', dict(facecolor='white', hatch='....'))]
def bidrag(c, l):
    return {'rørsle': c[1] * l['L'] + c[2] * l['L'] ** 2, 'tidspunkt': c[3] * l['dt'] + c[4] * l['dt'] ** 2,
            'lyskjegle': c[5] * l['dk'], 'minne': c[6] * l['dm'], 'konstant': c[0]}
fig = side('D')
overskrift(fig, 0.93, 'Kven betaler?', 'rekneskapen etter fire førehandsregistrerte betalarar')
ax = fig.add_axes([0.2, 0.47, 0.72, 0.36])
y = 0.6; ticks = []; lab = []; res = {}
for mi, mix in enumerate(['b+s (Levin)', 'b+i (Levin)']):
    ax.text(-1.95, y - 0.72, NAMN[mix], ha='left', va='center', fontsize=10.5, fontweight='bold', bbox=dict(fc='white', ec='none', pad=1.5), zorder=5)
    for n in NS:
        l = next(x for x in J[n]['lev'] if x['name'] == mix); b = bidrag(J[n]['c'], l)
        pos, neg = 0.0, 0.0
        for k, st in POST:
            v = b[k] * 100
            if v >= 0: ax.barh(y, v, left=pos, height=0.62, lw=0.5, edgecolor='k', **{kk: vv for kk, vv in st.items() if kk != 'ec'}); pos += v
            else: ax.barh(y, v, left=neg, height=0.62, lw=0.5, edgecolor='k', **{kk: vv for kk, vv in st.items() if kk != 'ec'}); neg += v
        v = b['konstant'] * 100; ax.barh(y, v, left=neg, height=0.62, color='white', edgecolor='k', lw=0.5); neg += v
        pred = pos + neg; E = l['E'] * 100
        ax.plot([E, E], [y - 0.45, y + 0.45], color='k', lw=1.6)
        ax.annotate('', (E, y + 0.42), (pred, y + 0.42), arrowprops=dict(arrowstyle='-', lw=0.6, ls=(0, (1, 1))))
        ax.text(max(E, pos) + 0.25, y, f'rest {"+" if l["rest"] > 0 else ""}{nk(l["rest"]*100)}', va='center', fontsize=7.5, style='italic')
        ticks.append(y); lab.append(f'{n}'); res[f'{mix} {n}'] = {k: round(v * 100, 2) for k, v in b.items()} | {'E': round(E, 2), 'rest': round(l['rest'] * 100, 2)}
        y += 1
    y += 1.4
ax.set_yticks(ticks); ax.set_yticklabels(lab, family=MONO, fontsize=7)
ax.axvline(0, color='k', lw=0.6); ax.set_xlim(-2, 10.5); ax.set_xlabel('poeng over sjansen')
ax.spines['left'].set_visible(False); ax.tick_params(axis='y', length=0)
ax.set_ylim(y - 1.9, -0.55)
bokstav(ax, 'a', 'kva kvar betalar står for ved 30 til 120 celler; loddrett strek = målt klumping', x=-0.17, y=1.03)
# forklaring
lx = 0.2
for k, st in POST + [('konstant', dict(facecolor='white'))]:
    a2 = fig.add_axes([lx, 0.413, 0.022, 0.012]); a2.axis('off')
    a2.add_patch(plt.Rectangle((0, 0), 1, 1, lw=0.5, edgecolor='k', **{kk: vv for kk, vv in st.items() if kk != 'ec'})); a2.set_xlim(0, 1); a2.set_ylim(0, 1)
    fig.text(lx + 0.028, 0.419, k, fontsize=8, va='center'); lx += 0.14
# b: kvar blandingane ligg mellom kalibreringane
MÅL = [('L', r'rørsle  $|\ln\,$fart$|$'), ('dt', r'tidspunkt  $\Delta\tau$'), ('dk', r'lyskjegle  $\Delta\kappa$'), ('dm', r'minne  $\Delta\mu$')]
FAM = lambda nm: 'o' if nm.startswith('b+b') else ('s' if nm.startswith('b+g') else '^')
for j, (key, tittel) in enumerate(MÅL):
    axb = fig.add_axes([0.075 + j * 0.218, 0.17, 0.19, 0.17])
    for i, n in enumerate(NS):
        for f in J[n]['fam']:
            axb.scatter(f[key], i + (hash(f['name']) % 7 - 3) * 0.05, s=9, marker=FAM(f['name']), facecolor='white', edgecolor='k', lw=0.4, zorder=2)
        for mix, mk in [('b+s (Levin)', 'D'), ('b+i (Levin)', 'v')]:
            l = next(x for x in J[n]['lev'] if x['name'] == mix)
            axb.scatter(l[key], i, s=26, marker=mk, color='k', zorder=3)
        lo = min(f[key] for f in J[n]['fam']); hi = max(f[key] for f in J[n]['fam'])
        axb.plot([lo, hi], [i - 0.3, i - 0.3], color='k', lw=0.4)
    axb.set_yticks(range(4)); axb.set_yticklabels([str(n) for n in NS] if j == 0 else [''] * 4, family=MONO, fontsize=7)
    axb.invert_yaxis(); axb.set_title(tittel, fontsize=8.5, style='italic', loc='left')
    if key == 'L': axb.set_xscale('log'); axb.set_xticks([0.1, 1]); axb.set_xticklabels(['0,1', '1'])
    else: komma(axb, 'x', 1)
    if j == 0: bokstav(axb, 'b', 'kvar Levin-blandingane (svart) ligg mellom kalibreringane (opne); strek = spennet', y=1.2)
axl = fig.add_axes([0.075, 0.118, 0.85, 0.014]); axl.axis('off'); axl.set_xlim(0, 1); axl.set_ylim(0, 1)
for x, mk, fc, t in [(0.0, 'D', 'k', 'boble + utval'), (0.17, 'v', 'k', 'boble + innsetjing'), (0.38, 'o', 'white', 'fart og forseinking'), (0.6, 's', 'white', 'port'), (0.72, '^', 'white', 'minneport')]:
    axl.scatter([x + 0.008], [0.5], marker=mk, s=22 if fc == 'k' else 12, facecolor=fc, edgecolor='k', lw=0.5)
    axl.text(x + 0.025, 0.5, t, va='center', fontsize=8)
brodtekst(fig, 0.105, 'Rørsla ber det meste. Lyskjegla ber 1,5 til 2,8 poeng for innsetjing og nesten ingenting for utval; minnet ber lite. Ved 30 celler står betalarane for for lite, ved 120 for mykje. Minnelasta til utval ligg utanfor det kalibreringa nådde (b, til høgre), så det leddet er ekstrapolert.', fs=8.8)
lagre(fig, 'd_betalar'); json.dump(res, open(FIG / 'd_resultat.json', 'w'), ensure_ascii=False, indent=0)
