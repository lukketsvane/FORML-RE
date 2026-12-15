"""Plate M: Stolane som ikkje finst (1.222, 1.43). Hol i formkartet og stolen som ville stått der. Illustrasjon."""
import json, numpy as np, umap
from sklearn.decomposition import PCA
from scipy.spatial import cKDTree
from scipy.ndimage import binary_erosion, binary_dilation, find_objects
from skimage import measure
from PIL import Image
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, X0, U0, A = z['ids'], z['X'], z['U'], z['A'].astype(np.float32)
d = META.set_index('id').loc[ids].reset_index(); aar = d.aar.values.astype(float); n = len(d)
pca = PCA(40, random_state=SEED).fit(A); X = pca.transform(A)
print('PCA lik rom.npz:', float(np.abs(np.abs(X) - np.abs(X0)).max()))
um = umap.UMAP(n_neighbors=15, min_dist=0.05, random_state=SEED).fit(X0)
U = um.embedding_
print('UMAP lik rom.npz:', float(np.abs(U - U0).max()))
tre = cKDTree(U)
lo, hi = U.min(0), U.max(0)
gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], 300), np.linspace(lo[1], hi[1], 300))
G = np.c_[gx.ravel(), gy.ravel()]
dist, _ = tre.query(G)
# omringa: stolar i minst 7 av 8 retningar innan 3 einingar
ang_ok = np.zeros(len(G), int)
nb = tre.query_ball_point(G, 3.0)
for k, l in enumerate(nb):
    if len(l) < 8: continue
    v = U[l] - G[k]; a = (np.arctan2(v[:, 1], v[:, 0]) + np.pi) / (2 * np.pi) * 8
    ang_ok[k] = len(np.unique(a.astype(int) % 8))
kand = np.where((ang_ok >= 7))[0]
ordn = kand[np.argsort(-dist[kand])]
hol = []
for k in ordn:
    if dist[k] < 0.35: break
    if all(np.linalg.norm(G[k] - G[h]) > 1.6 for h in hol): hol.append(k)
    if len(hol) == 10: break
H = G[hol]
Xh = um.inverse_transform(H)
Ah = pca.inverse_transform(Xh) if False else (Xh @ pca.components_ + pca.mean_)
nab = tre.query(H, 2)[1]
res = dict(hol=[dict(u=H[i].tolist(), tom_radius=float(dist[hol[i]]), naboar=[str(ids[j]) for j in nab[i]],
                     nabo_aar=[float(aar[j]) for j in nab[i]]) for i in range(len(H))])
json.dump(res, open(FIG / 'm_resultat.json', 'w'), indent=1, ensure_ascii=False)
np.savez(UT / 'm_hol.npz', H=H, Ah=Ah, nab=nab, U=U)
print(len(H), [round(float(dist[h]), 2) for h in hol])

# ================= plate =================
fig = side('Stolatlas II', 'M')
overskrift(fig, 0.93, 'Stolane som ikkje finst', f'ni hol i formkartet, og stolen formrommet set inn der')
ax = fig.add_axes([0.075, 0.535, 0.85, 0.32])
pad = 0.3; ql, qh = np.quantile(U, 0.01, 0), np.quantile(U, 0.995, 0); ext0 = [ql[0] - pad, qh[0] + pad, ql[1] - pad, qh[1] + pad]
W = 2600; Hh = int(W * 0.32 * SIDE[1] / (0.85 * SIDE[0]))
s_ = min(W / (ext0[1] - ext0[0]), Hh / (ext0[3] - ext0[2])); mx = (W / s_ - (ext0[1] - ext0[0])) / 2
ext = [ext0[0] - mx, ext0[0] - mx + W / s_, ext0[2], ext0[2] + Hh / s_]
L = lerret(W, Hh)
for i in range(n):
    r = d.iloc[i]; m = snu(sil(r.id), r.cx)
    lim(L, m, (U[i, 0] - ext[0]) * s_, Hh - (U[i, 1] - ext[2]) * s_, 30, anker='midt', alpha=0.55)
vis_a(ax, L, extent=ext)
for k, (h, rr) in enumerate(zip(H, [x['tom_radius'] for x in res['hol']])):
    ax.add_patch(plt.Circle(h, rr, fill=False, lw=0.8, color='k'))
    ax.text(h[0], h[1], str(k + 1), fontsize=8, fontweight='bold', ha='center', va='center')
ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect('equal'); ax.axis('off')
for sp in []: pass
bokstav(ax, 'a', 'formkartet; sirkel = tomrom med stolar på alle kantar', y=1.01)
# b: hol for hol
cw, chh = 0.85 / 3, 0.086
for k in range(len(H)):
    x0 = 0.075 + (k % 3) * cw; y0 = 0.415 - (k // 3) * (chh + 0.021)
    axb = fig.add_axes([x0, y0, cw - 0.01, chh])
    Wc, Hc = 900, int(900 * chh * SIDE[1] / ((cw - 0.01) * SIDE[0]))
    Lc = lerret(Wc, Hc)
    for j, xc in zip(nab[k], (0.17, 0.83)):
        r = d.iloc[j]; m = snu(sil(r.id), r.cx)
        hh = Hc * 0.78; ww = m.shape[1] * hh / m.shape[0]
        if ww > Wc * 0.30: hh *= Wc * 0.30 / ww
        lim(Lc, m, xc * Wc, Hc * 0.86, hh)
    g = np.clip(Ah[k].reshape(64, 64), 0, 1)
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC), np.float32) / 255
    sz = int(Hc * 0.86); gi = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((sz, sz), Image.BICUBIC), np.float32) / 255
    gx0, gy0 = Wc // 2 - sz // 2, int(Hc * 0.92) - sz
    Lc[gy0:gy0 + sz, gx0:gx0 + sz] = np.maximum(Lc[gy0:gy0 + sz, gx0:gx0 + sz], gi * 0.55)
    vis(axb, Lc, extent=[0, Wc, Hc, 0])
    for c in measure.find_contours(gi, 0.42):
        axb.plot(gx0 + c[:, 1], gy0 + c[:, 0], color='k', lw=0.7)
    axb.set_xlim(0, Wc); axb.set_ylim(Hc, 0); axb.axis('off')
    axb.text(0.5 * Wc, Hc * 1.0, f'{k + 1}', fontsize=8, fontweight='bold', ha='center', va='top')
    for j, xc in zip(nab[k], (0.17, 0.83)):
        axb.text(xc * Wc, Hc * 1.0, f'{aar[j]:.0f}', fontsize=6.8, ha='center', va='top', family=MONO)
    if k == 0:
        bokstav(axb, 'b', 'nabo, stolen som ikkje finst, nabo', y=1.04)
brodtekst(fig, 0.075, 0.172,
    'Formkartet har hol: stader med stolar på alle kantar, men ingen i midten. For ni slike hol (a) har vi bede formrommet om stolen som høyrer heime der '
    '(UMAP baklengs, så PCA baklengs). Det grå er det rommet gjev, streken der det blir tett nok til å vere ein stol, og dei fylte er dei to nærmaste stolane.\n\n'
    'Etter 1.222 er det moglege gjeve, ikkje laga, og hola er opne regionar (1.43) ingen har busett. Men det rommet set inn, er klumpar: kartet veit kvar ein stol '
    'manglar, ikkje korleis han ser ut. Om hola er forbodne (1.42) eller berre ikkje oppdaga, kan det ikkje seie. Illustrasjon, ikkje prøve.', breidd=118, size=8.3)
lagre(fig, 'm_hol')
