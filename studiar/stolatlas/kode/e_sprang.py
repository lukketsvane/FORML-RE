"""Plate E: Stillstand og sprang (4.2, 4.12). Gjennomsnittsstolen per 20 år og kor langt han flyttar seg."""
import json, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from felles import *

d = META[META.ok].copy()
B = 20
d['bolk'] = (np.floor(d.aar / B) * B).astype(int)
cnt = d.bolk.value_counts().sort_index()
bolkar = [b for b in cnt.index if cnt[b] >= 12 and 1540 <= b <= 2000]
d = d[d.bolk.isin(bolkar)].reset_index(drop=True)

N = 128
def r128(r):
    m = snu(sil(r.id), r.cx); h, w = m.shape; s = (N - 2) / max(h, w)
    im = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((max(1, round(w * s)), max(1, round(h * s))), Image.BILINEAR), np.float32) / 255
    a = np.zeros((N, N), np.float32); hh, ww = im.shape
    a[N - 1 - hh:N - 1, (N - ww) // 2:(N - ww) // 2 + ww] = im
    return a
A = np.array([r128(r) for _, r in d.iterrows()])
As = np.array([gaussian_filter(a, 1.5) for a in A]).reshape(len(A), -1)
b = d.bolk.values
snitt = {k: A[b == k].mean(0) for k in bolkar}
def dist(x, y): return float(np.sqrt(((x - y) ** 2).mean()))
steg, stoy, ki = [], [], []
rng = np.random.default_rng(SEED)
for k0, k1 in zip(bolkar[:-1], bolkar[1:]):
    i0, i1 = np.where(b == k0)[0], np.where(b == k1)[0]
    steg.append(dist(As[i0].mean(0), As[i1].mean(0)))
    pool = np.r_[i0, i1]; nul = []
    for _ in range(400):
        p = rng.permutation(pool); nul.append(dist(As[p[:len(i0)]].mean(0), As[p[len(i0):]].mean(0)))
    stoy.append(float(np.percentile(nul, 95)))
steg, stoy = np.array(steg), np.array(stoy)
over = steg > stoy
topp3 = float(np.sort(steg)[-3:].sum() / steg.sum())
# overskot over støy: kor stor del av den «verkelege» vegen ligg i dei tre største
eks = np.clip(steg - np.array(stoy), 0, None)
topp3_eks = float(np.sort(eks)[-3:].sum() / max(eks.sum(), 1e-9))
res = dict(bolkar=[int(x) for x in bolkar], n_per_bolk=[int(cnt[k]) for k in bolkar], steg=steg.tolist(), stoy95=stoy.tolist(),
           over_stoy=[f'{a}-{c}' for a, c, o in zip(bolkar[:-1], bolkar[1:], over) if o], topp3_del=topp3, topp3_del_overskot=topp3_eks)
json.dump(res, open(FIG / 'e_resultat.json', 'w'), indent=1, ensure_ascii=False)
print(res['over_stoy'], round(topp3, 3), round(topp3_eks, 3))

# ================= plate =================
fig = side('Stolatlas', 'E')
overskrift(fig, 0.93, 'Stillstand og sprang?', f'gjennomsnittsstolen kvart {B}. år, {tal(len(d))} stolar')
nb = len(bolkar); per_rad = int(np.ceil(nb / 2))
cw = 0.85 / per_rad
for k, kk in enumerate(bolkar):
    rad, kol = divmod(k, per_rad)
    ax = fig.add_axes([0.075 + kol * cw, 0.775 - rad * 0.125, cw * 0.96, cw * 0.96 * SIDE[0] / SIDE[1]])
    ax.imshow(1 - np.clip(snitt[kk] * 1.25, 0, 1), cmap='gray', vmin=0, vmax=1)
    ax.contour(snitt[kk], levels=[0.5], colors='k', linewidths=0.5)
    ax.axis('off')
    ax.text(N / 2, N + 4, f'{kk}', fontsize=7, ha='center', va='top', family=MONO)
    ax.text(N / 2, N + 22, f'{cnt[kk]}', fontsize=6, ha='center', va='top', style='italic')
    if k == 0:
        bokstav(ax, 'a', 'grått = del av stolane som dekkjer punktet; strek = halvparten', y=1.08)

# b: steg mellom bolkane
axb = fig.add_axes([0.11, 0.395, 0.815, 0.19])
x = np.arange(len(steg))
axb.bar(x, steg, width=0.7, color=['k' if o else 'white' for o in over], edgecolor='k', lw=0.6)
for xi, sv, o in zip(x, stoy, over):
    axb.plot([xi - 0.35, xi + 0.35], [sv, sv], color='white' if o else 'k', lw=1.0, zorder=3)
axb.set_xticks(x); axb.set_xticklabels([f'{c}' for c in bolkar[1:]], rotation=90, fontsize=6.5, family=MONO)
axb.set_ylabel('steg i forma'); axb.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: nk(v)))
axb.set_xlim(-0.6, len(steg) - 0.4)
bokstav(axb, 'b', 'kor langt gjennomsnittsstolen flyttar seg til neste bolk; strek = 95 % av støyen', y=1.04)

# c: samla veg
axc = fig.add_axes([0.11, 0.13, 0.4, 0.17])
cum = np.r_[0, np.cumsum(steg)]
axc.step(bolkar, cum, where='pre', color='k', lw=0.9)
axc.plot([bolkar[0], bolkar[-1]], [0, cum[-1]], color='k', lw=0.4, ls=(0, (2, 2)))
axc.set_ylabel('samla veg'); axc.set_yticks([])
axc.set_xticks([1600, 1700, 1800, 1900, 2000])
bokstav(axc, 'c', 'samla veg: ei rampe med to flate trinn', y=1.04)
fig.text(0.56, 0.30,
         f'Føreseiinga slo feil. Dei tre største\nstega ber {nk(100 * topp3, 0)} % av vegen (kravet var\nover 40 %; jamn fart gjev {nk(100 * 3 / len(steg), 0)} %).\n'
         f'{int(over.sum())} av {len(steg)} steg er større enn støyen\nfrå å stokke stolane mellom to\nnabobolkar (svarte søyler).\n\n'
         f'Forma glir jamt. Ho står berre stille\nto gonger: 1600–1680 og 1840–1900,\nden andre medan historismen hentar\nfram eldre former (plate D).\n\n'
         f'Blandinga av museum, synsvinkel og\nstoltype endrar seg òg over tid.',
         fontsize=8.5, va='top', linespacing=1.4)
lagre(fig, 'e_sprang')
