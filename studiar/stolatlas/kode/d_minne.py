"""Plate D: Landskapet har minne (4.3, 1.412). Årstalet til stolen mot årstalet til nærmaste formnabo."""
import json, numpy as np
from sklearn.metrics import pairwise_distances
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, X = z['ids'], z['X']
d = META.set_index('id').loc[ids].reset_index()
n = len(d)
aar = d.aar.values.astype(float)
D = pairwise_distances(X); np.fill_diagonal(D, np.inf)
# same sett: same år og same registrerte designar/produsent
des = d.designar.fillna('').values
for i in range(n):
    if des[i] and des[i] != 'Ikkje registrert':
        D[i, (des == des[i]) & (aar == aar[i])] = np.inf
nn = D.argmin(1)
gap = aar[nn] - aar
rng = np.random.default_rng(SEED)
R = rng.integers(0, n, (n, 50)); R = R[R != np.arange(n)[:, None]] if False else R
gap_r = (aar[R] - aar[:, None]).ravel()
med_o, med_r = float(np.median(np.abs(gap))), float(np.median(np.abs(gap_r)))
# attkomst: par med gap > 150 år; yngste i historisme/viktorianisme?
REV = {'historisme', 'viktorianisme'}
g = d.gruppe.values
lang = np.where(np.abs(gap) > 150)[0]
yngst = [i if aar[i] > aar[nn[i]] else nn[i] for i in lang]
rev_o = float(np.mean([g[j] in REV for j in yngst]))
# grunnline: tilfeldige par med gap > 150
pi, pj = rng.integers(0, n, 200000), rng.integers(0, n, 200000)
ok = np.abs(aar[pi] - aar[pj]) > 150
yr = np.where(aar[pi] > aar[pj], pi, pj)[ok]
rev_r = float(np.mean([g[j] in REV for j in yr]))
# stokka år (formen fast): median gap
med_s = []
for _ in range(200):
    a2 = rng.permutation(aar); med_s.append(np.median(np.abs(a2[nn] - a2)))
from scipy.stats import binomtest
res = dict(p_attkomst=float(binomtest(int(round(rev_o * len(lang))), len(lang), rev_r, alternative='greater').pvalue), n=n, median_gap=med_o, median_gap_tilfeldig=med_r, median_gap_stokka=float(np.mean(med_s)),
           del_innan_25=float(np.mean(np.abs(gap) <= 25)), del_innan_25_tilfeldig=float(np.mean(np.abs(gap_r) <= 25)),
           n_lange=int(len(lang)), del_lange=float(len(lang) / n), attkomst_obs=rev_o, attkomst_venta=rev_r)
json.dump(res, open(FIG / 'd_resultat.json', 'w'), indent=1, ensure_ascii=False)
print(res)

# ================= plate =================
fig = side('Stolatlas', 'D')
overskrift(fig, 0.93, 'Minnet', f'{tal(n)} stolar: årstalet til stolen mot årstalet til nærmaste formnabo')
A0, A1 = 1480, 2030
PX = 9.0                                   # px per år
S = int((A1 - A0) * PX)
L = lerret(S, S)
ordn = np.argsort(-np.abs(gap))[::-1]      # lange gap teikna sist (øvst)
for i in ordn:
    r = d.iloc[i]; m = snu(sil(r.id), r.cx)
    x = (aar[i] - A0) * PX + rng.uniform(-2, 2) * PX
    y = (A1 - aar[nn[i]]) * PX + rng.uniform(-2, 2) * PX
    lim(L, m, x, y, 9 * PX, anker='midt', alpha=0.9)
ax = fig.add_axes([0.11, 0.47, 0.53, 0.53 * SIDE[0] / SIDE[1]])
vis(ax, L, extent=[A0, A1, A0, A1])
ax.plot([A0, A1], [A0, A1], color='k', lw=0.4, ls=(0, (2, 2)))
for v in (150, -150):
    ax.plot([A0, A1], [A0 + v, A1 + v], color='k', lw=0.3, ls=(0, (1, 2)))
ax.set_xlim(A0, A1); ax.set_ylim(A0, A1); ax.set_aspect('equal')
tk = [1500, 1600, 1700, 1800, 1900, 2000]
ax.set_xticks(tk); ax.set_yticks(tk)
ax.set_xlabel('stolen, år'); ax.set_ylabel('nærmaste formnabo, år')
ax.text(1975, 1500, '150 år', fontsize=7, style='italic', rotation=45, ha='center')
bokstav(ax, 'a', 'kvar stol der han står i tid og der naboen står', y=1.02)

# b: fordeling av tidsgap
axb = fig.add_axes([0.72, 0.47, 0.205, 0.53 * SIDE[0] / SIDE[1]])
bins = np.arange(-500, 501, 20)
hb, _ = np.histogram(gap, bins); hr, _ = np.histogram(gap_r, bins)
c = (bins[:-1] + bins[1:]) / 2
axb.barh(c, hb / hb.sum(), height=18, color='k', lw=0)
axb.step(np.r_[hr / hr.sum(), 0], np.r_[bins[:-1], bins[-1]], where='post', color='k', lw=0.7)
axb.set_ylim(-500, 500); axb.set_yticks([-400, -200, 0, 200, 400]); axb.set_yticklabels(['−400', '−200', '0', '200', '400'])
axb.set_xticks([]); axb.spines['bottom'].set_visible(False)
axb.set_ylabel('år til naboen')
axb.text(0.25, 330, f'svart: nabo\nstrek: tilfeldig\n\nmedian\n{med_o:.0f} mot {med_r:.0f} år', fontsize=8, style='italic', va='top')
bokstav(axb, 'b', '', y=1.02)

# c: dei lengste attkomstpara
lang_par = sorted(set(tuple(sorted((i, nn[i]))) for i in lang), key=lambda p: -abs(aar[p[0]] - aar[p[1]]))
vis_par = [p for p in lang_par if (g[max(p, key=lambda k: aar[k])] in REV)][:5]
PXc = 6.0
for k, (i, j) in enumerate(vis_par):
    o, y_ = (i, j) if aar[i] < aar[j] else (j, i)
    ax = fig.add_axes([0.075 + k * 0.172, 0.255, 0.16, 0.15])
    Lc = lerret(int(230 * PXc), int(160 * PXc))
    for q, xc in ((o, 60), (y_, 170)):
        r = d.iloc[q]; m = snu(sil(r.id), r.cx)
        hcm = r.H if (r.K2 and r.H == r.H) else 100
        lim(Lc, m, xc * PXc, 155 * PXc, min(hcm, 150) * PXc)
    vis(ax, Lc, extent=[0, 230, 0, 160]); ax.axis('off'); ax.set_aspect('equal')
    ax.annotate('', (122, 75), (108, 75), arrowprops=dict(arrowstyle='->', lw=0.6, color='k'))
    for q, xc in ((o, 60), (y_, 170)):
        ax.text(xc, -6, f'{aar[q]:.0f}', fontsize=7, ha='center', va='top', family=MONO)
        ax.text(xc, -30, g[q] or '', fontsize=7, ha='center', va='top', style='italic')
    if k == 0:
        bokstav(ax, 'c', 'lange gap: den yngste er ein attkomst', y=1.08)

fig.text(0.075, 0.185,
         f'Halvparten av stolane har nærmaste formnabo innan {med_o:.0f} år; for ein tilfeldig stol er talet {med_r:.0f}. Forma er lokal i tid.\n'
         f'Men {nk(100 * res["del_lange"], 0)} % av naboane ligg meir enn 150 år unna. I desse para er den yngste historisme eller viktorianisme\n'
         f'i {nk(100 * rev_o, 0)} % av tilfella; tilfeldige par like langt frå kvarandre gjev {nk(100 * rev_r, 0)} % (binomisk p = {nk(res["p_attkomst"], 3)}). '
         f'Ein busett posisjon\ntrekkjer nye stolar til seg hundreår etter (1.412, 4.3). '
         f'Nabo = minst avstand i formrommet (plate C); stolar frå same sett\ner tekne ut. Pila går frå den eldste til den yngste.',
         fontsize=8.5, va='top', linespacing=1.45)
lagre(fig, 'd_minne')
