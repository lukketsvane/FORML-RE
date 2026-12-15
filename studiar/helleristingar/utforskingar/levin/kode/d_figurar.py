"""Plansjar til «Det avgjerande»: d1-annan-baat og d2-styrke."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from l_figurar import profilar, skipspar
from l_modell import SP
from matplotlib.patches import FancyArrowPatch
G = pickle.load(open(CACHE / 'd1_grupper.pkl', 'rb')); t = 2.2
R1 = json.load(open(UT / 'd1_resultat.json')); RK = json.load(open(UT / 'd1_klassar.json')); R2 = json.load(open(UT / 'd2_resultat.json'))
LD = json.load(open(UT / 'l_data_resultat.json'))
NS = pickle.load(open(CACHE / 'd2_nordstrek.pkl', 'rb'))

def plansje1():
    fig = plt.figure(figsize=(TW, 9.0))
    # a: kva instrumentet ser
    rng = np.random.default_rng(3); rader = [('S bw', 'sør, kalkering'), ('S gn', 'sør, gniding'), ('N stein', 'nord, gniding')]
    for r, (g, lab) in enumerate(rader):
        X = G[(g, t)]['X']; k = rng.choice(len(X), 6, replace=False)
        for c, i in enumerate(k):
            ax = fig.add_axes([0.2 + c * 0.133, 0.895 - r * 0.042, 0.125, 0.038]); ax.imshow(1 - X[i][10:86], cmap='gray', vmin=0, vmax=1, interpolation='nearest'); ax.axis('off')
        fig.text(0.19, 0.914 - r * 0.042, lab, ha='right', va='center', fontsize=8.5)
    fig.text(0.02, 0.962, 'a', fontsize=12, fontweight='bold'); fig.text(0.06, 0.962, 'Same motiv, tre opptak: kalkeringa held stamnane, gnidinga mistar tuppane', fontsize=11)
    # b: medianskipa
    axL = fig.add_axes([0.04, 0.625, 0.44, 0.12]); axR = fig.add_axes([0.53, 0.625, 0.44, 0.12])
    skipspar(axL, [(G[('S bw', t)]['X'][:1500], '-', 'kalkering'), (G[('S gn', t)]['X'], '--', 'gniding')])
    skipspar(axR, [(G[('S gn', t)]['X'], '--', 'sør'), (G[('N stein', t)]['X'], '-', 'nord')])
    axL.legend(loc='lower center', bbox_to_anchor=(0.5, -0.32), ncol=2, fontsize=8.5, handlelength=2.5)
    axR.legend(loc='lower center', bbox_to_anchor=(0.5, -0.32), ncol=2, fontsize=8.5, handlelength=2.5)
    axL.set_title('Mediet: sør mot sør', fontsize=10); axR.set_title('Kysten: nord mot sør, begge gnidde', fontsize=10)
    fig.text(0.02, 0.79, 'b', fontsize=12, fontweight='bold'); fig.text(0.06, 0.79, 'Medianskip med kvartilar', fontsize=11)
    # c: κ–ρ
    ax = fig.add_axes([0.13, 0.32, 0.36, 0.22]); bokstav(ax, 'c', 'Hjørnet, gruppesnitt', x=-0.31, y=1.06)
    rng = np.random.default_rng(SEED + 61)
    def bs(f, s, n=600):
        us, inv = np.unique(s, return_inverse=True); gs = [f[inv == k] for k in range(len(us))]
        return np.array([np.concatenate([gs[k] for k in rng.integers(len(gs), size=len(gs))]).mean(0) for _ in range(n)])
    grp = [('S bw', 'o', 'sør kalk.', 'k'), ('S gn', 's', 'sør gn.', 'w'), ('S rti', '^', 'sør RTI', 'w'), ('N stein', 's', 'nord gn.', 'k'), ('N bronse rti', '^', 'nord RTI', 'k')]
    P = {}
    for g, mk, lab, fc in grp:
        f = np.c_[G[(g, t)]['kap'], G[(g, t)]['rho']]; b = bs(f, G[(g, t)]['site']); m = f.mean(0); P[g] = m
        lo, hi = np.percentile(b, [5, 95], axis=0)
        ax.plot([lo[0], hi[0]], [m[1], m[1]], 'k-', lw=0.6); ax.plot([m[0], m[0]], [lo[1], hi[1]], 'k-', lw=0.6)
        ax.plot(*m, mk, mfc=fc, mec='k', ms=6, mew=0.8, label=lab, zorder=5)
    fn = np.array(R2['nord_strek']['kap_rho']); ax.plot(*fn.mean(0), 'o', mfc='w', mec='k', ms=6, mew=0.8, label='nord kalk. (7)', zorder=5)
    ax.add_patch(FancyArrowPatch(P['S bw'], P['S gn'], arrowstyle='-|>', mutation_scale=9, lw=0.8, color='k', shrinkA=5, shrinkB=5))
    ax.text(*(P['S bw'] + P['S gn']) / 2 + np.array([-0.003, 0.0]), 'mediet', fontsize=8.5, ha='right')
    ax.annotate(f"kysten: d = {nk(R1['d']['N stein | S gn | 2.2']['d'], 3)}", xy=P['N stein'], xytext=(0.066, 0.208), fontsize=8.5, arrowprops=dict(arrowstyle='-', lw=0.5, color='k', shrinkB=6))
    ax.set_xlabel(r'kjølboge $\kappa$'); ax.set_ylabel(r'stamnreising $\rho$'); ax.set_xlim(0.02, 0.085); ax.set_ylim(0.15, 0.27); komma(ax)
    ax.legend(loc='upper left', bbox_to_anchor=(1.02, 1.0), fontsize=8, handletextpad=0.4, borderaxespad=0)
    # d: avstandar
    ax = fig.add_axes([0.32, 0.05, 0.64, 0.18]); bokstav(ax, 'd', 'Avstand mellom snitta, d (90 % KI, bootstrap over berg)', x=-0.4, y=1.07)
    d = R1['d']; rows = [
        ('sør: kalkering mot gniding', d['S gn | S bw | 2.2']), ('sør: kalkering mot RTI', d['S rti | S bw | 2.2']),
        ('nord mot sør, gniding', d['N stein | S gn | 2.2']), ('nord mot sør, RTI', d['N bronse rti | S rti | 2.2']),
        ('aust mot vest, kalkering', dict(d=LD['aust_vest']['d'], ki=LD['aust_vest']['ki'])),
        ('nord kalk. (7) mot sør', R2['nord_strek']['d'])]
    for i, (lab, v) in enumerate(rows):
        y = -i; ax.plot(v['ki'], [y, y], 'k-', lw=0.8); ax.plot(v['d'], y, 'o', mfc='k' if i < 2 else 'w', mec='k', ms=4.5, zorder=4)
        ax.text(-0.004, y, lab, ha='right', va='center', fontsize=8.5)
    m = R2['gniding_mde80']; ax.axvline(m, color='k', lw=0.5, ls=(0, (3, 2))); ax.text(m + 0.002, 0.55, f'gnidingstesten ser\n{nk(m, 3)} med 80 % styrke', fontsize=7.5, va='bottom')
    ax.set_xlim(0, 0.17); ax.set_ylim(-len(rows) + 0.4, 1.3); ax.set_yticks([]); ax.spines['left'].set_visible(False); komma(ax, y=False)
    ax.annotate('', xy=(0.17, -2.5), xytext=(0.145, -2.5), arrowprops=dict(arrowstyle='-|>', lw=0.6, color='k'))
    ax.text(0.144, -2.2, 'ein annan båt i modellen: 0,37', fontsize=7.5, ha='right')
    ax.set_xlabel(r'd ($\kappa$ og $\rho$ skalerte til spennet)')
    lagre(fig, 'd1-annan-baat')

def plansje2():
    fig = plt.figure(figsize=(TW, 3.5))
    ax = fig.add_axes([0.1, 0.15, 0.52, 0.72]); bokstav(ax, 'a', 'Styrke med strekkalkering i nord', x=-0.16, y=1.04)
    S = R2['strek']; B = np.array(S['berg']); D = np.array(S['d']); from scipy.ndimage import gaussian_filter; P = gaussian_filter(np.array(S['styrke']), (1.0, 0.4), mode='nearest')
    cs = ax.contour(B, D, P, levels=[0.2, 0.5, 0.8, 0.95], colors='k', linewidths=[0.4, 0.6, 1.3, 0.6])
    ax.clabel(cs, fmt=lambda v: f'{int(round(v * 100))} %', fontsize=7.5, inline_spacing=2)
    ax.set_xscale('log'); ax.set_xticks([3, 5, 10, 20, 45, 80]); ax.set_xticklabels(['3', '5', '10', '20', '45', '80'])
    ax.axhline(LD['aust_vest']['ki'][1], color='k', lw=0.5, ls=(0, (1, 2))); ax.text(3.1, LD['aust_vest']['ki'][1] + 0.002, 'aust–vest, øvre KI', fontsize=7.5)
    ax.axhline(R2['gniding_mde80'], color='k', lw=0.5, ls=(0, (4, 2))); ax.text(3.1, R2['gniding_mde80'] + 0.002, 'gnidingstesten, 80 % styrke', fontsize=7.5)
    ax.plot([4], [0.004], 'v', mfc='k', mec='k', ms=5); ax.text(4.3, 0.006, 'i dag', fontsize=7.5)
    ax.set_xlabel('nordlege berg med strekkalkerte båtar'); ax.set_ylabel('sann skilnad d'); ax.set_ylim(0, 0.12); komma(ax, x=False)
    ax2 = fig.add_axes([0.73, 0.15, 0.25, 0.72]); bokstav(ax2, 'b', '', x=-0.42, y=1.04); ax2.text(-0.25, 1.04, 'Gnidingstesten', transform=ax2.transAxes, fontsize=11, va='bottom')
    k = R2['gniding_kurve']; ax2.plot(k['d'], k['styrke'], 'k-', lw=1)
    ax2.axhline(0.8, color='k', lw=0.4, ls=(0, (1, 2))); ax2.axvline(R2['gniding_mde80'], color='k', lw=0.5, ls=(0, (4, 2)))
    ax2.set_xlabel('skift i nord, d'); ax2.set_ylabel('styrke'); ax2.set_xlim(0, 0.12); ax2.set_ylim(0, 1.02); komma(ax2)
    lagre(fig, 'd2-styrke')

if __name__ == '__main__':
    plansje1(); plansje2()
