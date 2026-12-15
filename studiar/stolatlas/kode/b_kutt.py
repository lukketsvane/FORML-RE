"""Plate B: Kutt ved setet (6.6721). Same stolar delte ved katalogført setehøgd: understellet liknar, ryggen spriker."""
import json, numpy as np
from PIL import Image
from felles import *

d = META[META.ok_cm & (META.sete_ok == 1)].copy()
d = d[d.sete < d.H - 8].sort_values('aar').reset_index(drop=True)
n = len(d)
WC, HU, HO = 160, 70, 110          # cm-rute: understell 0–70 cm, rygg 0–110 cm over setet

def delar(r, cm=1.0):
    m = snu(sil(r.id), r.cx)
    h, w = m.shape; s = h / r.H                     # px per cm
    ys = int(round(h - r.sete * s))
    return m[ys:], m[:ys], s

def til_cm(part, s, Hcm, grid_h, px=1.0):
    """part (px) -> binær rute med px per cm, botn-justert, midtstilt på eiga breidd."""
    G = np.zeros((int(grid_h * px), int(WC * px)), bool)
    if part.size == 0 or part.sum() == 0:
        return G
    ys, xs = np.where(part); part = part[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    hh, ww = part.shape
    H2, W2 = max(1, int(round(hh / s * px))), max(1, int(round(ww / s * px)))
    im = np.asarray(Image.fromarray((part * 255).astype(np.uint8)).resize((W2, H2), Image.BILINEAR)) > 127
    H2, W2 = min(H2, G.shape[0]), min(W2, G.shape[1])
    x0 = (G.shape[1] - W2) // 2
    G[G.shape[0] - H2:, x0:x0 + W2] = im[-H2:, :W2]
    return G

def form(part, n_=48):
    """Same del skalert til fast høgd (berre form, ikkje storleik)."""
    G = np.zeros((n_, n_), bool)
    if part.sum() == 0: return G
    ys, xs = np.where(part); part = part[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    hh, ww = part.shape; sc = (n_ - 1) / max(hh, ww)
    im = np.asarray(Image.fromarray((part * 255).astype(np.uint8)).resize((max(1, round(ww * sc)), max(1, round(hh * sc))), Image.BILINEAR)) > 127
    G[n_ - im.shape[0]:, (n_ - im.shape[1]) // 2:(n_ - im.shape[1]) // 2 + im.shape[1]] = im
    return G

from skimage.morphology import convex_hull_image
U_cm, O_cm, U_f, O_f, U_h, O_h = [], [], [], [], [], []
for _, r in d.iterrows():
    lo, up, s = delar(r)
    U_cm.append(til_cm(lo, s, r.sete, HU)); O_cm.append(til_cm(up, s, r.H - r.sete, HO))
    U_f.append(form(lo)); O_f.append(form(up))
    U_h.append(convex_hull_image(U_cm[-1]) if U_cm[-1].any() else U_cm[-1]); O_h.append(convex_hull_image(O_cm[-1]) if O_cm[-1].any() else O_cm[-1])

def avstand(L):
    A = np.array([x.ravel() for x in L], np.float32)
    I = A @ A.T; S = A.sum(1); Un = S[:, None] + S[None, :] - I
    return 1 - I / np.maximum(Un, 1)
Du, Do = avstand(U_cm), avstand(O_cm)
Duf, Dof = avstand(U_f), avstand(O_f)
Duh, Doh = avstand(U_h), avstand(O_h)
iu = np.triu_indices(n, 1)
g = d.gruppe.values
def reinleik(D, K=10):
    D = D.copy(); np.fill_diagonal(D, np.inf)
    return float(np.mean([np.mean(g[np.argsort(D[i])[:K]] == g[i]) for i in range(n)]))
vals, cnt = np.unique(g, return_counts=True); sjanse = float(((cnt / cnt.sum()) ** 2).sum())
res = dict(n=n, avstand_understell=float(Du[iu].mean()), avstand_rygg=float(Do[iu].mean()),
           avstand_understell_form=float(Duf[iu].mean()), avstand_rygg_form=float(Dof[iu].mean()),
           avstand_understell_omhyll=float(Duh[iu].mean()), avstand_rygg_omhyll=float(Doh[iu].mean()),
           reinleik_understell=reinleik(Du), reinleik_rygg=reinleik(Do),
           reinleik_understell_form=reinleik(Duf), reinleik_rygg_form=reinleik(Dof), sjanse=sjanse)
# bootstrap for skilnaden i snittavstand
rng = np.random.default_rng(SEED); bs = []
for _ in range(300):
    k = rng.choice(n, n); sub = np.triu_indices(n, 1)
    a, b = Do[np.ix_(k, k)][sub].mean(), Du[np.ix_(k, k)][sub].mean(); bs.append(a - b)
res['skilnad_ki'] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
json.dump(res, open(FIG / 'b_resultat.json', 'w'), indent=1, ensure_ascii=False)
print(res)

# ================= plate =================
fig = side('Stolatlas', 'B')
overskrift(fig, 0.93, 'Kutt ved setet', f'dei same {n} stolane delte ved setehøgda i katalogen')

# a: sprengteikning, 16 stolar jamt i tid, ryggen løfta 22 cm
K = 16
idx = np.unique(np.round(np.linspace(0, n - 1, K)).astype(int))
PX = 10.0; LOFT = 22; GAP = 5
def bw(r):
    m = sil(r.id); return m.shape[1] * r.H / m.shape[0]
Wcm = sum(bw(d.iloc[i]) + GAP for i in idx[:8]) + GAP
Wcm = max(Wcm, sum(bw(d.iloc[i]) + GAP for i in idx[8:]) + GAP)
for row, rr in enumerate([idx[:8], idx[8:]]):
    Hcm = 150 + LOFT
    L = lerret(int(Wcm * PX), int(Hcm * PX))
    x = GAP; lab = []
    for i in rr:
        r = d.iloc[i]; w = bw(r)
        lo, up, s = delar(r)
        f = PX / s
        lim(L, lo, (x + w / 2) * PX, Hcm * PX - 1, lo.shape[0] * f, w=lo.shape[1] * f)
        lim(L, up, (x + w / 2) * PX, (Hcm - r.sete - LOFT) * PX, up.shape[0] * f, w=up.shape[1] * f)
        lab.append((x + w / 2, w, r.sete, r.aar)); x += w + GAP
    ax = fig.add_axes([0.075, 0.71 - row * 0.17, 0.85, 0.145])
    vis(ax, L, extent=[0, Wcm, 0, Hcm])
    for xc, w, s_, aar in lab:
        ax.plot([xc - w / 2 - 2, xc + w / 2 + 2], [s_ + LOFT / 2, s_ + LOFT / 2], color='k', lw=0.4, ls=(0, (1.5, 1.5)))
        ax.text(xc, -5, f'{aar:.0f}', fontsize=6.5, ha='center', va='top', family=MONO)
    ax.axhline(0, color='k', lw=0.6)
    ax.set_xlim(0, Wcm); ax.set_ylim(0, Hcm); ax.axis('off'); ax.set_aspect('equal', anchor='W')
    if row == 0:
        bokstav(ax, 'a', f'{len(idx)} av dei {n}, jamt over tid; ryggen løfta {LOFT} cm', y=1.04)

# b: alle over kvarandre: silhuett og omhylling, over og under setet
def tettleik(L):
    return np.mean(np.array(L, np.float32), 0)
cw = 0.205; sc = cw * SIDE[0] / SIDE[1] / 120        # 120 cm breitt utsnitt
y_u = 0.225; y_o = y_u + HU * sc + 0.03
for j, (LU, LO, namn) in enumerate([(U_cm, O_cm, 'silhuett'), (U_h, O_h, 'omhylling')]):
    x0 = 0.075 + j * (cw + 0.015)
    for (Lx, Hh, y0) in [(LU, HU, y_u), (LO, HO, y_o)]:
        ax = fig.add_axes([x0, y0, cw, Hh * sc])
        ax.imshow(1 - np.clip(tettleik(Lx) * 1.4, 0, 1), cmap='gray', vmin=0, vmax=1, extent=[-WC / 2, WC / 2, 0, Hh])
        ax.set_xlim(-60, 60); ax.set_ylim(0, Hh); ax.axis('off')
        if Lx is LO:
            ax.text(0, HO + 2, namn, fontsize=8.5, style='italic', ha='center', va='bottom')
            if j == 0: bokstav(ax, 'b', '', x=-0.08, y=1.12)
fig.text(0.075 - 0.012, y_o + 30 * sc, 'over', fontsize=8, style='italic', rotation=90, ha='right', va='center')
fig.text(0.075 - 0.012, y_u + 30 * sc, 'under', fontsize=8, style='italic', rotation=90, ha='right', va='center')

# c: fordeling av parvise avstandar, silhuett og omhylling
bins = np.linspace(0, 1, 41)
for j, (A, B, namn, lu, lo) in enumerate([(Du, Do, 'silhuett', 'avstand_understell', 'avstand_rygg'),
                                          (Duh, Doh, 'omhylling', 'avstand_understell_omhyll', 'avstand_rygg_omhyll')]):
    axc = fig.add_axes([0.58, 0.405 - j * 0.15, 0.345, 0.1])
    axc.hist(A[iu], bins, color='k', lw=0, density=True, label='under setet')
    axc.hist(B[iu], bins, histtype='step', color='k', lw=0.8, density=True, label='over setet')
    for v in (res[lu], res[lo]):
        axc.axvline(v, color='k', lw=0.5, ls=(0, (2, 2)))
    axc.text(0.0, 1.0, f'{namn}: {nk(res[lu])} / {nk(res[lo])}', transform=axc.transAxes, fontsize=8.5, style='italic', va='bottom')
    axc.set_yticks([]); axc.spines['left'].set_visible(False); axc.set_xlim(0, 1)
    axc.set_xticks([0, 0.5, 1]); axc.set_xticklabels(['0', '0,5', '1'])
    if j == 0:
        axc.legend(fontsize=7.5, loc='upper left', bbox_to_anchor=(0, 0.92), handlelength=1.2)
        bokstav(axc, 'c', '', x=-0.08, y=1.12)
    else:
        axc.set_xlabel('ulikskap mellom to stolar, 1 − IoU i rett cm')

fig.text(0.075, 0.17,
         f'Føreseiinga i notatet slo feil. Målt på silhuetten er understella like ulike som ryggane '
         f'({nk(res["avstand_understell"])} mot {nk(res["avstand_rygg"])}, {tal(len(iu[0]))} par):\n'
         f'bein, sprosser og sarg ber ornament dei òg. Det som er halde, er rommet under setet. Omhyllinga '
         f'(konveks, lagd til etter at\nføreseiinga slo feil) er {nk(res["avstand_understell_omhyll"])} ulik under setet og '
         f'{nk(res["avstand_rygg_omhyll"])} over. Stil (10 nærmaste) treffer {nk(100 * res["reinleik_rygg"], 0)} % på ryggen, '
         f'{nk(100 * res["reinleik_understell"], 0)} % på understellet,\ntilfeldig {nk(100 * sjanse, 0)} %. '
         f'Kroppen held måla, ikkje delen: 6.6721 gjeld aksar, ikkje ein halvdel av stolen.',
         fontsize=8.5, va='top', linespacing=1.45)
lagre(fig, 'b_kutt')
