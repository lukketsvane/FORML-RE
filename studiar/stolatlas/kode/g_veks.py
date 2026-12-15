"""Plate G: Når stolen veks (2.2, 3.21). Beintjukkleik i cm mot totalhøgd i cm."""
import json, numpy as np, pandas as pd
from scipy.stats import theilslopes, spearmanr
from felles import *

d = META[META.ok_cm].copy().reset_index(drop=True)
mat = d.materialar.fillna('').str.lower()
TRE = r'eik|bøk|furu|mahogni|nøttetre|bjørk|\btre\b|\bask\b|\balm\b|lønn|teak|palisander|ibenholt|buksbom|lind|pæretre|gran|løvtre|\bor\b|finer|bambus|rotting|palme|sponplate'
MET = r'stål|jern|aluminium|metall'
PLA = r'plast|polypropylen|glasfiber|polyetylen|polyamid|polykarbonat|melamin|polyuretan'
tre, met, pla = (mat.str.contains(p).values for p in (TRE, MET, PLA))
d['mat'] = np.where(tre & ~met & ~pla, 'tre', np.where(met & ~tre & ~pla, 'metall', np.where(pla & ~tre, 'plast', 'blanda')))

def bein(r, lo=0.03, hi=0.15):
    """Median breidd på dei svarte segmenta i bandet 3–15 % av høgda over golvet, i cm. Tal på segment per rad."""
    m = sil(r.id); h, w = m.shape; s = h / r.H          # px per cm
    band = m[int(h * (1 - hi)):int(h * (1 - lo))]
    br, ns = [], []
    for row in band:
        x = np.r_[0, row.astype(np.int8), 0]; dx = np.diff(x)
        st, en = np.where(dx == 1)[0], np.where(dx == -1)[0]
        br += list(en - st); ns.append(len(st))
    if not br: return np.nan, 0
    return float(np.median(br) / s), int(np.median(ns))
# breidda er mælt på fullt oppløyste foto med delvis dekning i kantane (g_bein_hires.py); 512-silhuetten gav avrunding
hi = pd.read_csv(UT / 'bein_hires.csv')
d = d.merge(hi, on='id', how='left'); d['t'], d['ns'] = d.t_hi, d.ns_hi.fillna(0)
# berre stolar med bein: minst to segment i bandet og tynnare enn 15 cm
b = d[(d.ns >= 2) & (d.t < 15) & d.t.notna()].copy()
sl = theilslopes(np.log(b.t), np.log(b.H))
slt = theilslopes(np.log(b.t[b.mat == 'tre']), np.log(b.H[b.mat == 'tre']))
rho_aar = spearmanr(b.aar, b.t)
# etterpå: innan 50-årsbolkar (tida teken ut)
bb = b.copy(); bb['per'] = (bb.aar // 50) * 50; bb = bb.groupby('per').filter(lambda g: len(g) >= 15)
bb['yd'] = np.log(bb.t) - bb.groupby('per').t.transform(lambda v: np.log(v).mean())
bb['xd'] = np.log(bb.H) - bb.groupby('per').H.transform(lambda v: np.log(v).mean())
slw = theilslopes(bb.yd, bb.xd)
res = dict(stiging_innan=float(slw[0]), ki_innan=[float(slw[2]), float(slw[3])], n=int(len(b)), n_alle=int(len(d)), stiging=float(sl[0]), ki=[float(sl[2]), float(sl[3])],
           stiging_tre=float(slt[0]), ki_tre=[float(slt[2]), float(slt[3])],
           median_t={k: float(b.t[b.mat == k].median()) for k in ['tre', 'metall', 'plast', 'blanda']},
           n_mat={k: int((b.mat == k).sum()) for k in ['tre', 'metall', 'plast', 'blanda']},
           rho_aar=float(rho_aar[0]), H_q=[float(b.H.quantile(.1)), float(b.H.quantile(.9))],
           t_q={'lav': float(b.t[b.H <= b.H.quantile(.1)].median()), 'hog': float(b.t[b.H >= b.H.quantile(.9)].median())})
json.dump(res, open(FIG / 'g_resultat.json', 'w'), indent=1, ensure_ascii=False)
print(res)

# ================= plate =================
fig = side('Stolatlas', 'G')
overskrift(fig, 0.93, 'Når stolen veks', f'beintjukkleik mot høgd, {tal(len(b))} stolar med bein')

# a: låg og høg trestol i rett cm, med den låge dobla som omriss
tb = b[(b.mat == 'tre')]
lag = tb[(tb.H < tb.H.quantile(0.08))].sort_values('t').iloc[len(tb[(tb.H < tb.H.quantile(0.08))]) // 2]
hog = tb[(tb.H > tb.H.quantile(0.92))].sort_values('t').iloc[len(tb[(tb.H > tb.H.quantile(0.92))]) // 2]
fak = hog.H / lag.H
PX = 8.0
Wcm = 390; Hcm = 160
L = lerret(int(Wcm * PX), int(Hcm * PX))
from scipy.ndimage import binary_erosion
def teikn(r, x, scale=1.0, omriss=False):
    m = snu(sil(r.id), r.cx); hpx = r.H * scale * PX
    if omriss:
        T = lerret(L.shape[1], L.shape[0]); lim(T, m, x * PX, Hcm * PX - 1, hpx)
        mm = T > 0.5; edge = mm & ~binary_erosion(mm, iterations=3)
        L[edge] = 1.0
    else:
        lim(L, m, x * PX, Hcm * PX - 1, hpx)
    return m.shape[1] * hpx / m.shape[0] / PX
w1 = teikn(lag, 40)
w2 = teikn(lag, 40 + w1 / 2 + 20 + w1 * fak / 2, scale=fak, omriss=True)
x3 = 40 + w1 / 2 + 20 + w1 * fak + 25 + (hog.H / hog.H) * 0
w3 = teikn(hog, x3 + 40)
ax = fig.add_axes([0.075, 0.585, 0.85, 0.85 * SIDE[0] / SIDE[1] * Hcm / Wcm])
vis(ax, L, extent=[0, Wcm, 0, Hcm]); ax.set_xlim(0, Wcm); ax.set_ylim(0, Hcm)
ax.axis('off'); ax.axhline(0, color='k', lw=0.6)
x2 = 40 + w1 / 2 + 20 + w1 * fak / 2
for xc, r, lab, tt in [(40, lag, f'{lag.aar:.0f}', lag.t), (x2, lag, f'same × {nk(fak, 1)}', lag.t * fak), (x3 + 40, hog, f'{hog.aar:.0f}', hog.t)]:
    hh = r.H * (fak if lab.startswith('same') else 1)
    ax.text(xc, hh + 4, f'{hh:.0f} cm', fontsize=7.5, ha='center', family=MONO)
    ax.text(xc, -5, f'{lab}\nbein {nk(tt, 1)} cm', fontsize=7.5, ha='center', va='top', style='italic', linespacing=1.3)
bokstav(ax, 'a', 'ein låg stol, same stol forstørra, og ein høg stol', y=1.06)

# b: log-log
axb = fig.add_axes([0.11, 0.17, 0.42, 0.33])
for k, mk in [('tre', dict(s=4, facecolor='0.55', edgecolor='none')), ('blanda', dict(s=4, facecolor='0.55', edgecolor='none')),
              ('metall', dict(s=9, facecolor='none', edgecolor='k', lw=0.5)), ('plast', dict(s=9, marker='^', facecolor='none', edgecolor='k', lw=0.5))]:
    q = b[b.mat == k]; axb.scatter(q.H, q.t, **mk, label=k if k != 'blanda' else None)
H = np.linspace(b.H.min(), b.H.max(), 50)
H0, t0 = np.exp(np.median(np.log(b.H))), np.exp(np.median(np.log(b.t)))
axb.plot(H, t0 * (H / H0) ** 1, color='k', lw=0.6, ls=(0, (3, 2)))
axb.plot(H, np.exp(sl[1]) * H ** sl[0], color='k', lw=1.4)
axb.set_xscale('log'); axb.set_yscale('log')
for a_ in (axb.xaxis, axb.yaxis): a_.set_minor_formatter(matplotlib.ticker.NullFormatter())
axb.set_xticks([60, 80, 100, 140]); axb.set_xticklabels(['60', '80', '100', '140'])
axb.set_yticks([1, 2, 4, 8]); axb.set_yticklabels(['1', '2', '4', '8'])
axb.set_xlabel('totalhøgd, cm'); axb.set_ylabel('beintjukkleik, cm')
axb.text(H[-1], t0 * (H[-1] / H0) * 1.0, ' som\n forstørra', fontsize=7, style='italic', va='center')
axb.text(H[-1], np.exp(sl[1]) * H[-1] ** sl[0], f' {nk(sl[0])}', fontsize=7.5, family=MONO, va='center')
axb.legend(fontsize=7, loc='lower right', handletextpad=0.2, markerscale=1.2)
bokstav(axb, 'b', 'log-skala; strek = forstørra stol', y=1.03)

# c: tjukkleik etter materiale
axc = fig.add_axes([0.66, 0.17, 0.265, 0.33])
grp = ['tre', 'metall', 'plast']
for j, k in enumerate(grp):
    v = b.t[b.mat == k].values
    jit = np.random.default_rng(j).uniform(-0.18, 0.18, len(v))
    axc.scatter(j + jit, v, s=2.5, c='0.5', lw=0)
    q1, q2, q3 = np.percentile(v, [25, 50, 75])
    axc.plot([j - 0.3, j + 0.3], [q2, q2], color='k', lw=1.6)
    axc.plot([j, j], [q1, q3], color='k', lw=0.8)
    axc.text(j, 0.75, f'{len(v)}', fontsize=7, ha='center', style='italic')
axc.set_yscale('log'); axc.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
axc.set_yticks([1, 2, 4, 8]); axc.set_yticklabels(['1', '2', '4', '8']); axc.set_ylim(0.65, 15)
axc.set_xticks(range(3)); axc.set_xticklabels(grp, style='italic'); axc.set_xlim(-0.6, 2.6)
bokstav(axc, 'c', 'etter materiale', y=1.03)

fig.text(0.075, 0.115,
         f'Føreseiinga slo feil. Beinet veks med stolen: stiginga er {nk(sl[0])} (95 % [{nk(sl[2])}–{nk(sl[3])}]), meir enn ein forstørra stol (1). '
         f'Høge stolar er\noftast gamle, og gamle bein er tjukke; innan same 50 år er stiginga {nk(slw[0])} [{nk(slw[2])}–{nk(slw[3])}], framleis langt over 0,5. '
         f'Beinet følgjer\nproporsjonen, ikkje kroppen. Materialet flyttar nivået (tre {nk(res["median_t"]["tre"], 1)} cm, metall {nk(res["median_t"]["metall"], 1)} cm), '
         f'men held ikkje tjukkleiken fast.\nUlikt helleristingane, der streken berre vart 14 % breiare når skipet var dobbelt så langt. '
         f'Mål: breidda på beina\n3–15 % over golvet, i fullt oppløyst foto, skalert med katalogført høgd.',
         fontsize=8.5, va='top', linespacing=1.45)
lagre(fig, 'g_veks')
