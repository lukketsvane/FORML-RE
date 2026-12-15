"""Plate C: Svermen (3.3, 3.31). Alle daterte stolar på eitt formkart; stilane som svermar på kartet."""
import json, numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import spearmanr
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, X, U, NN = z['ids'], z['X'], z['U'], z['nn']
d = META.set_index('id').loc[ids].reset_index()
n = len(d)

# ---- rutenett: kvar stol i si rute, nabolag held så godt det går ----
from scipy.stats import rankdata
GX = 42; GY = int(np.ceil(n * 1.04 / GX))
u = np.c_[rankdata(U[:, 0]), rankdata(U[:, 1])] / n          # jamn fordeling langs begge aksar
gy, gx = np.mgrid[0:GY, 0:GX]
cel = np.c_[(gx.ravel() + 0.5) / GX, (gy.ravel() + 0.5) / GY]
C = ((u[:, None, :] - cel[None, :, :]) ** 2).sum(2)
ri, ci = linear_sum_assignment(C)
pos = np.zeros((n, 2), int); pos[ri] = np.c_[gx.ravel()[ci], gy.ravel()[ci]]
np.save(UT / 'rutenett.npy', pos)
G = GX

# ---- mål: reinleik i dei 10 nærmaste ----
g = d.gruppe.values
har = np.array([isinstance(v, str) for v in g])
K = 10
pur, rng = {}, np.random.default_rng(SEED)
def reinleik(lab):
    out = np.full(n, np.nan)
    for i in np.where(har)[0]:
        nb = [j for j in NN[i] if har[j]][:K]
        out[i] = np.mean([lab[j] == lab[i] for j in nb])
    return out
p_obs = reinleik(g)
tot = np.nanmean(p_obs)
null = []
for _ in range(200):
    gg = g.copy(); gg[har] = rng.permutation(g[har]); null.append(np.nanmean(reinleik(gg)))
null = np.array(null)
andel = {s: np.mean(g[har] == s) for s in STILAR}
per = {s: (float(np.nanmean(p_obs[g == s])), andel[s], int((g == s).sum())) for s in STILAR}
# overlapp (lyft) mellom stilpar mot tidsavstand
aar_s = {s: float(np.median(d.aar[g == s])) for s in STILAR}
M = np.zeros((len(STILAR), len(STILAR)))
for i in np.where(har)[0]:
    for j in [j for j in NN[i] if har[j]][:K]:
        M[STILAR.index(g[i]), STILAR.index(g[j])] += 1
M = M + M.T
cnt = np.array([(g == s).sum() for s in STILAR])
E = np.outer(cnt, cnt) / cnt.sum() ** 2 * M.sum()
lyft, gap = [], []
for a in range(len(STILAR)):
    for b in range(a + 1, len(STILAR)):
        lyft.append(M[a, b] / E[a, b]); gap.append(abs(aar_s[STILAR[a]] - aar_s[STILAR[b]]))
rho, prho = spearmanr(gap, lyft)
from sklearn.metrics import pairwise_distances
Dm = pairwise_distances(X); np.fill_diagonal(Dm, np.inf)
mus, front = d.museum.values, (d.sym > 0.7).values
def reinleik_innan(maskf):
    o = []
    for i in range(n):
        dd = np.where(maskf(i), Dm[i], np.inf); nb = np.argsort(dd)[:K]
        if np.isfinite(dd[nb]).all(): o.append(np.mean(g[nb] == g[i]))
    return float(np.mean(o))
kontroll = reinleik_innan(lambda i: (mus == mus[i]) & (front == front[i]))
res = dict(kontroll_museum_vinkel=kontroll, n=n, n_stil=int(har.sum()), k=K, reinleik=float(tot), tilfeldig=float(null.mean()), tilfeldig_sd=float(null.std()),
           rho_lyft_tid=float(rho), p_rho=float(prho), per_stil={s: dict(reinleik=v[0], andel=v[1], n=v[2], median_aar=aar_s[s]) for s, v in per.items()})
json.dump(res, open(FIG / 'c_resultat.json', 'w'), indent=1, ensure_ascii=False)
print({k: v for k, v in res.items() if k != 'per_stil'})

# ================= C1: kartet =================
fig = side('Stolatlas', 'C')
overskrift(fig, 0.93, 'Svermen', f'{tal(n)} daterte stolar, kvar i si rute; naboar liknar i omriss')
CP = 64
L = lerret(GX * CP, GY * CP)
for k in range(n):
    r = d.iloc[k]
    m = snu(sil(r.id), r.cx)
    s = 0.86 * CP / max(m.shape)
    lim(L, m, pos[k, 0] * CP + CP / 2, (GY - 1 - pos[k, 1]) * CP + CP / 2 + m.shape[0] * s / 2, m.shape[0] * s)
hh = 0.92 * SIDE[0] / SIDE[1] * GY / GX
ax = fig.add_axes([0.04, 0.12, 0.92, hh])
vis(ax, L); ax.axis('off')
fig.text(0.075, 0.105, 'Omrisset åleine (64 × 64 punkt, spegla etter tyngda) avgjer kvar stolen står: PCA, så UMAP, så éi rute per stol.\n'
         'Ingen stil, dato eller museum er brukt. Til venstre stolar sett frå sida, til høgre rett framanfrå, nedst armstolar og sofaar.', fontsize=8.5, va='top', linespacing=1.45)
lagre(fig, 'c1_kart')
from PIL import Image as _I
_I.fromarray((255 * (1 - L)).astype(np.uint8)).save(FIG / 'c1_kart_stor.png', optimize=True)

# ================= C2: svermane =================
fig = side('Stolatlas', 'C')
overskrift(fig, 0.93, 'Stilen er ein sverm', 'same kart; svart = stolane i stilen, grått = resten')
ordn = sorted(STILAR, key=lambda s: aar_s[s])
cols = 5
w = 0.155; h = w * SIDE[0] / SIDE[1] * GY / GX
for k, s in enumerate(ordn):
    cx_, cy_ = k % cols, k // cols
    ax = fig.add_axes([0.075 + cx_ * 0.172, 0.86 - (cy_ + 1) * (h + 0.04), w, h])
    m = g == s
    ax.scatter(pos[~m, 0], pos[~m, 1], s=0.35, c='0.8', lw=0, marker='s')
    ax.scatter(pos[m, 0], pos[m, 1], s=1.1, c='k', lw=0, marker='s')
    ax.set_xlim(-1, GX); ax.set_ylim(-1, GY); ax.set_aspect('equal'); ax.axis('off')
    ax.text(0, GY + 1.5, s, fontsize=8.5, ha='left', va='bottom', style='italic')
    ax.text(GX, GY + 1.5, f'{aar_s[s]:.0f}', fontsize=6.5, ha='right', va='bottom', family=MONO)
    if k == 0:
        bokstav(ax, 'a', '', x=-0.12, y=1.0)
# b: reinleik per stil
yb = 0.86 - 3 * (h + 0.04)
ax = fig.add_axes([0.075 + 3 * 0.172 + 0.095, yb + 0.012, 2 * 0.172 - 0.105, h - 0.005])
yy = np.arange(len(ordn))[::-1]
ax.scatter([per[s][1] for s in ordn], yy, s=10, facecolor='none', edgecolor='k', lw=0.6, zorder=3)
ax.scatter([per[s][0] for s in ordn], yy, s=10, c='k', lw=0, zorder=3)
for y_, s in zip(yy, ordn):
    ax.plot([per[s][1], per[s][0]], [y_, y_], color='k', lw=0.5)
ax.set_yticks(yy); ax.set_yticklabels(ordn, fontsize=7, style='italic')
ax.set_xlim(0, 0.6); ax.set_xticks([0, 0.2, 0.4, 0.6]); ax.set_xticklabels(['0', '0,2', '0,4', '0,6'])
ax.set_xlabel('del naboar i same stil', fontsize=8)
ax.axvline(0.5, color='k', lw=0.4, ls=(0, (2, 2)))
bokstav(ax, 'b', 'reinleik', x=-0.5, y=1.03)
# c: lyft mot tidsavstand
yc = yb - 0.235
ax = fig.add_axes([0.16, yc, 0.4, 0.17])
ax.scatter(gap, lyft, s=7, facecolor='none', edgecolor='k', lw=0.6)
ax.axhline(1, color='k', lw=0.4, ls=(0, (2, 2)))
ax.set_xlabel('år mellom stilane (median)'); ax.set_ylabel('naboskap / venta')
ax.set_yscale('log'); ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator()); ax.set_yticks([0.2, 0.5, 1, 2]); ax.set_yticklabels(['0,2', '0,5', '1', '2'])
ax.text(0.98, 0.95, f'ρ = {nk(rho)}', transform=ax.transAxes, ha='right', va='top', fontsize=9, family=MONO)
bokstav(ax, 'c', f'{len(gap)} stilpar', x=-0.2, y=1.04)
fig.text(0.62, yc + 0.17,
         f'Samla er {nk(100 * tot, 0)} % av dei {K} nærmaste\nformnaboane i same stil. Stokka\nstilmerke gjev {nk(100 * null.mean(), 0)} % '
         f'(sd {nk(100 * null.std(), 1)}).\nInnan same museum og same\nsynsvinkel: {nk(100 * kontroll, 0)} %.\n\n'
         f'Stilen er synleg i omrisset,\nmen ingen stil er ei øy: to av\ntre naboar høyrer til ein annan.\n'
         f'Stilar nær i tid deler naboar.', fontsize=8.5, va='top', linespacing=1.45)
fig.text(0.075, yc - 0.06,
         'a  Stilane i tidsrekkjefølgje, medianår til høgre.  b  Svart: del av naboane i same stil; open: venta ved tilfeldig nabo.\n'
         'c  Kor ofte to stilar er naboar, mot venta, etter kor langt frå kvarandre dei ligg i tid (Spearman).',
         fontsize=8, va='top', linespacing=1.45)
lagre(fig, 'c2_svermar')
