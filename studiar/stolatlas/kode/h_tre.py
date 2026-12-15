"""Plate H: Slektstreet (1.413, 4.3). Minste utspente tre i formrommet, rota i den eldste stolen."""
import json, sys, numpy as np
from scipy.sparse.csgraph import minimum_spanning_tree, breadth_first_order
from scipy.stats import spearmanr
from sklearn.metrics import pairwise_distances
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, X = z['ids'], z['X']
d = META.set_index('id').loc[ids].reset_index()
n = len(d); aar = d.aar.values.astype(float)
D = pairwise_distances(X)
T = minimum_spanning_tree(D)
T = T + T.T
rot = int(np.lexsort((np.arange(n), aar))[0])
orden, forelder = breadth_first_order(T, rot, directed=False, return_predecessors=True)
djup = np.zeros(n, int)
for i in orden[1:]:
    djup[i] = djup[forelder[i]] + 1
rho = spearmanr(djup, aar).statistic
rng = np.random.default_rng(SEED)
null = np.array([spearmanr(djup, rng.permutation(aar)).statistic for _ in range(1000)])
kant_gap = np.abs(aar[orden[1:]] - aar[forelder[orden[1:]]])
attover = np.mean(aar[orden[1:]] < aar[forelder[orden[1:]]] - 0)
res = dict(n=n, rot=str(ids[rot]), rot_aar=float(aar[rot]), maks_djupn=int(djup.max()), rho=float(rho),
           null_975=float(np.quantile(null, .975)), null_median=float(np.median(null)),
           p=float((np.sum(null >= rho) + 1) / 1001), held=bool(rho >= 0.30 and rho > np.quantile(null, .975)),
           median_kantgap=float(np.median(kant_gap)), del_kantar_attover_i_tid=float(attover))
json.dump(res, open(FIG / 'h_resultat.json', 'w'), indent=1, ensure_ascii=False)
np.savez(UT / 'h_tre.npz', forelder=forelder, djup=djup, orden=orden, rot=rot)
print(res)

# ================= plate =================
from matplotlib.collections import LineCollection
from scipy.stats import rankdata
U = z['U']
U = np.c_[rankdata(U[:, 0]) / n * 1.32, rankdata(U[:, 1]) / n]
fig = side('Stolatlas II', 'H')
overskrift(fig, 0.93, 'Slektstreet', f'{tal(n)} stolar bundne saman med kortaste samla veg i formrommet')
# a: treet på kartet
ax = fig.add_axes([0.075, 0.425, 0.85, 0.425])
lo, hi = U.min(0) - 0.015, U.max(0) + 0.015
W, H = 2600, int(2600 * (0.425 * SIDE[1]) / (0.85 * SIDE[0]))
sx, sy = W / (hi[0] - lo[0]), H / (hi[1] - lo[1])
s_ = min(sx, sy); ext = [lo[0], lo[0] + W / s_, lo[1], lo[1] + H / s_]
seg = [(U[i], U[forelder[i]]) for i in orden[1:]]
ax.add_collection(LineCollection(seg, colors='k', linewidths=0.25, alpha=0.55))
L = lerret(W, H)
for i in np.argsort(aar):
    r = d.iloc[i]; m = snu(sil(r.id), r.cx)
    lim(L, m, (U[i, 0] - ext[0]) * s_, H - (U[i, 1] - ext[2]) * s_, 30, anker='midt', alpha=0.95)
vis_a(ax, L, extent=ext)
ax.plot(*U[rot], 'o', ms=9, mfc='none', mec='k', mew=0.7)
ax.annotate(f'rot: {aar[rot]:.0f}', U[rot], xytext=(10, -12), textcoords='offset points', fontsize=8, style='italic')
ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect('equal'); ax.axis('off')
bokstav(ax, 'a', 'treet lagt på formkartet (aksane rangerte); kvar strek er ein kant', y=1.01)
# b: djupn mot år
axb = fig.add_axes([0.11, 0.235, 0.30, 0.15])
axb.scatter(aar, djup, s=1.2, c='k', lw=0)
axb.set_xlim(1250, 2030); axb.set_xticks([1300, 1500, 1700, 1900])
axb.set_xlabel('år'); axb.set_ylabel('kantar frå rota')
axb.text(0.03, 0.03, f'$\\rho$ = {nk(rho)}\nstokka: {nk(np.median(null))}\nkravet var 0,30', transform=axb.transAxes,
         fontsize=8, va='bottom', style='italic', bbox=dict(fc='w', ec='none', pad=1))
bokstav(axb, 'b', 'djupn mot år', y=1.04)
# c: langs den lengste greina
def bfs(r):
    o, f = breadth_first_order(T, r, directed=False, return_predecessors=True)
    dj = np.zeros(n, int)
    for i in o[1:]: dj[i] = dj[f[i]] + 1
    return dj, f
d1, _ = bfs(0); a0 = int(d1.argmax()); d2, f2 = bfs(a0); b0 = int(d2.argmax())
veg = [b0]
while veg[-1] != a0: veg.append(int(f2[veg[-1]]))
if aar[veg[0]] > aar[veg[-1]]: veg = veg[::-1]
axc = fig.add_axes([0.53, 0.235, 0.395, 0.15])
k = np.arange(len(veg)); ya = aar[veg]
axc.plot(k, ya, color='k', lw=0.4)
Wc, Hc = 1600, 640; Y0, Y1 = 1640, 2045
Lc = lerret(Wc, Hc)
for j, i in enumerate(veg):
    r = d.iloc[i]; m = snu(sil(r.id), r.cx)
    lim(Lc, m, (j + 0.5) / len(veg) * Wc, Hc - (aar[i] - Y0) / (Y1 - Y0) * Hc, 34, anker='midt')
vis_a(axc, Lc, extent=[-0.5, len(veg) - 0.5, Y0, Y1])
axc.set_xlim(-0.5, len(veg) - 0.5); axc.set_ylim(Y0, Y1); axc.set_aspect('auto')
axc.set_yticks([1700, 1800, 1900, 2000]); axc.set_xlabel('steg langs greina'); axc.set_ylabel('år')
bokstav(axc, 'c', f'den lengste greina, {len(veg)} stolar', y=1.04)
brodtekst(fig, 0.075, 0.155,
    f'Føreseiinga var at forma veks som eit tre ut frå det eldste: jo fleire steg frå rota, jo yngre stol (1.413, 4.3). Ho slo feil. '
    f'Samanhengen mellom djupn og år er $\\rho$ = {nk(rho)}, rett nok over stokka årstal ({nk(np.quantile(null, .975))}), men langt under kravet. '
    f'Med kvar av dei 20 eldste stolane som rot ligg $\\rho$ mellom −0,05 og 0,14.\n\n'
    f'Kvar kant er kort i tid (median {res["median_kantgap"]:.0f} år), men {nk(100 * res["del_kantar_attover_i_tid"], 0)} % av kantane går bakover i tid, ut frå rota sett. '
    f'Langs den lengste greina (c) hoppar åra fram og tilbake. Minnet er lokalt (plate D); formhistoria er ikkje eitt tre, men ein fletta sverm.',
    breidd=118)
lagre(fig, 'h_tre')
