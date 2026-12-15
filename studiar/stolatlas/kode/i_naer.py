"""Plate I: Det nærliggande moglege (1.432, 1.4321). Nye ruter i kartet: grensar dei til det busette?"""
import json, sys, numpy as np
from scipy.ndimage import binary_dilation
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, U = z['ids'], z['U']
d = META.set_index('id').loc[ids].reset_index()
aar = d.aar.values.astype(float)
NB = 24
lo, hi = U.min(0), U.max(0)
b = np.clip(((U - lo) / (hi - lo) * NB).astype(int), 0, NB - 1)
rute = b[:, 1] * NB + b[:, 0]
inn = (aar >= 1500) & (aar < 2025)
K8 = np.ones((3, 3), bool)

def mal(a, retur=False):
    bolk = np.floor((a - 1500) / 25).astype(int)
    busett = np.zeros((NB, NB), bool); nye_alle, naer_alle, rammer = 0, 0, []
    for k in range(bolk[inn].max() + 1):
        r = np.unique(rute[inn & (bolk == k)])
        g = np.zeros((NB, NB), bool); g.flat[r] = True
        ny = g & ~busett
        if k > 0:
            grense = binary_dilation(busett, K8) & ~busett
            nye_alle += ny.sum(); naer_alle += (ny & grense).sum()
        if retur: rammer.append((k, busett.copy(), ny.copy(), g.copy()))
        busett |= g
    return (naer_alle / nye_alle, nye_alle, rammer) if retur else naer_alle / nye_alle

A, nye, rammer = mal(aar, True)
rng = np.random.default_rng(SEED)
a_inn = aar.copy()
null = []
for _ in range(1000):
    a2 = aar.copy(); a2[inn] = rng.permutation(aar[inn]); null.append(mal(a2))
null = np.array(null)
res = dict(n=int(inn.sum()), ruter=NB * NB, nye_ruter=int(nye), A=float(A), null_median=float(np.median(null)),
           null_975=float(np.quantile(null, .975)), p=float((np.sum(null >= A) + 1) / 1001),
           held=bool(A > np.quantile(null, .975) and A - np.median(null) >= 0.05))
json.dump(res, open(FIG / 'i_resultat.json', 'w'), indent=1, ensure_ascii=False)
np.save(UT / 'i_null.npy', null)
print(res)

# ---- lagt til etterpå: avstand til nærmaste eldre stol ----
from sklearn.metrics import pairwise_distances
X = z['X']; Dm = pairwise_distances(X); np.fill_diagonal(Dm, np.inf)
Dm[aar[:, None] == aar[None, :]] = np.inf       # par frå same år (same sett) tel ikkje, verken målt eller stokka
nn_alle = float(np.median(Dm.min(1)))
def nov(a):
    v = np.where(a[None, :] < a[:, None], Dm, np.inf).min(1)
    return v[np.isfinite(v) & (a >= 1600)]
nov_o = nov(aar)
nov_s = [nov(rng.permutation(aar)) for _ in range(200)]
nov_s_med = np.array([np.median(v) for v in nov_s])
res.update(nn_median=nn_alle, nov_median=float(np.median(nov_o)), nov_stokka_median=float(np.median(nov_s_med)),
           nov_stokka_975=float(np.quantile(nov_s_med, .975)))
json.dump(res, open(FIG / 'i_resultat.json', 'w'), indent=1, ensure_ascii=False)
print(res)

# ================= plate =================
fig = side('Stolatlas II', 'I')
overskrift(fig, 0.93, 'Det nærliggande moglege', f'kartet over {tal(res["n"])} stolar fylt bolk for bolk, 25 år om gongen')
rk = [r for r in rammer if r[0] >= 2]           # 1550 og utover
nc, nr_ = 6, 3
bw, bh = 0.85 / nc, 0.115
for j, (k, busett, ny, g) in enumerate(rk[:18]):
    ax = fig.add_axes([0.075 + (j % nc) * bw, 0.735 - (j // nc) * (bh + 0.022), bw - 0.008, bh])
    im = np.zeros((NB, NB)); im[busett] = 0.18; im[g & busett] = 0.5; im[ny] = 1.0
    ax.imshow(1 - im, cmap='gray', vmin=0, vmax=1, origin='lower', interpolation='nearest')
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_visible(True); sp.set_linewidth(0.3)
    ax.text(0.5, -0.04, f'{1500 + 25 * k}–{1500 + 25 * k + 24}', transform=ax.transAxes, ha='center', va='top', fontsize=7, family=MONO)
    if j == 0:
        bokstav(ax, 'a', 'lys: busett før; grå: busett før, brukt att no; svart: ny rute', y=1.06)
# b: A mot stokka
axb = fig.add_axes([0.11, 0.255, 0.33, 0.13])
axb.hist(null, bins=np.arange(0.70, 0.98, 0.01), color='k', histtype='step', lw=0.7)
axb.axvline(A, color='k', lw=1.6)
axb.axvline(np.quantile(null, .975), color='k', lw=0.5, ls=(0, (2, 2)))
axb.set_yticks([]); axb.spines['left'].set_visible(False)
axb.set_xlabel('del nye ruter som grensar til det busette')
axb.text(A, axb.get_ylim()[1] * 0.98, f' målt {nk(100 * A, 0)} %', fontsize=8, va='top', style='italic')
axb.text(0.02, 0.95, f'stokka år:\nmedian {nk(100 * np.median(null), 0)} %', transform=axb.transAxes, fontsize=8, va='top', style='italic')
bokstav(axb, 'b', 'føreseiinga', y=1.06)
# c: avstand til nærmaste eldre
axc = fig.add_axes([0.56, 0.255, 0.365, 0.13])
bins = np.linspace(0, 3, 40)
axc.hist(nov_o / nn_alle, bins=bins, color='k', lw=0, density=True)
axc.hist(np.concatenate(nov_s[:50]) / nn_alle, bins=bins, histtype='step', color='k', lw=0.7, density=True)
axc.axvline(1, color='k', lw=0.4, ls=(0, (2, 2)))
axc.set_yticks([]); axc.spines['left'].set_visible(False)
axc.set_xlabel('avstand til nærmaste eldre stol, i nabosteg')
axc.text(0.98, 0.95, f'svart: målt, median {nk(res["nov_median"] / nn_alle)}\nstrek: stokka, {nk(res["nov_stokka_median"] / nn_alle)}',
         transform=axc.transAxes, ha='right', va='top', fontsize=8, style='italic')
bokstav(axc, 'c', 'lagt til etterpå', y=1.06)
brodtekst(fig, 0.075, 0.175,
    f'Føreseiinga var at nye ruter i kartet opnar seg i kanten av det busette (1.432, 1.4321), oftare enn om årstala var stokka. '
    f'Ho slo feil, men av ein kjedeleg grunn: {nk(100 * A, 0)} % av dei {res["nye_ruter"]} nye rutene grensar til det busette, og stokka årstal gjev '
    f'{nk(100 * np.median(null), 0)} %. Kartet er så tett at nesten alt grensar til noko. Med 24 × 24 ruter kan prøva ikkje skilje.\n\n'
    f'Eit finare mål (c, lagt til etterpå): avstanden frå kvar stol til nærmaste eldre stol, i nabosteg (median avstand til nærmaste stol uansett tid). '
    f'Par frå same år er tekne ut, både i det målte og det stokka. Avstanden er {nk(res["nov_median"] / nn_alle)} steg; med stokka år {nk(res["nov_stokka_median"] / nn_alle)}. '
    f'Det nye landar om lag eitt steg frå det kjende, men det ville det gjort i kva rekkjefølgje som helst. Her er det tettleiken i kartet som talar, ikkje tida.', breidd=118)
lagre(fig, 'i_naer')
