"""Plate J: Forfedrane (4.3: all formgjeving er omformgjeving). Slektsliner bakover frå kjende stolar.
Steg: nærmaste stol i formrommet som er 5–80 år eldre og ikkje av same designar. Illustrasjon, ikkje prøve."""
import json, numpy as np
from sklearn.metrics import pairwise_distances
from PIL import Image, ImageDraw, ImageFont
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, X = z['ids'], z['X']
d = META.set_index('id').loc[ids].reset_index(); n = len(d); aar = d.aar.values.astype(float)
pos = {k: i for i, k in enumerate(ids)}
D = pairwise_distances(X)
des = d.designar.fillna('').str.split(',').str[0].str.strip().str.lower().values
IKON = [('O142927', 'Rietveld, raud-blå'), ('O114123', 'Breuer, B32'), ('O121394', 'Aalto, Paimio'), ('O144157', 'Eames, LCW'),
        ('O51416', 'Jacobsen, 3107'), ('O120564', 'Panton'), ('O21623', 'Opsvik, Tripp Trapp'), ('O72604', 'Morrison, Ply-Chair')]
MAKS = 9
liner = []
for oid, namn in IKON:
    c = pos[oid]; line = [c]
    while len(line) <= MAKS:
        t = aar[c]
        ok = (aar <= t - 5) & (aar >= t - 80) & ((des != des[line[0]]) | (des == '') | (des == 'ukjent') | (des == 'unknown'))
        ok[line] = False
        if not ok.any() or t < 1600: break
        c = int(np.where(ok)[0][np.argmin(D[line[-1], ok])]); line.append(c)
    liner.append((namn, line))
nn_med = float(np.median(np.sort(D + np.eye(n) * 1e9, 1)[:, 0]))
steg = [D[l[k], l[k + 1]] / nn_med for _, l in liner for k in range(len(l) - 1)]
res = dict(liner={nm: [dict(id=str(ids[i]), aar=float(aar[i]), namn=str(d.namn[i])) for i in l] for nm, l in liner},
           median_steg_i_nabosteg=float(np.median(steg)), maks_steg=float(np.max(steg)))
json.dump(res, open(FIG / 'j_resultat.json', 'w'), indent=1, ensure_ascii=False)
print({k: [x['aar'] for x in v] for k, v in res['liner'].items()}, res['median_steg_i_nabosteg'])

# ================= plate =================
fig = side('Stolatlas II', 'J')
overskrift(fig, 0.935, 'Forfedrane', 'åtte kjende stolar og kvar dei kjem frå: steg for steg til nærmaste eldre form')
top, rh = 0.885, 0.0885
K = MAKS + 1
for r, (namn, line) in enumerate(liner):
    y0 = top - (r + 1) * rh
    ax = fig.add_axes([0.075, y0, 0.85, rh * 0.72])
    Wc, Hc = 2400, int(2400 * rh * 0.72 * SIDE[1] / (0.85 * SIDE[0]))
    L = lerret(Wc, Hc); cw = Wc / K
    for j, i in enumerate(line):
        rr = d.iloc[i]; m = snu(sil(rr.id), rr.cx)
        x = Wc - (j + 0.5) * cw
        h = Hc * 0.86; w = m.shape[1] * h / m.shape[0]
        if w > cw * 0.9: h *= cw * 0.9 / w
        lim(L, m, x, Hc * 0.93, h, alpha=1.0 if j == 0 else 0.92)
    vis(ax, L, extent=[0, K, 0, 1])
    ax.set_xlim(0, K); ax.set_ylim(-0.02, 1); ax.axis('off')
    for j, i in enumerate(line):
        ax.text(K - (j + 0.5), -0.02, f'{aar[i]:.0f}', fontsize=6.8, ha='center', va='top', family=MONO)
    ax.text(K, 1.0, namn, fontsize=8, ha='right', va='bottom', style='italic')
    for j in range(len(line) - 1):
        ax.annotate('', (K - (j + 1) - 0.06, 0.45), (K - (j + 1) + 0.06, 0.45), arrowprops=dict(arrowstyle='->', lw=0.4, color='k'))
brodtekst(fig, 0.075, top - 8 * rh - 0.025,
    f'Kvar rad startar med ein kjend stol til høgre og går mot venstre: kvart steg er den nærmaste stolen i formrommet som er 5 til 80 år eldre '
    f'og ikkje teikna av same designar. Steget er i median {nk(res["median_steg_i_nabosteg"])} nabosteg, det største {nk(res["maks_steg"], 1)}. '
    f'3107 og Panton går inn i same line alt i første steg. '
    f'«All formgjeving er difor omformgjeving» (4.3): kvar ny stol arvar ein posisjon. '
    f'Dette er ein illustrasjon, ikkje ei prøve. Linene er ikkje påviste påverknader, berre den kortaste vegen bakover i dette arkivet; '
    f'med 1 938 stolar finst det nesten alltid ein nabo (plate I). Synsvinkelen styrer mykje av likskapen.', breidd=118, size=8.3)
lagre(fig, 'j_forfedrar')
