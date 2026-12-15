"""Plate A: Kva stolen held fast (6.672, 6.6721). Ekte silhuettar i rett cm; setehøgda frå katalogen som strek."""
import json, numpy as np
from scipy.stats import theilslopes
from felles import *

d = META[META.ok_cm & (META.sete_ok == 1)].copy()
d = d[d.sete < d.H - 8].sort_values('H').reset_index(drop=True)
n = len(d)
mad = lambda x: 1.4826 * np.median(np.abs(x - np.median(x))) / np.median(x)
sl = theilslopes(d.sete, d.H)
res = dict(n=n, sete_median=float(d.sete.median()), H_median=float(d.H.median()),
           spreiing_sete=float(mad(d.sete)), spreiing_topp=float(mad(d.H)), spreiing_rygg=float(mad(d.H - d.sete)),
           stiging=float(sl[0]), stiging_lo=float(sl[2]), stiging_hi=float(sl[3]),
           H_min=float(d.H.min()), H_max=float(d.H.max()))

fig = side('Stolatlas', 'A')
overskrift(fig, 0.93, 'Kva stolen held fast', f'{n} stolar med katalogført setehøgd, i rett storleik')

# ---- a: frise, 22 stolar trekte jamt etter totalhøgd, i to rader ----
K = 22
idx = np.unique(np.round(np.linspace(0, n - 1, K)).astype(int))
PX = 10.0                                   # px per cm
rader = [idx[:len(idx) // 2], idx[len(idx) // 2:]]
GAP = 4.0
def breidd(r):
    m = sil(r.id); return m.shape[1] * r.H / m.shape[0]
Wcm = max(sum(breidd(d.iloc[i]) + GAP for i in rr) for rr in rader) + GAP
for k, rr in enumerate(rader):
    Hcm = 155
    L = lerret(int(Wcm * PX), int(Hcm * PX))
    x = GAP; ticks = []
    for i in rr:
        r = d.iloc[i]; w = breidd(r)
        lim(L, snu(sil(r.id), r.cx), (x + w / 2) * PX, Hcm * PX - 1, r.H * PX)
        ticks.append((x + w / 2, w, r.sete, r.H, r.aar)); x += w + GAP
    ax = fig.add_axes([0.075, 0.735 - k * 0.135, 0.85, 0.125])
    vis(ax, L, extent=[0, Wcm, 0, Hcm])
    for xc, w, s_, h, aar in ticks:
        ax.plot([xc - w / 2 - 1.5, xc + w / 2 + 1.5], [s_, s_], color='white', lw=2.4, solid_capstyle='butt')
        ax.plot([xc - w / 2 - 1.5, xc + w / 2 + 1.5], [s_, s_], color='k', lw=0.9, solid_capstyle='butt')
        ax.text(xc, -6, f'{aar:.0f}', fontsize=6.5, ha='center', va='top', family=MONO)
    ax.axhline(0, color='k', lw=0.6)
    ax.set_xlim(0, Wcm); ax.set_ylim(0, Hcm)
    ax.set_xticks([]); ax.spines['bottom'].set_visible(False)
    ax.set_yticks([0, 45, 90, 135]); ax.set_ylabel('cm')
    ax.set_aspect('equal', anchor='W')
    if k == 0:
        bokstav(ax, 'a', f'{len(idx)} av dei {n}, frå lågast til høgast; streken er setehøgda i katalogen', y=1.06)

# ---- b: alle over kvarandre ----
PX2 = 6.0
Wb, Hb = int(150 * PX2), int(160 * PX2)
D = np.zeros((Hb, Wb), np.float32)
for _, r in d.iterrows():
    m = snu(sil(r.id), r.cx).astype(np.float32)
    hpx = r.H * PX2
    T = lerret(Wb, Hb)
    lim(T, m, Wb / 2, Hb - 1, hpx)
    D += T
D /= n
HB = 0.52 * SIDE[0] / SIDE[1] * 160 / 150
axb = fig.add_axes([0.075, 0.555 - HB, 0.52, HB])
axb.imshow(1 - np.clip(D * 1.6, 0, 1), cmap='gray', vmin=0, vmax=1, extent=[-75, 75, 0, 160], interpolation='antialiased')
axb.set_xlim(-75, 75); axb.set_ylim(0, 160)
axb.set_yticks([0, 45, 90, 135]); axb.set_ylabel('cm'); axb.set_xticks([])
axb.spines['bottom'].set_visible(False); axb.axhline(0, color='k', lw=0.6)
bokstav(axb, 'b', f'alle {n} lagde over kvarandre', y=1.02)

# ---- c: setehøgd og topphøgd på same cm-akse ----
axc = fig.add_axes([0.64, 0.555 - HB, 0.285, HB], sharey=axb)
bins = np.arange(0, 161, 2)
hs, _ = np.histogram(d.sete, bins); ht, _ = np.histogram(d.H, bins)
c = (bins[:-1] + bins[1:]) / 2
axc.barh(c, hs, height=1.8, color='k', lw=0)
axc.barh(c, ht, height=1.8, facecolor='none', edgecolor='k', lw=0.5)
axc.set_xlabel('stolar per 2 cm')
axc.tick_params(labelleft=False)
axc.text(hs.max() + 3, d.sete.median(), f'setet\nspreiing {nk(res["spreiing_sete"])}', fontsize=8.5, va='center', style='italic')
axc.text(ht.max() + 3, d.H.median() + 10, f'toppen\nspreiing {nk(res["spreiing_topp"])}', fontsize=8.5, va='center', style='italic')
axc.set_xlim(0, hs.max() * 1.55)
bokstav(axc, 'c', 'kvar setet og toppen ligg', y=1.02)

fig.text(0.075, 0.555 - HB - 0.055,
         f'Toppen spenner frå {res["H_min"]:.0f} til {res["H_max"]:.0f} cm; setet ligg att kring {res["sete_median"]:.0f} cm. '
         f'Når stolen er 10 cm høgare, er setet {nk(10 * res["stiging"], 1)} cm høgare\n'
         f'(Theil–Sen {nk(res["stiging"])}, 95 % [{nk(res["stiging_lo"])}–{nk(res["stiging_hi"])}]). Ein stol som voks som heilskap, ville gje 10 cm. '
         f'Spreiing = skalert MAD / median.\nNasjonalmuseet og V&A, katalogmål; silhuett frå museumsfoto, skalert etter totalhøgda.',
         fontsize=8.5, va='top', linespacing=1.45)
lagre(fig, 'a_held')
json.dump(res, open(FIG / 'a_resultat.json', 'w'), indent=1, ensure_ascii=False)
print(res)
