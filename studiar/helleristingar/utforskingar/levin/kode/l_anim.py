"""Animasjon: ryggline-kymogramma for kniven og pulsen veks nedover, steg for steg, for dei fire lærene."""
from l_figurar import *
from matplotlib.animation import PillowWriter

K, Pu = R['kniven'], R['pulsen']
rader = [('kniven', [np.r_[[K[l]['spor']['m0']], K[l]['spor']['prof']] for l in LAERER], [K[l]['spor']['x'] for l in LAERER], 'skore bort'),
         ('pulsen, dose 0,4', [Pu[l]['spor'][0.4]['prof'] for l in LAERER], [Pu[l]['spor'][0.4]['x'] for l in LAERER], 'puls')]
N = max(len(p) for _, pp, _, _ in rader for p in pp)
fig, axs = plt.subplots(2, 4, figsize=(8, 7.2), gridspec_kw=dict(hspace=0.18, wspace=0.06, left=0.05, right=0.99, top=0.93, bottom=0.02))
wr = PillowWriter(fps=6)
with wr.saving(fig, str(UT / 'l-kniv-og-puls.gif'), dpi=90):
    for i in list(range(1, N + 1)) + [N] * 12:
        for r, (nm, pp, xx, tk) in enumerate(rader):
            for j, l in enumerate(LAERER):
                ax = axs[r, j]; ax.clear(); n = len(pp[j])
                rygg(ax, xx[j], pp[j][:min(i, n)], merk=(0, 1), tekst=tk if j == 0 else None)
                ax.set_ylim(-(N - 1) - 0.6, 3.6)
                if r == 0: ax.set_title(NAMN[l], fontsize=11, pad=12)
                if j == 0: ax.text(-0.02, 1.0, nm, transform=ax.transAxes, rotation=90, ha='right', va='top', fontsize=10)
        [t.remove() for t in fig.texts]; fig.text(0.99, 0.005, f'steg {10 * (i - 1)}', ha='right', va='bottom', fontsize=9, family='DejaVu Sans Mono')
        wr.grab_frame()
print('gif ok')
