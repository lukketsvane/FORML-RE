"""Plate F: Stolen i røyret (2.201). Når kjem materialet inn, og når skil forma seg frå trestolane på same tid?"""
import json, numpy as np
from sklearn.metrics import pairwise_distances
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, X = z['ids'], z['X']
d = META.set_index('id').loc[ids].reset_index()
n = len(d); aar = d.aar.values.astype(float)
mat = d.materialar.fillna('').str.lower()
TRE = r'eik|bøk|furu|mahogni|nøttetre|bjørk|\btre\b|\bask\b|\balm\b|lønn|teak|palisander|ibenholt|buksbom|lind|pæretre|gran|løvtre|\bor\b|finer|bambus|rotting|palme|sponplate'
MET = r'stål|jern|aluminium|metall'
PLA = r'plast|polypropylen|glasfiber|polyetylen|polyamid|polykarbonat|melamin|polyuretan'
tre, met, pla = (mat.str.contains(p).values for p in (TRE, MET, PLA))
kf = mat.str.contains('kryssfiner').values
grupper = {'metall': met & ~tre & ~pla,                 # berande metall: metall utan tre og plast
           'kryssfiner': kf & ~met & ~pla}
treonly = tre & ~met & ~pla & ~kf
D = pairwise_distances(X); np.fill_diagonal(D, np.inf)
VIN, K = 25, 5
def avvik(i):
    ref = np.where(treonly & (np.abs(aar - aar[i]) <= VIN))[0]
    ref = ref[ref != i]
    return np.sort(D[i, ref])[:K].mean() if len(ref) >= K else np.nan
av = np.array([avvik(i) for i in range(n)])
# terskel: 95-persentilen for trestolar i same tidsvindauge
def terskel(t):
    w = treonly & (np.abs(aar - t) <= VIN) & np.isfinite(av)
    return np.percentile(av[w], 95) if w.sum() >= 20 else np.nan
ratio = np.array([av[i] / terskel(aar[i]) if np.isfinite(av[i]) else np.nan for i in range(n)])
res = {}
for gnamn, m in grupper.items():
    ix = np.where(m & np.isfinite(ratio))[0]; ix = ix[np.argsort(aar[ix])]
    fyrst = float(aar[ix[0]])
    # første 25-årsbolk der medianen av gruppa ligg over terskelen
    bolk = (np.floor(aar[ix] / 25) * 25)
    form_aar = None
    for b in np.unique(bolk):
        w = ix[bolk == b]
        if len(w) >= 3 and np.median(ratio[w]) > 1:
            form_aar = float(b); break
    res[gnamn] = dict(n=int(len(ix)), fyrste_aar=fyrst, form_aar=form_aar,
                      etterslep=(form_aar - fyrst) if form_aar else None,
                      del_over_for_1900=float(np.mean(ratio[ix][aar[ix] < 1900] > 1)) if (aar[ix] < 1900).any() else None,
                      del_over_etter_1925=float(np.mean(ratio[ix][aar[ix] >= 1925] > 1)))
res['tre_over_terskel'] = float(np.nanmean(ratio[treonly] > 1))
res['metall_som_komponent_fyrst'] = float(aar[met].min())
# etterpå (ikkje i notatet): avstand til dei gamle trestolane (før 1850)
gamle = np.where(treonly & (aar < 1850))[0]
ao = np.array([np.sort(D[i, gamle[gamle != i]])[:K].mean() for i in range(n)])
ratio_g = ao / np.percentile(ao[gamle], 95)
plast = pla & ~tre
kurver = {}
for nm, m in [('tre', treonly), ('metall', grupper['metall']), ('kryssfiner', grupper['kryssfiner']), ('plast', plast)]:
    kurver[nm] = [(b + 12.5, float(np.median(ratio_g[m & (aar >= b) & (aar < b + 25)])), float(np.mean(ratio_g[m & (aar >= b) & (aar < b + 25)] > 1)))
                  for b in range(1700, 2025, 25) if (m & (aar >= b) & (aar < b + 25)).sum() >= 3]
res['mot_gamle_tre'] = kurver
json.dump(res, open(FIG / 'f_resultat.json', 'w'), indent=1, ensure_ascii=False)
print({k: v for k, v in res.items() if k != 'mot_gamle_tre'})

# ================= plate =================
fig = side('Stolatlas', 'F')
overskrift(fig, 0.93, 'Stolen i røyret', 'når materialet kjem, og når forma flyttar seg')
A0, A1 = 1720, 2030
rng = np.random.default_rng(SEED)
Y0, Y1 = 0.2, 2.2
def panel(ax, verdi, tittel, b):
    PXx, PXy = 3.2, 260.0
    L = lerret(int((A1 - A0) * PXx), int((Y1 - Y0) * PXy))
    ix = np.where(grupper['metall'] & np.isfinite(verdi) & (aar >= A0))[0]
    tw = np.where(treonly & np.isfinite(verdi) & (aar >= A0))[0]
    for i in ix:
        r = d.iloc[i]; mm = snu(sil(r.id), r.cx)
        lim(L, mm, (aar[i] - A0) * PXx, (Y1 - np.clip(verdi[i], Y0 + 0.06, Y1 - 0.06)) * PXy, 0.11 * PXy, anker='midt')
    ax.scatter(aar[tw] + rng.uniform(-2, 2, len(tw)), np.clip(verdi[tw], Y0, Y1), s=1.3, c='0.6', lw=0, zorder=0)
    vis_a(ax, L, extent=[A0, A1, Y0, Y1], zorder=2); ax.set_aspect('auto')
    ax.axhline(1, color='k', lw=0.5, ls=(0, (3, 2)), zorder=1)
    ax.set_xlim(A0, A1); ax.set_ylim(Y0, Y1)
    ax.set_yticks([0.5, 1, 1.5, 2]); ax.set_yticklabels(['0,5', '1', '1,5', '2'])
    bokstav(ax, b, tittel, y=1.03)
ax = fig.add_axes([0.11, 0.655, 0.815, 0.19])
panel(ax, ratio, f'metall mot trestolane på same tid (±{VIN} år), som i notatet', 'a')
ax.set_ylabel('avstand / 95 % av tre', fontsize=8)
ax.text(2025, 2.1, f'over linja: metall {nk(100 * res["metall"]["del_over_etter_1925"], 0)} %, tre {nk(100 * res["tre_over_terskel"], 0)} %',
        fontsize=7.5, ha='right', va='top', style='italic')
ax = fig.add_axes([0.11, 0.395, 0.815, 0.19])
panel(ax, ratio_g, 'mot dei gamle trestolane (før 1850), lagt til etterpå', 'b')
ax.set_ylabel('avstand / 95 % av tre', fontsize=8)
stil_k = {'tre': dict(lw=0.8, ls='-'), 'metall': dict(lw=1.8, ls='-'), 'kryssfiner': dict(lw=0.9, ls=(0, (3, 1.5))), 'plast': dict(lw=0.9, ls=(0, (1, 1.2)))}
ende = []
for nm, kv in kurver.items():
    xs_, ys_ = [k[0] for k in kv if k[0] >= A0], [k[1] for k in kv if k[0] >= A0]
    ax.plot(xs_, ys_, color='k', zorder=3, **stil_k[nm]); ende.append((ys_[-1], nm, xs_[-1]))
ende.sort()
for j, (yv, nm, xv) in enumerate(ende):
    ax.text(2017, 0.55 + j * 0.16, nm, fontsize=7, va='center', style='italic')
    ax.plot([xv, 2016], [yv, 0.55 + j * 0.16], color='k', lw=0.3)
for nm, t in [('Tula', 1750), ('støypejern', 1835)]:
    pass
ax.set_xlabel('år')

# c: same materiale, to hundreår, med nærmaste trestol frå same tid
cand = np.where(grupper['metall'])[0]; cand = cand[np.argsort(aar[cand])]
tidleg, seint = cand[0], [i for i in cand if aar[i] >= 1925][1]
def naer_tre(i):
    w = np.where(treonly & (np.abs(aar - aar[i]) <= VIN))[0]
    return w[np.argmin(D[i, w])]
axc = fig.add_axes([0.075, 0.13, 0.85, 0.16])
PXc = 5.0
Lc = lerret(int(560 * PXc), int(150 * PXc))
xs = [55, 160, 345, 450]
lab = []
for (i, x0) in zip([tidleg, naer_tre(tidleg), seint, naer_tre(seint)], xs):
    r = d.iloc[i]; mm = snu(sil(r.id), r.cx)
    lim(Lc, mm, x0 * PXc, 148 * PXc, 130 * PXc)
    lab.append((x0, f'{aar[i]:.0f}', 'metall' if i in (tidleg, seint) else 'tre'))
vis(axc, Lc, extent=[0, 560, 0, 150]); axc.axis('off'); axc.set_aspect('equal', anchor='W')
for x0, a_, m_ in lab:
    axc.text(x0, -6, f'{a_} · {m_}', fontsize=7.5, ha='center', va='top', family=MONO)
axc.text(107, 158, 'metall i trestolen si form', fontsize=8.5, ha='center', style='italic')
axc.text(397, 158, 'røyret og nærmaste trestol same år', fontsize=8.5, ha='center', style='italic')
bokstav(axc, 'c', 'den første berande metallstolen og den andre etter 1925, kvar med nærmaste trestol', y=1.14)
mr = res['metall']
fig.text(0.075, 0.085,
         f'Føreseiinga slo feil. Metallet ber stolen frå {mr["fyrste_aar"]:.0f} (beslag frå {res["metall_som_komponent_fyrst"]:.0f}), men metallstolane vert aldri '
         f'utliggjarar mot trestolane på\nsame tid. Kring 1925 flyttar heile feltet seg bort frå dei gamle trestolane, tre nesten like langt som metall, kryssfiner og plast.\n'
         f'Lesnad: forma kom ikkje med røyret, men med ein ny måte å sjå stolen på, og han galdt alle materiala same tiåret (2.201). Grå: trestolar.',
         fontsize=8.5, va='top', linespacing=1.45)
lagre(fig, 'f_royret')
