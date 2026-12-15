"""Plate L: Designarane (6.3). Teiknar etter l_mal.py (l_designarar.csv)."""
import json, re, numpy as np
from felles import *
exec(open('l_mal.py').read().split("rng = np.random.default_rng(SEED)")[0])   # same nøkkel, d, dkv
dkv = d.dk.values
R = pd.read_csv(UT / 'l_designarar.csv').sort_values('forhold').reset_index(drop=True)
res = json.load(open(FIG / 'l_resultat.json'))
SPES = {'Wright, Frank Lloyd': 'Frank Lloyd Wright', 'Mackintosh, Charles Rennie': 'C. R. Mackintosh', 'Thomas Chippendale Senior': 'Thomas Chippendale'}
def visnamn(s):
    if s in SPES: return SPES[s]
    s = re.sub(r'\(.*?\)', '', s); s = re.sub(r'\s+', ' ', s).strip()
    if ',' in s:
        e, f = [x.strip() for x in s.split(',', 1)]
        s = f'{f.split()[0]} {e}' if f else e
    return s.replace(' Senior', ' d.e.')
fig = side('Stolatlas II', 'L')
overskrift(fig, 0.93, 'Designarane', f'{len(R)} designarar: er stolane til éin hand likare enn stilen og tida dei høyrer til?')
top, bot = 0.85, 0.235
rh = (top - bot) / len(R)
axs = fig.add_axes([0.30, bot, 0.44, top - bot])
NMAX = 15
Wc = 3000; Hc = int(Wc * (top - bot) * SIDE[1] / (0.44 * SIDE[0]))
L = lerret(Wc, Hc); ch = Hc / len(R); cw = Wc / NMAX
for r, row in R.iterrows():
    ix = np.where(dkv == row.dk)[0]; ix = ix[np.argsort(aar[ix])]
    for j, i in enumerate(ix[:NMAX]):
        rr = d.iloc[i]; m = snu(sil(rr.id), rr.cx)
        h = ch * 0.84; w = m.shape[1] * h / m.shape[0]
        if w > cw * 0.92: h *= cw * 0.92 / w
        lim(L, m, (j + 0.5) * cw, (r + 0.92) * ch, h)
    a0, a1 = int(row.aar_fraa), int(row.aar_til)
    fig.text(0.075, top - (r + 0.5) * rh, visnamn(row.namn), fontsize=7.3, va='center', style='italic')
    fig.text(0.293, top - (r + 0.5) * rh, f'{a0}–{a1 % 100:02d}' if a0 // 100 == a1 // 100 else f'{a0}–{a1}', fontsize=6.0, va='center', ha='right', family=MONO)
vis(axs, L); axs.axis('off')
bokstav(axs, 'a', 'stolane deira, eldst til venstre', y=1.005)
axr = fig.add_axes([0.765, bot, 0.16, top - bot])
y = np.arange(len(R))
axr.axvline(1, color='k', lw=0.5); axr.axvline(0.85, color='k', lw=0.5, ls=(0, (2, 2)))
for r, row in R.iterrows():
    axr.plot([row.forhold, 1], [r, r], color='k', lw=0.4)
    axr.plot(row.forhold, r, 'o', ms=3.6, mfc='k' if row.p_lag < 0.05 else 'w', mec='k', mew=0.6)
axr.set_ylim(len(R) - 0.5, -0.5); axr.set_yticks([]); axr.spines['left'].set_visible(False)
axr.set_xlim(0.55, 1.25); axr.set_xticks([0.6, 0.85, 1.0, 1.2]); axr.set_xticklabels(['0,6', '0,85', '1', '1,2'], fontsize=7)
axr.set_xlabel('spreiing / samanlikning', fontsize=8)
bokstav(axr, 'b', '', y=1.005)
brodtekst(fig, 0.075, 0.165,
    f'Etter 6.3 har ein stil inga kraft utanom agentane som ber han. Føreseiinga var difor at stolane til éin designar ligg tettare enn like mange stolar '
    f'av andre i same stilgruppe, ±20 år og same museum: median forhold ≤ 0,85, og under 1 for minst 75 % av designarane. Par frå same år (same sett) '
    f'er tekne ut. Ho slo så vidt feil: {nk(100 * res["del_under_1"], 0)} % ligg under 1, men medianen er {nk(res["median_forhold"])}. '
    f'Svart prikk: tettare enn 95 % av 500 samanlikningar.\n\n'
    f'Handa held forma litt saman, men ikkje mykje. Dei fire som spreier seg mest, Wright, Dresser, Aalto og Le Corbusier, er alle rekna som nyskaparar; '
    f'Wright spreier seg meir enn 99,8 % av samanlikningane. Ein tolking: den som flyttar svermen, leitar vidare enn stilen han kjem til å stå for.', breidd=118, size=8.3)
lagre(fig, 'l_designarar')
