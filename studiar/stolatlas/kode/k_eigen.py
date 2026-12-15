"""Plate K: Eigenstolar. Dei mjuke aksane i stolforma: hovudkomponentane i formrommet som bilete. Illustrasjon."""
import json, sys, numpy as np
from sklearn.decomposition import PCA
from scipy.stats import spearmanr
from PIL import Image
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, A = z['ids'], z['A'].astype(np.float32)
d = META.set_index('id').loc[ids].reset_index(); aar = d.aar.values.astype(float)
pca = PCA(40, random_state=SEED).fit(A); S = pca.transform(A)
sd = np.sqrt(pca.explained_variance_); vr = pca.explained_variance_ratio_
front = d.sym.values; hb = (d.H / d.B).where(d.K2).values; ok = ~np.isnan(hb)
NM = 8; kor = []
for k in range(NM):
    sg = np.sign(spearmanr(S[:, k], aar).statistic)
    S[:, k] *= sg; pca.components_[k] *= sg
    kor.append(dict(mode=k + 1, varians=float(vr[k]), rho_aar=float(spearmanr(S[:, k], aar).statistic),
                    rho_front=float(spearmanr(S[:, k], front).statistic), rho_hb=float(spearmanr(S[ok, k], hb[ok]).statistic)))
json.dump(dict(moduser=kor, samla_8=float(vr[:NM].sum())), open(FIG / 'k_resultat.json', 'w'), indent=1, ensure_ascii=False)

# ================= plate =================
C = np.linspace(-2, 2, 7)
fig = side('Stolatlas II', 'K')
overskrift(fig, 0.93, 'Eigenstolar', 'dei åtte mjukaste aksane i formrommet, frå −2 til +2 standardavvik')
top, rh = 0.855, 0.064
x0, cw = 0.19, 0.0775
for k in range(NM):
    y = top - (k + 1) * rh
    for j, c in enumerate(C):
        img = (pca.mean_ + c * sd[k] * pca.components_[k]).reshape(64, 64)
        img = np.clip(img, 0, 1) ** 0.8
        img = np.asarray(Image.fromarray((img * 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC), np.float32) / 255
        ax = fig.add_axes([x0 + j * cw, y, cw * 0.96, rh * 0.94])
        vis(ax, img); ax.axis('off')
        if k == 0:
            ax.text(0.5, 1.06, ('−2' if c == -2 else '+2' if c == 2 else '0' if c == 0 else ''), transform=ax.transAxes,
                    ha='center', va='bottom', fontsize=7.5, family=MONO)
    r = kor[k]
    fig.text(0.075, y + rh * 0.5, f'{k + 1}', fontsize=13, fontweight='bold', va='center')
    fig.text(0.105, y + rh * 0.5, f'{nk(100 * r["varians"], 0)} %', fontsize=8, va='center', family=MONO)
    fig.text(0.79, y + rh * 0.62, f'år    {nk(r["rho_aar"])}', fontsize=7, va='center', family=MONO)
    fig.text(0.79, y + rh * 0.40, f'front {nk(r["rho_front"])}', fontsize=7, va='center', family=MONO)
fig.text(0.785, top + 0.006, 'ρ med', fontsize=7, va='bottom', style='italic', family=MONO)
bokstav_ax = fig.add_axes([0.075, top, 0.01, 0.001]); bokstav_ax.axis('off')
bokstav(bokstav_ax, 'a', '', y=6)
# b: spekteret
axb = fig.add_axes([0.64, 0.17, 0.285, 0.11])
axb.bar(np.arange(1, 41), 100 * vr, color=['k'] * NM + ['0.6'] * 32, width=0.8)
axb.set_xlim(0.3, 40.7); axb.set_xticks([1, 8, 20, 40]); axb.set_ylabel('% av variansen'); axb.set_xlabel('akse')
bokstav(axb, 'b', 'spekteret', y=1.05)
if len(sys.argv) > 1:
    brodtekst(fig, 0.075, 0.315, open(sys.argv[1]).read(), breidd=64, size=8.3)
lagre(fig, 'k_eigen')
for r in kor: print(r)
