"""Plate A: Femti tal på ei line. Eitt køyr per blanding: verdiar, typar, sortertheit og klumping."""
from felles import *
D = last_dump(50)
fig = side('A')
overskrift(fig, 0.93, 'Femti tal på ei line', 'eitt køyr per blanding, kvar rad er eitt steg, tida går nedover')
xs = [0.075, 0.365, 0.655]; w = 0.27
res = {}
for k, (key, o) in enumerate(D.items()):
    ex = np.array([r['ex'] for r in o['runs']]); med = np.median(ex)
    kand = [i for i, r in enumerate(o['runs']) if r['HV']]
    i = min(kand, key=lambda j: abs(o['runs'][j]['ex'] - med)); r = o['runs'][i]
    V, L = r['V'], r['L']; T = len(L) - 1; N = L.shape[1]
    res[key] = dict(run=i, T=T, ex=r['ex'])
    # a: verdiar og typar
    axv = fig.add_axes([xs[k], 0.44, w * 0.48, 0.385]); axt = fig.add_axes([xs[k] + w * 0.52, 0.44, w * 0.48, 0.385])
    axv.imshow(V, cmap='gray_r', vmin=1, vmax=N, aspect='auto', interpolation='nearest')
    axt.imshow(L, cmap='gray_r', vmin=0, vmax=1, aspect='auto', interpolation='nearest')
    for ax in (axv, axt):
        ax.set_xticks([]); ax.spines[:].set_visible(True); ax.spines[:].set_linewidth(0.4)
    axt.set_yticks([])
    axv.set_yticks([])
    axv.text(0.5, -0.025, 'verdi', transform=axv.transAxes, ha='center', va='top', fontsize=7.5, style='italic')
    axt.text(0.5, -0.025, 'type', transform=axt.transAxes, ha='center', va='top', fontsize=7.5, style='italic')
    dx = 11 if k == 0 else 0
    axv.annotate(NAMN[key], (0, 1.035), xycoords='axes fraction', xytext=(dx, 0), textcoords='offset points', ha='left', va='bottom', fontsize=11, fontweight='bold')
    axv.annotate(f'{T} steg', (0, 1.012), xycoords='axes fraction', xytext=(dx, 0), textcoords='offset points', ha='left', va='bottom', fontsize=6.5, family=MONO)
    if k == 0: axv.annotate('a', (0, 1.035), xycoords='axes fraction', fontsize=11, fontweight='bold', ha='left', va='bottom')
    # b: sortertheit, klumping, sjanse
    srt = (np.diff(V, axis=1) > 0).mean(1); kl = np.array([agg(l) for l in L])
    axc = fig.add_axes([xs[k], 0.25, w, 0.12])
    t = np.arange(T + 1)
    axc.plot(t, srt, color='k', lw=0.9); axc.plot(t, kl, color='k', lw=0.9, ls=(0, (3, 1.5)))
    axc.axhline(r['ch'], color='k', lw=0.6, ls=(0, (1, 1.5)))
    axc.fill_between(t, r['ch'], kl, where=kl > r['ch'], color='k', alpha=0.12, lw=0)
    axc.set_ylim(0, 1.02); axc.set_xlim(0, T); axc.set_yticks([0, 0.5, 1]); komma(axc, 'y', 1)
    axc.set_xticks([0, T]); axc.set_xticklabels(['0', str(T)], family=MONO, fontsize=6.5)
    axc.set_xlabel('steg', fontsize=7.5, labelpad=1)
    if k: axc.set_yticklabels([])
    if k == 0: bokstav(axc, 'b', 'sortertheit (heil), klumping (stipla), sjanse (prikka)', y=1.06)
    axc.text(0.98, 0.06, f'+{nk(r["ex"]*100)} poeng', transform=axc.transAxes, ha='right', va='bottom', fontsize=7.5, style='italic')
E = {k: o['E'] for k, o in D.items()}
brodtekst(fig, 0.175,
  f'Klumpinga stig midt i sorteringa og fell att når tala står i rekkje (grått felt: over sjansen). Ingen regel ber om det: '
  f'ei boblecelle byter med naboen, ei utvalcelle hoppar til staden ho siktar mot, ei innsetjingscelle ventar til venstresida er sortert. '
  f'Over 400 køyr ligg klumpinga {nk(E["b+s (Levin)"]*100)} poeng over sjansen for boble og utval og {nk(E["b+i (Levin)"]*100)} for boble og innsetjing; '
  f'typar som berre har ulik etikett, ligg {nk(E["b+b (berre etikett)"]*100)} over. Køyret er det med klumping nærast medianen av dei seks som er lagra i heilskap. '
  f'Regelverket følgjer Zhang, Goldstein og Levin (2024).')
lagre(fig, 'a_kymogram'); json.dump(res, open(FIG / 'a_resultat.json', 'w'))
print(res)
