"""Plansjane til del to: kontakt og parametrar (L5, L6) og registratoren (L7). Svart blekk."""
import pickle, json
from felles import *
from l_del2 import MS, DOBS
import matplotlib.gridspec as gs

R2 = pickle.load(open(CACHE / 'l_del2.pkl', 'rb')); AV = json.load(open(UT / 'l_data_resultat.json'))['aust_vest']
R7 = json.load(open(UT / 'l7_resultat.json'))
STIL = {'sverm': dict(marker='o', mfc='k', ls='-', lw=1.3), 'innstiging': dict(marker='s', mfc='w', ls=(0, (1, 1.5)), lw=0.9)}

def l5():
    fig = plt.figure(figsize=(TW, 6.6))
    g = gs.GridSpec(2, 2, height_ratios=[1, 1.15], hspace=0.5, wspace=0.34, left=0.11, right=0.97, top=0.94, bottom=0.08)
    x = np.array([3e-5] + MS[1:])                                 # m = 0 vert vist lengst til venstre
    ax, ax2 = fig.add_subplot(g[0, 0]), fig.add_subplot(g[0, 1])
    for l, st in STIL.items():
        d = R2['l5'][l]['d']; c = R2['l5'][l]['snitt']; xo = x * (1.12 if l == 'innstiging' else 1 / 1.12)
        ax.vlines(xo, np.percentile(d, 5, 1), np.percentile(d, 95, 1), color='k', lw=0.5)
        ax.plot(xo, np.median(d, 1), color='k', ms=4.5, mew=0.7, label=l, **st)
        ax2.plot(xo, c[:, :, 1].mean(1), color='k', ms=4.5, mew=0.7, label=l, **st)
    ax.axhline(DOBS, color='k', lw=1.2); ax.text(4e-5, DOBS * 0.8, 'aust mot vest i atlaset', fontsize=7.5, va='top')
    for v in AV['ki']: ax.axhline(v, color='k', lw=0.4, ls=(0, (1, 1.5)))
    ax.set_yscale('log'); ax.set_ylim(0.003, 0.6); ax.set_yticks([0.003, 0.01, 0.03, 0.1, 0.3]); ax.set_yticklabels(['0,003', '0,01', '0,03', '0,1', '0,3'])
    ax2.axhline(0.24, color='k', lw=1.2); ax2.text(4e-5, 0.25, 'atlaset', fontsize=7.5, va='bottom'); ax2.set_ylim(0, 0.3); komma(ax2, x=False)
    for a in (ax, ax2):
        a.set_xscale('log'); a.set_xticks([3e-5, 1e-4, 1e-3, 1e-2, 1e-1]); a.set_xticklabels(['0', '1/10 000', '1/1 000', '1/100', '1/10'], fontsize=8); a.minorticks_off()
        a.set_xlabel('del av skipa kopierte frå den andre kysten')
    ax.set_ylabel('avstand mellom kystane'); ax2.set_ylabel('stamnreising, snitt'); ax2.legend(fontsize=7.5, loc='lower right', handlelength=3)
    bokstav(ax, 'a', 'Kontakt gjer kystane like', x=-0.22, y=1.06); bokstav(ax2, 'b', 'men ikkje til hjørnet', x=-0.22, y=1.06)
    ax = fig.add_subplot(g[1, :]); L = R2['l6']; mk = {0.0: dict(marker='o', mfc='w'), 0.0015: dict(marker='o', mfc='k'), 0.003: dict(marker='^', mfc='w')}
    ax.add_patch(plt.Rectangle((0.215, 5), 0.05, 95, fill=False, lw=0.6, ls=(0, (3, 2)), color='k'))
    ax.text(0.24, 60, 'atlaset', ha='center', va='center', fontsize=8)
    for h in (0.0, 0.0015, 0.003):
        pts = [(e['rho_snitt'], 100 * e['del_under'], e['r']) for e in L if e['hand'] == h]
        for rr, pp, r in pts: ax.plot(rr, max(pp, 0.15), ls='none', color='k', ms=3 + 1.5 * np.log2(r / 10), mew=0.6, **mk[h])
        ax.plot([], [], ls='none', color='k', ms=5, mew=0.6, label=f'hand {nk(h, 4).rstrip("0").rstrip(",") if h else "0"}', **mk[h])
    ax.set_yscale('log'); ax.set_ylim(0.1, 100); ax.set_yticks([0.15, 1, 5, 20, 100]); ax.set_yticklabels(['0', '1', '5', '20', '100']); ax.minorticks_off()
    ax.set_xlim(0, 0.33); komma(ax, y=False); ax.set_xlabel('stamnreising, snitt over 24 kystar'); ax.set_ylabel('% par like nær som aust og vest')
    ax.legend(fontsize=7.5, loc='upper left', ncol=3); ax.text(0.005, 40, 'større merke: lyskjegle 10, 25, 50 og 100 km', ha='left', va='center', fontsize=7.5)
    bokstav(ax, 'c', 'Svermen i 36 parameterkombinasjonar', x=-0.09, y=1.04)
    lagre(fig, 'l5-kontakt')

def l7():
    fig = plt.figure(figsize=(TW, 3.3)); g = gs.GridSpec(1, 2, width_ratios=[1.5, 1], wspace=0.3, left=0.1, right=0.98, top=0.86, bottom=0.25)
    ax = fig.add_subplot(g[0]); n = len(R7['avstand']); xs = np.arange(n)
    ax.vlines(xs, R7['avstand_ki'][0], R7['avstand_ki'][1], color='k', lw=0.6); ax.plot(xs, R7['avstand'], 'ko', ms=4.5, mfc='k')
    ax.axhline(1, color='k', lw=0.4, ls=(0, (1, 2))); ax.set_xticks(xs)
    ax.set_xticklabels(['<1', '1–2', '2–5', '5–10', '10–\n20', '20–\n50', '50–\n100', '100–\n200', '>200'], fontsize=7.5, rotation=0)
    ax.set_xlabel('avstand mellom berga, km'); ax.set_ylabel('ulikskap mot alle par'); ax.set_ylim(0, 2.1); komma(ax, x=False)
    bokstav(ax, 'a', 'Avstanden', x=-0.14, y=1.06)
    ax = fig.add_subplot(g[1]); n = len(R7['bolk_alle']); xs = np.arange(n)
    for k, (key, mf, off) in enumerate([('bolk_alle', 'w', -0.12), ('bolk_over_20km', 'k', 0.12)]):
        ax.vlines(xs + off, R7[key + '_ki'][0], R7[key + '_ki'][1], color='k', lw=0.6)
        ax.plot(xs + off, R7[key], 'kD', ms=4, mfc=mf, mew=0.7, ls='none', label='alle par' if k == 0 else 'over 20 km')
    ax.axhline(1, color='k', lw=0.4, ls=(0, (1, 2))); ax.set_xticks(xs); ax.set_xticklabels(['<50', '50–\n200', '200–\n1000', '1000–\n5000', '>5000'], fontsize=7.5)
    ax.set_xlabel('avstand i kjelde-id (bolk)'); ax.set_ylim(0, 2.6); komma(ax, x=False); ax.legend(fontsize=7.5, loc='upper right')
    bokstav(ax, 'b', 'Bolken i arkivet', x=-0.22, y=1.06)
    lagre(fig, 'l7-registratoren')

if __name__ == '__main__':
    l5(); l7(); print('ok')
