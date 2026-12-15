"""U3 figur og animasjon: tre lærer i maskina."""
import sys, json; sys.path.insert(0, '/home/claude/utf')
from felles import *
from u3_tre_laerer import KE, RE, LO, HI, BAAT_A, BAAT_B, FSTJ, P
from matplotlib.lines import Line2D
res = json.load(open(UT / 'u3_resultat.json')); DOME = np.load(CACHE / 'u3_dome.npy', allow_pickle=True)[0]
LAERER = ['sverm', 'attraksjon', 'innstiging']
def rom(ax, lab=True):
    ax.set_xlim(KE[0], KE[-1]); ax.set_ylim(RE[0], RE[-1]); komma(ax)
    ax.set_xticks([-0.1, 0, 0.1, 0.2]); ax.set_yticks([0, 0.25, 0.5])
    if lab: ax.set_xlabel(r'kjølboge $\kappa$', labelpad=1)
def merke(ax, l):
    if l == 'attraksjon':
        ax.plot(*BAAT_A, marker='^', ms=8, mfc='k', mec='w', mew=0.8, zorder=5); ax.plot(*BAAT_B, marker='^', ms=8, mfc='w', mec='k', mew=1.0, zorder=5)
    if l == 'innstiging': ax.plot(*FSTJ, marker='*', ms=12, mfc='w', mec='k', mew=1.0, zorder=5)
def prikkar(ax, A, B, s=3):
    ax.scatter(B[:, 0], B[:, 1], s=s, facecolors='none', edgecolors='k', linewidths=0.35, zorder=2)
    ax.scatter(A[:, 0], A[:, 1], s=s * 0.8, c='k', lw=0, zorder=3)

fig = plt.figure(figsize=(TW, 8.2))
gs = fig.add_gridspec(4, 6, height_ratios=[1.15, 0.02, 1.0, 1.05], hspace=0.78, wspace=0.9, left=0.11, right=0.95, top=0.93, bottom=0.03)
for k, l in enumerate(LAERER):
    ax = fig.add_subplot(gs[0, 2 * k:2 * k + 2]); F, pos, _ = DOME[l]; A = F['A'][-300:, 1:3]; B = F['B'][-300:, 1:3]
    rom(ax); prikkar(ax, A, B); merke(ax, l); ax.set_title(l, fontsize=10.5, loc='left', style='italic')
    if k == 0:
        ax.set_ylabel(r'stamnreising $\rho$')
        ax.text(-0.42, 1.2, 'a', transform=ax.transAxes, fontsize=12, fontweight='bold'); ax.text(-0.12, 1.2, 'Dei siste 300 figurane på kvar kyst når båtane er ulike', transform=ax.transAxes, fontsize=11)
leg = [Line2D([], [], ls='', marker='o', ms=3.5, mfc='k', mec='k', label='kyst A'), Line2D([], [], ls='', marker='o', ms=3.5, mfc='w', mec='k', label='kyst B'),
       Line2D([], [], ls='', marker='^', ms=6, mfc='k', mec='k', label='båt A'), Line2D([], [], ls='', marker='^', ms=6, mfc='w', mec='k', label='båt B'),
       Line2D([], [], ls='', marker='*', ms=8, mfc='w', mec='k', label='F*')]
fig.legend(handles=leg, loc='center', bbox_to_anchor=(0.53, 0.633), ncol=5, fontsize=8.5, handletextpad=0.2, columnspacing=1.0)
# b avstand mellom kystane
ax = fig.add_subplot(gs[2, 0:3]); y = {l: 2 - i for i, l in enumerate(LAERER)}
for l in LAERER:
    for ulike, dy, fc in ((True, 0.13, 'k'), (False, -0.13, 'w')):
        r = res[f'{l}_{"ulike" if ulike else "like"}']; ax.plot(r['avstand_AB_ki'], [y[l] + dy] * 2, color='k', lw=0.8)
        ax.plot(r['avstand_AB_median'], y[l] + dy, 'o', ms=5, mfc=fc, mec='k', mew=0.8, zorder=3)
ax.set_yticks(list(y.values())); ax.set_yticklabels(LAERER, style='italic'); ax.set_ylim(-0.6, 2.6); komma(ax, y=False)
ax.set_xlabel('avstand mellom kystane, del av romet'); ax.spines['left'].set_visible(False); ax.tick_params(axis='y', length=0)
ax.text(0.98, 0.04, 'svart: båtane ulike\nkvit: båtane like', transform=ax.transAxes, ha='right', va='bottom', fontsize=8.5)
pp = ax.get_position(); fig.text(0.015, pp.y1 + 0.03, 'b', fontsize=12, fontweight='bold'); fig.text(0.06, pp.y1 + 0.03, 'Berre ulike båtar skil lærene', fontsize=11)
# c ulikskap mot avstand langs kysten
ax = fig.add_subplot(gs[2, 3:6]); xb = np.array([2.5, 10, 22.5, 45, 90, 210]); ls = {'sverm': (0, (4, 2)), 'attraksjon': '-', 'innstiging': (0, (1, 1.5))}
for l in LAERER:
    r = res[f'{l}_ulike']; ax.plot(xb, r['kurve_median'], color='k', lw=1.2 if l != 'sverm' else 1.0, ls=ls[l], marker='o', ms=2.5, mfc='k')
    if l != 'innstiging': ax.text(230, r['kurve_median'][-1] + (-0.06 if l == 'attraksjon' else 0.02), 'attraksjon\n= innstiging' if l == 'attraksjon' else l, fontsize=8.5, va='center', ha='right', style='italic')
ax.axvline(P['r'], color='k', lw=0.4, ls=(0, (1, 2))); ax.text(P['r'] * 1.08, 0.30, f'lyskjegla\n{int(P["r"])} km', fontsize=8, va='top')
ax.set_xscale('log'); ax.set_xlim(1.8, 330); ax.set_xticks([3, 10, 30, 100, 300]); ax.set_xticklabels(['3', '10', '30', '100', '300'])
ax.set_ylim(0.1, 0.58); komma(ax, x=False); ax.set_xlabel('avstand langs kyst A, km'); ax.set_ylabel('ulikskap i form')
ax.text(-0.33, 1.12, 'c', transform=ax.transAxes, fontsize=12, fontweight='bold'); ax.text(-0.17, 1.12, 'Svermen fell av med avstanden', transform=ax.transAxes, fontsize=11)
# d tidsløp for attraksjon og innstiging
tider = [5, 30, 60, 125]                                # bilete kvart 4. steg: t = 20, 120, 240, 500
for rad, l in enumerate(['attraksjon', 'innstiging']):
    spor = DOME[l][2]
    sub = gs[3, :].subgridspec(2, 4, hspace=0.3, wspace=0.12)
    for c, ti in enumerate(tider):
        ax = fig.add_subplot(sub[rad, c]); fr = spor[ti - 1]; prikkar(ax, fr['A'][-120:], fr['B'][-120:], s=1.6); merke(ax, l)
        rom(ax, lab=False); ax.set_xticks([]); ax.set_yticks([]); ax.spines['left'].set_linewidth(0.4); ax.spines['bottom'].set_linewidth(0.4)
        if rad == 0: ax.set_title(f't = {ti * 4}', fontsize=8.5, family='DejaVu Sans Mono')
        if c == 0: ax.set_ylabel(l, fontsize=9, style='italic')
        if rad == 0 and c == 0:
            pp = ax.get_position(); fig.text(0.015, pp.y1 + 0.032, 'd', fontsize=12, fontweight='bold'); fig.text(0.06, pp.y1 + 0.032, 'Kystane skil lag når båtane er ulike, men ikkje under innstiging', fontsize=11)
lagre(fig, 'u3-tre-laerer')

# ---------- animasjon ----------
from matplotlib.animation import FuncAnimation, PillowWriter
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.7)); fig.subplots_adjust(left=0.07, right=0.98, bottom=0.17, top=0.83, wspace=0.28)
fig.suptitle('Tre lærer i maskina · to kystar utan kontakt, ulike båtar', fontsize=11, y=0.97)
def teikn(i):
    for ax, l in zip(axs, LAERER):
        ax.cla(); fr = DOME[l][2][i]; prikkar(ax, fr['A'][-150:], fr['B'][-150:], s=4); merke(ax, l); rom(ax)
        ax.set_title(l, fontsize=10, loc='left', style='italic'); ax.text(0.98, 0.96, f't = {(i + 1) * 4}', transform=ax.transAxes, ha='right', va='top', **MONO)
    axs[0].set_ylabel(r'stamnreising $\rho$')
ani = FuncAnimation(fig, teikn, frames=range(0, len(DOME['sverm'][2]), 1), interval=80)
ani.save(UT / 'u3-tre-laerer.gif', writer=PillowWriter(fps=12), dpi=110); plt.close(fig)
print('ok')
