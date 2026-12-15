"""Plate B: 400 køyr lagde over kvarandre. Kvar i rom og tid klumpinga sit, og kor stor ho er."""
from felles import *
D = last_dump(50)
NB = 40
def kart(o):
    """Snitt over køyr av (indre celle har same type som båe naboar) minus eksakt sjanse, per tidsbin og plass."""
    S = np.zeros((NB, 50)); C = np.zeros((NB, 1))
    for r in o['runs']:
        L = r['L']; T = len(L) - 1; N = L.shape[1]
        n1 = L[0].sum(); n0 = N - n1
        p = (n0 * (n0 - 1) * (n0 - 2) + n1 * (n1 - 1) * (n1 - 2)) / (N * (N - 1) * (N - 2))
        ind = np.zeros_like(L, float); ind[:, 1:-1] = (L[:, :-2] == L[:, 1:-1]) & (L[:, 2:] == L[:, 1:-1])
        ind[:, 1:-1] -= p
        b = np.minimum((np.arange(T + 1) / max(T, 1) * NB).astype(int), NB - 1)
        for bi in range(NB):
            m = b == bi
            if m.any(): S[bi] += ind[m].mean(0); C[bi] += 1
    K = S / np.maximum(C, 1); K[:, [0, -1]] = 0
    return K
def bane(o, nb=60):
    out = []
    for r in o['runs']:
        L = r['L']; T = len(L) - 1; k = np.array([agg(l) for l in L]) - r['ch']
        out.append(np.interp(np.linspace(0, 1, nb), np.linspace(0, 1, T + 1), k))
    return np.array(out)
fig = side('B')
overskrift(fig, 0.93, '400 køyr lagde over kvarandre', 'dei same blandingane, alle køyr på ein gong')
xs = [0.075, 0.365, 0.655]; w = 0.27
res = {}
kartar = {k: kart(o) for k, o in D.items()}; vmax = max(K.max() for K in kartar.values())
for k, (key, o) in enumerate(D.items()):
    K = kartar[key]
    ax = fig.add_axes([xs[k], 0.585, w, 0.215])
    ax.imshow(np.clip(K / vmax, 0, 1), cmap='gray_r', vmin=0, vmax=1, aspect='auto', interpolation='bilinear')
    ax.contour(K, levels=[vmax * 0.5], colors='k', linewidths=0.5)
    ax.set_xticks([0.5, 48.5]); ax.set_xticklabels(['1', '50'], family=MONO, fontsize=6.5)
    ax.set_yticks([0, NB - 1]); ax.set_yticklabels(['start', 'slutt'] if k == 0 else ['', ''], fontsize=7, style='italic')
    ax.spines[:].set_visible(True); ax.spines[:].set_linewidth(0.4)
    ax.text(0, 1.035, NAMN[key], transform=ax.transAxes, ha='left', va='bottom', fontsize=11, fontweight='bold')
    ax.set_xlabel('plass i rekkja', fontsize=7.5, labelpad=1)
    if k == 0: ax.annotate('a', (-0.02, 1.135), xycoords='axes fraction', fontsize=11, fontweight='bold', ha='right', va='bottom'); \
               ax.annotate('svart = cella har same type som båe naboane oftare enn sjansen; strek = halvparten av det høgaste', (0, 1.135), xycoords='axes fraction', xytext=(4, 0), textcoords='offset points', fontsize=10, style='italic', va='bottom')
    # b: banene
    B = bane(o); m = B.mean(0)
    axb = fig.add_axes([xs[k], 0.395, w, 0.12])
    t = np.linspace(0, 1, B.shape[1])
    for row in B: axb.plot(t, row * 100, color='k', lw=0.25, alpha=0.035)
    axb.plot(t, m * 100, color='white', lw=2.4); axb.plot(t, m * 100, color='k', lw=1.1)
    axb.axhline(0, color='k', lw=0.5, ls=(0, (1, 1.5)))
    axb.set_ylim(-25, 35); axb.set_xlim(0, 1); axb.set_xticks([0, 1]); axb.set_xticklabels(['0', '1'], family=MONO, fontsize=6.5)
    if k == 1: axb.set_xlabel('del av køyret', fontsize=7.5, labelpad=1)
    if k: axb.set_yticklabels([])
    else: axb.set_ylabel('poeng over sjansen', fontsize=7.5)
    if k == 0: bokstav(axb, 'b', 'klumping over tida i kvart køyr (tynt) og i snitt (tjukt)', y=1.06)
    res[key] = dict(E=o['E'], topp=float(m.max()))
# c: fordeling av snitt per køyr, éi rad per blanding
bins = np.arange(-8, 20, 1)
for k, (key, o) in enumerate(D.items()):
    axc = fig.add_axes([0.075, 0.285 - k * 0.046, 0.85, 0.036])
    ex = np.array([r['ex'] for r in o['runs']]) * 100
    axc.hist(ex, bins=bins, histtype='stepfilled', color='white' if k == 0 else 'k', edgecolor='k', lw=0.6)
    axc.axvline(0, color='k', lw=0.5, ls=(0, (1, 1.5)))
    axc.plot([o['E'] * 100] * 2, [0, 75], color='white' if k else 'k', lw=0.9)
    axc.set_xlim(-8, 19); axc.set_ylim(0, 75); axc.set_yticks([])
    axc.spines['left'].set_visible(False)
    axc.text(18.8, 70, f'{NAMN[key]}: {nk(o["E"]*100)}', ha='right', va='top', fontsize=8, style='italic')
    if k < 2: axc.set_xticklabels([])
    else: axc.set_xlabel('snitt over køyret, poeng over sjansen'); axc.set_xticks(range(-5, 20, 5))
    if k == 0: bokstav(axc, 'c', 'kvart køyr er eitt tal; strek = snittet over 400', y=1.12)
brodtekst(fig, 0.14, 'Klumpinga er ikkje spreidd jamt. Hjå boble og utval sit ho fyrst heilt til venstre, der utvalcellene hoppar inn, og vandrar så mot høgre. Hjå boble og innsetjing følgjer ho ein front frå venstre mot høgre medan venstresida vert sortert. Når alt står i rekkje, er ho nesten borte, for då gjev tala plassen til kvar type, og tala vart delte ut tilfeldig. Med berre ulik etikett finst inga klumping.')
lagre(fig, 'b_overlag'); json.dump(res, open(FIG / 'b_resultat.json', 'w'))
print(res)
