"""Plansjar til «Same skip, to hender»: r1-to-hender, r2-registratoren, r3-rekkjevidd, r4-rekneskap. Svart blekk."""
import sys, json, pickle, io, contextlib; sys.path.insert(0, '/home/claude/utf')
from felles import *
with contextlib.redirect_stdout(io.StringIO()):
    from s6_kvar import utval, prof2
from s2_par import raa
plt.rcParams['hatch.linewidth'] = 0.5
S5 = json.load(open(UT / 's5_resultat.json')); S6 = json.load(open(UT / 's6_resultat.json'))
K1 = json.load(open(UT / 'k1_resultat.json')); K2 = json.load(open(UT / 'k2_resultat.json'))
REG = K1['registrator']; UA, UU, ST = 'uavhengig / skip', 'uavhengig+uklar / skip', 'same teikning / skip'

def vis(i, rot=0.0, R=448, ut=200):
    """figuren slik han står på arket, dreidd med rot, skoren til omrisset og lagd på kvit botn"""
    m = rast(i, R)
    if abs(rot) > 1e-3: m = cv2.warpAffine(m, cv2.getRotationMatrix2D((R / 2, R / 2), -np.degrees(rot), 0.68), (R, R), flags=cv2.INTER_LINEAR, borderValue=0)
    ys, xs = np.nonzero(m > 64); c = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = c.shape; s = (ut - 6) / max(h, w)
    c = cv2.resize(c, (max(1, int(round(w * s))), max(1, int(round(h * s)))), interpolation=cv2.INTER_AREA)
    o = np.zeros((ut, ut), np.uint8); y0 = (ut - c.shape[0]) // 2; x0 = (ut - c.shape[1]) // 2; o[y0:y0 + c.shape[0], x0:x0 + c.shape[1]] = c
    return 255 - o, c.shape[0] / ut

def plansje1():
    from d1_annan_baat import rett
    rows = [r for r in pickle.load(open(CACHE / 's3_figurpar.pkl', 'rb')) if r['slag'] == 'uavhengig' and (cls[r['a']] == 'bronze_age_ship' or cls[r['b']] == 'bronze_age_ship')
            and all(cls[r[k]] in ('bronze_age_ship', 'unclassified_motif') for k in 'ab')]
    inne = set(int(i) for i in rett(sorted({r['a'] for r in rows} | {r['b'] for r in rows}), 2.2)['ids'])
    o = sorted([r for r in rows if r['a'] in inne and r['b'] in inne], key=lambda p: p['kor']); n = len(o); nr, nc = 7, 2
    vel = [o[int(round(q))] for q in np.linspace(0, 1, nr * nc) * (n - 1)]
    fig = plt.figure(figsize=(TW, 8.6))
    fig.text(0.02, 0.972, 'a', fontsize=12, fontweight='bold'); fig.text(0.06, 0.972, f'Same skip, to registratorar: {nr * nc} av {n} par, frå minst til mest like', fontsize=11)
    cw, ch, x0, y0 = 0.2, 0.089, 0.02, 0.862
    for k, p in enumerate(vel):
        r, c = k % nr, k // nr; xa = x0 + c * 0.5; ya = y0 - r * (ch + 0.017)
        A, ha = vis(p['a'], p['rot']); B, hb = vis(p['b']); h = max(ha, hb); kutt = int((1 - min(1, h + 0.08)) * A.shape[0] / 2)
        for j, im in enumerate((A, B)):
            ax = fig.add_axes([xa + j * (cw + 0.006), ya, cw, ch]); ax.imshow(im[kutt:im.shape[0] - kutt], cmap='gray', vmin=0, vmax=255, interpolation='lanczos', aspect='equal'); ax.axis('off')
        fig.text(xa + cw + 0.003, ya - 0.003, f'{raa(site[p["a"]]) or site[p["a"]][:22]}', ha='center', va='top', fontsize=7.5)
        fig.text(xa + 2 * cw + 0.012, ya + ch / 2, nk(p['kor'], 2), ha='left', va='center', **MONO)
    # b: stigen
    ax = fig.add_axes([0.42, 0.045, 0.52, 0.1]); bokstav(ax, 'b', 'Kor ulike er to teikningar? (to skip frå ulike berg = 1)', x=-0.79, y=1.1)
    rad = [('same teikning, lagd inn to gonger', S5['same teikning, skip']['SF'], 'k'),
           ('same skip, to registratorar, med uklare par', S5['uavhengig+uklar, skip']['SF'], 'k'),
           ('same skip, to sikkert uavhengige registratorar', S5['uavhengig, skip']['SF'], 'k'),
           ('to skip, same ark og same registrator', S5['uavhengig+uklar, skip']['SR'], 'w')]
    for i, (lab, v, fc) in enumerate(rad):
        y = -i; ax.plot(v['ki'], [y, y], 'k-', lw=0.9); ax.plot(v['forhold'], y, 'o', mfc=fc, mec='k', ms=5, zorder=4)
        ax.text(-0.03, y, lab, ha='right', va='center', fontsize=8.5); ax.text(1.09, y, nk(v['forhold'], 2), ha='left', va='center', **MONO)
    ax.axvline(1, color='k', lw=0.5, ls=(0, (3, 2))); ax.set_xlim(0, 1.2); ax.set_ylim(-len(rad) + 0.45, 0.55); ax.set_yticks([]); ax.spines['left'].set_visible(False); komma(ax, y=False)
    ax.set_xlabel('ulikskap mellom glatta omriss')
    lagre(fig, 'r1-to-hender')

def plansje2():
    fig = plt.figure(figsize=(TW, 7.6))
    # a: feildel per mål
    ax = fig.add_axes([0.3, 0.775, 0.64, 0.175]); bokstav(ax, 'a', 'Kor stor del av variasjonen i korpuset er registratoren?', x=-0.44, y=1.08)
    maal = [('silhuett', 'heile silhuetten'), ('profil', 'profilen (64 høgder)'), ('stamnreising', 'stamnreisinga'), ('kjolboge', 'kjølbogen')]
    for i, (m, lab) in enumerate(maal):
        y = -i
        for kilde, dy, fc in ((UA, 0.17, 'w'), (UU, -0.17, 'k')):
            v = REG[kilde][m]; hi = min(v['feil_ki'][1], 1.08); ax.plot([v['feil_ki'][0], hi], [y + dy] * 2, 'k-', lw=0.9); ax.plot(min(v['feil'], 1.08), y + dy, 'o', mfc=fc, mec='k', ms=5, zorder=4)
            if v['feil_ki'][1] > 1.08: ax.annotate('', xy=(1.1, y + dy), xytext=(1.05, y + dy), arrowprops=dict(arrowstyle='-|>', lw=0.6, color='k', mutation_scale=7))
        ax.plot([REG[ST][m]['feil']] * 2, [y - 0.33, y + 0.33], 'k-', lw=1.4)
        ax.text(-0.03, y, lab, ha='right', va='center', fontsize=9)
    ax.plot([], [], 'o', mfc='w', mec='k', ms=5, label=f'sikkert uavhengige par ({REG[UA]["n"]} par, {REG[UA]["berg"]} berg)'); ax.plot([], [], 'o', mfc='k', mec='k', ms=5, label=f'med uklare par ({REG[UU]["n"]} par, {REG[UU]["berg"]} berg)')
    ax.plot([], [], 'k-', lw=1.4, label='golvet: same teikning lagd inn to gonger')
    ax.legend(loc='upper center', bbox_to_anchor=(0.34, -0.17), ncol=1, fontsize=8, handlelength=1.6, labelspacing=0.2)
    ax.set_xlim(0, 1.1); ax.set_ylim(-len(maal) + 0.45, 0.55); ax.set_yticks([]); ax.spines['left'].set_visible(False); komma(ax, y=False); ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xticklabels(['0', '25 %', '50 %', '75 %', '100 %'])
    # b: langs skipet
    z = np.load(CACHE / 'skip.npz'); X = z['X'].astype(np.float32); mu = np.nanmean([prof2(x) for x in X[::4]], 0)       # (2, 32) snitthøgd over kjøllina
    u = (np.arange(32) + 0.5) / 32; d = S6['uavhengig+uklar']; vr, vt = np.array(d['vrec']), np.clip(np.array(d['vtrue']), 0, None)
    ax = fig.add_axes([0.1, 0.3, 0.84, 0.25]); bokstav(ax, 'b', 'Kvar på skipet er dei usamde?', x=-0.085, y=1.2)
    for k in range(2):
        ax.fill_between(u, mu[k] - np.sqrt(vr[k]), mu[k] + np.sqrt(vr[k]), color='k', lw=0)
        for s in (-1, 1): ax.plot(u, mu[k] + s * np.sqrt(vt[k]), 'k', lw=0.8, ls=(0, (4, 2)))
    ax.fill_between([], [], [], color='k', label='snittskipet ± usemja mellom to registratorar'); ax.plot([], [], 'k', lw=0.8, ls=(0, (4, 2)), label='± den sanne skilnaden mellom skip')
    ax.legend(loc='lower center', fontsize=8, ncol=2, bbox_to_anchor=(0.5, 1.0)); ax.set_xlim(0, 1); ax.set_ylim(-0.11, 0.4); ax.set_aspect('equal'); komma(ax)
    ax.set_xlabel('plass langs skipet (lengda = 1)'); ax.set_ylabel('høgd over kjøllina')
    # c: registratordelen langs skipet
    ax = fig.add_axes([0.1, 0.06, 0.84, 0.14]); bokstav(ax, 'c', 'Registratoren sin del av variasjonen, punkt for punkt', x=-0.085, y=1.07)
    for k, (ls, lab) in enumerate((('-', 'øvre omriss (stamnar og ripe)'), ((0, (4, 2)), 'nedre omriss (kjøl)'))):
        ax.plot(u, vr[k] / (vr[k] + vt[k]), 'k', lw=1.0, ls=ls, label=lab)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_yticks([0, 0.5, 1]); ax.set_yticklabels(['0', '50 %', '100 %']); komma(ax, y=False); ax.legend(loc='upper center', fontsize=8, ncol=2, bbox_to_anchor=(0.5, 1.06)); ax.set_xlabel('plass langs skipet')
    lagre(fig, 'r2-registratoren')

def plansje3():
    NK = len(K1['klassar']); xs = np.r_[np.arange(2, 7), 7.6, 9.2 + np.arange(8)]; ARKL = ['under 1', '1–2', '2–4', '4–8', 'over 8']; KML = ['under 0,3', '0,3–1', '1–3', '3–10', '10–30', '30–100', '100–300', 'over 300']
    fn = 'flåte (retning <15°, storleik <1,3×)'
    fig = plt.figure(figsize=(TW, 8.3))
    def ramme(ax, etikettar):
        for x in (1.5, 7.05, 8.4): ax.axvline(x, color='k', lw=0.4, ls=(0, (1, 2)))
        ax.axhline(0, color='k', lw=0.4); ax.set_xlim(-0.6, 16.8); ax.set_xticks(np.r_[0, 1, xs])
        ax.set_xticklabels(['same\nskip', 'same\nflåte'] + ARKL + ['anna\nark'] + KML if etikettar else [], fontsize=8)
        if etikettar:
            for t, lab in zip(ax.get_xticklabels(), [0, 0] + [1] * 5 + [0] + [1] * 8): t.set_rotation(50 if lab else 0); t.set_ha('right' if lab else 'center'); t.set_rotation_mode('anchor')
        komma(ax, x=False); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8])
    def teikn(ax, m, retta=True, ms=4.2):
        ob = K1['obs'][m]; re = K2['retta'][UU][m]; dx = 0.13 if retta else 0.0
        for kk in range(NK):
            ax.plot([xs[kk] - dx] * 2, ob['ki'][kk], 'k-', lw=0.8); ax.plot(xs[kk] - dx, ob['r'][kk], 'o', mfc='k', mec='k', ms=ms, zorder=4)
            if retta: ax.plot([xs[kk] + dx] * 2, np.clip(re['ki'][kk], -0.2, 1), 'k-', lw=0.8); ax.plot(xs[kk] + dx, re['r'][kk], 'o', mfc='w', mec='k', ms=ms, zorder=4)
        for kilde, d_ in ((UA, 0.13), (UU, -0.13)):                                             # same skip, to registratorar = taket
            v = REG[kilde][m]; ax.plot([d_] * 2, [max(1 - v['feil_ki'][1], -0.2), 1 - v['feil_ki'][0]], 'k-', lw=0.8); ax.plot(d_, 1 - v['feil'], 'D', mfc='k', mec='k', ms=ms + 0.3, zorder=4)
        fl = K2['flaate'][fn][m]; fr = K2['flaate_retta'][UU][fn][m]
        ax.plot([1 - dx] * 2, fl['ki'], 'k-', lw=0.8); ax.plot(1 - dx, fl['r'], 'o', mfc='k', mec='k', ms=ms, zorder=4)
        if retta: ax.plot([1 + dx] * 2, np.clip(fr['ki'], -0.2, 1), 'k-', lw=0.8); ax.plot(1 + dx, fr['r'], 'o', mfc='w', mec='k', ms=ms, zorder=4)
    ax = fig.add_axes([0.11, 0.535, 0.86, 0.405]); bokstav(ax, 'a', 'Kor mykje av avviket frå snittskipet deler to skip? Profilen', x=-0.105, y=1.03)
    teikn(ax, 'profil'); ax.set_ylim(-0.17, 0.88); ax.set_ylabel('korrelasjon mellom formavvika'); ramme(ax, False)
    ax.plot([], [], 'D', mfc='k', mec='k', ms=4.5, label='same skip, to registratorar (to utval)'); ax.plot([], [], 'o', mfc='k', mec='k', ms=4.2, label='to ulike skip, målt'); ax.plot([], [], 'o', mfc='w', mec='k', ms=4.2, label='to ulike skip, retta for registratoren')
    ax.legend(loc='upper right', fontsize=8.5, handletextpad=0.3)
    for x, lab in ((4.3, 'same ark, avstand i skipslengder'), (12.7, 'andre berg, avstand i kilometer')): ax.text(x, 0.33, lab, ha='center', va='bottom', fontsize=8.5, style='italic')
    ax.text(7.72, 0.33, 'same berg', ha='center', va='bottom', fontsize=8.5, style='italic', rotation=90)
    for j, (m, tit, bk) in enumerate((('stamnreising', 'Stamnreisinga', 'b'), ('silhuett', 'Heile silhuetten', 'c'))):
        ax = fig.add_axes([0.11, 0.335 - j * 0.215, 0.86, 0.165]); teikn(ax, m, ms=3.6); ax.set_ylim(-0.17, 0.9); ramme(ax, j == 1)
        ax.text(0.985, 0.9, tit, transform=ax.transAxes, ha='right', va='top', fontsize=10.5); ax.text(-0.105, 0.9, bk, transform=ax.transAxes, fontsize=12, fontweight='bold', ha='left', va='top')
    lagre(fig, 'r3-rekkjevidd')

def plansje4():
    fig = plt.figure(figsize=(TW, 5.5)); ob = K1['obs']['profil']['r']
    nabo, berg, grend = ob[0], ob[5], ob[7]                                                  # naboskip, same berg anna ark, 0,3–1 km
    ax = fig.add_axes([0.02, 0.6, 0.96, 0.3]); fig.text(0.02, 0.95, 'a', fontsize=12, fontweight='bold'); fig.text(0.06, 0.95, 'Kven eig variasjonen i profilen til eit skip?', fontsize=11)
    for rad, (kilde, lab) in enumerate(((UU, f'registratoren målt på {REG[UU]["n"]} par, dei uklare medrekna'), (UA, f'registratoren målt på {REG[UA]["n"]} sikkert uavhengige par'))):
        e = REG[kilde]['profil']['feil']; delar = [('registratoren', e, dict(fc='w', hatch='/////')), ('skipet sjølv', 1 - e - nabo, dict(fc='k')), ('naboskipet', nabo - berg, dict(fc='w', hatch='.....')),
                                                   ('berget', berg - grend, dict(fc='w', hatch='|||||')), ('grenda', grend, dict(fc='w'))]
        x = 0; y = -rad * 1.7
        for nm, b_, st in delar:
            ax.barh(y, b_, left=x, height=0.62, ec='k', lw=0.7, **st)
            if b_ > 0.1:
                if rad == 0: ax.text(x + b_ / 2, y + 0.42, nm, ha='center', va='bottom', fontsize=9)
                ax.text(x + b_ / 2, y - 0.42, nk(100 * b_, 0) + ' %', ha='center', va='top', **MONO)
            x += b_
        ax.text(0.0, y - 0.42, lab, ha='left', va='top', fontsize=8, style='italic') if False else ax.text(1.0, y - 0.78, lab, ha='right', va='top', fontsize=8, style='italic')
        if rad == 0:
            x1 = 1 - nabo
            for nm, v, xm, xt, yt in (('naboskipet', nabo - berg, x1 + (nabo - berg) / 2, 0.80, 0.95), ('berget', berg - grend, x1 + nabo - berg + (berg - grend) / 2, 0.905, 1.3), ('grenda', grend, 1 - grend / 2, 1.0, 0.95)):
                ax.annotate(f'{nm} {nk(100 * v, 0)} %', xy=(xm, y + 0.31), xytext=(xt, y + yt), ha='right', va='bottom', fontsize=8.5, arrowprops=dict(arrowstyle='-', lw=0.4, color='k', shrinkA=1, shrinkB=0))
    ax.set_xlim(0, 1.0); ax.set_ylim(-2.95, 1.75); ax.axis('off')
    # b: kor mykje deler eit skip med naboen
    ax = fig.add_axes([0.42, 0.1, 0.54, 0.34]); bokstav(ax, 'b', 'Kor stor del av avviket deler eit skip med naboen? Retta for registratoren', x=-0.76, y=1.08)
    F = K2['flaate_retta'][UU]; R_ = K2['retta'][UU]; fn = 'flåte (retning <15°, storleik <1,3×)'
    rad = [('naboskip, profil', R_['profil']['r'][0], R_['profil']['ki'][0]), ('naboskip, stamnreising', R_['stamnreising']['r'][0], R_['stamnreising']['ki'][0]), ('naboskip, silhuett', R_['silhuett']['r'][0], R_['silhuett']['ki'][0]),
           ('same flåte, profil', F[fn]['profil']['r'], F[fn]['profil']['ki']), ('same flåte, stamnreising', F[fn]['stamnreising']['r'], F[fn]['stamnreising']['ki']), ('same flåte, silhuett', F[fn]['silhuett']['r'], F[fn]['silhuett']['ki'])]
    for i, (lab, v, ki) in enumerate(rad):
        y = -i - (0.5 if i > 2 else 0); ax.plot(ki, [y, y], 'k-', lw=0.9); ax.plot(v, y, 'o', mfc='w', mec='k', ms=5, zorder=4); ax.text(-0.03, y, lab, ha='right', va='center', fontsize=8.5)
    for x, lab in ((0.8, 'kopi med drag 0,20\n(modellkysten)'), (1.0, 'rein kopi')):
        ax.axvline(x, color='k', lw=0.6, ls=(0, (3, 2))); ax.text(x - 0.015, -0.1, lab, ha='right', va='center', fontsize=7.5)
    ax.set_xlim(0, 1.02); ax.set_ylim(-6.1, 0.6); ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xticklabels(['0', '25 %', '50 %', '75 %', '100 %'])
    lagre(fig, 'r4-rekneskap')

def plansje5():
    from matplotlib.patches import Patch
    V1 = json.load(open(UT / 'v1_resultat.json')); V1b = json.load(open(UT / 'v1b_resultat.json')); fig = plt.figure(figsize=(TW, 7.9))
    # a: eigarane
    ax = fig.add_axes([0.2, 0.705, 0.66, 0.2]); fig.text(0.02, 0.965, 'a', fontsize=12, fontweight='bold'); fig.text(0.06, 0.965, 'Kven eig variasjonen? Seks eigarar, tre mål', fontsize=11)
    STIL = [('registratoren', dict(fc='w', hatch='/////')), ('skipet sjølv', dict(fc='k')), ('arket', dict(fc='w', hatch='.....')), ('berget', dict(fc='w', hatch='|||||')), ('soknet', dict(fc='w', hatch='-----')), ('landskapet', dict(fc='w'))]
    for rad, (m, lab) in enumerate((('profil', 'profilen'), ('stamnreising', 'stamnreisinga'), ('silhuett', 'silhuetten'))):
        c = V1['mål'][m][UU]['komp']; delar = [c[5], c[4], max(c[3] + c[6], 0), c[2], c[1], max(c[0], 0)]
        x = 0; y = -rad
        for (nm, st), b_ in zip(STIL, delar):
            ax.barh(y, b_, left=x, height=0.55, ec='k', lw=0.6, **st)
            if b_ > 0.08: ax.text(x + b_ / 2, y - 0.36, nk(100 * b_, 0) + ' %', ha='center', va='top', **MONO)
            x += b_
        ax.text(-0.02, y, lab, ha='right', va='center', fontsize=9)
        lk = V1['mål'][m][UU]['ki'][0]; ax.text(1.02, y, f"landskapet\n{nk(100 * c[0], 1)} %", ha='left', va='center', fontsize=7.6, linespacing=1.05)
    fig.legend(handles=[Patch(ec='k', lw=0.6, label=nm, **st) for nm, st in STIL], loc='upper center', bbox_to_anchor=(0.53, 0.945), ncol=6, fontsize=7.6, handlelength=1.3,
               columnspacing=0.9, handletextpad=0.35, frameon=False)
    ax.set_xlim(0, 1.0); ax.set_ylim(-2.55, 0.4); ax.axis('off')
    # b: snittskipet i fem landskap
    ax = fig.add_axes([0.1, 0.36, 0.86, 0.22]); bokstav(ax, 'b', 'Snittskipet i fem landskap, oppå kvarandre', x=-0.09, y=1.32)
    u = (np.arange(32) + 0.5) / 32; sp = V1['snittprofil']
    LST = {'Bohuslän': ('-', 1.5), 'Mälardalen': ('--', 1.0), 'Östergötland': ((0, (1, 1.5)), 1.2), 'Søraust': ('-.', 1.0), 'Østfold': ((0, (5, 1, 1, 1, 1, 1)), 1.0)}
    for l, (ls, lw) in LST.items():
        p = np.array(sp[l])
        for kk in range(2): ax.plot(u, p[kk], 'k', ls=ls, lw=lw, label=f"{l} ({tal(V1['landskap'][l])} skip)" if kk == 0 else None)
    sdm = V1b['sd']['topp midt']; ax.plot([0.5, 0.5], [0.205, 0.205 + sdm], 'k-', lw=0.9); [ax.plot([0.49, 0.51], [v, v], 'k-', lw=0.9) for v in (0.205, 0.205 + sdm)]
    ax.text(0.52, 0.205 + sdm / 2, 'eitt standardavvik mellom skip, midt på', ha='left', va='center', fontsize=7.8)
    ax.legend(loc='lower center', fontsize=7.8, ncol=3, bbox_to_anchor=(0.5, 1.0), handlelength=2.6, frameon=False, columnspacing=1.2)
    ax.set_xlim(0, 1); ax.set_ylim(-0.01, 0.3); ax.set_aspect('equal'); komma(ax)
    ax.set_xlabel('plass langs skipet (lengda = 1)'); ax.set_ylabel('høgd over kjøllina')
    # c: toppen midt på skipet, skilnad frå Bohuslän
    ax = fig.add_axes([0.3, 0.06, 0.64, 0.19]); bokstav(ax, 'c', 'Toppen midt på skipet: skilnad frå Bohuslän', x=-0.42, y=1.1)
    rader = list(V1b['landskap'].items())
    for i, (l, o) in enumerate(rader):
        y = -i; v = o['topp midt']; nl = 100 * v['null95']
        ax.fill_between([-nl, nl], y - 0.22, y + 0.22, fc='none', ec='k', hatch='////', lw=0.5)
        ax.plot(np.array(v['ki']) * 100, [y, y], 'k-', lw=0.9); ax.plot(100 * v['d'], y, 'o', mfc='k', mec='k', ms=5, zorder=5)
        ax.text(-5.2, y, f"{l} ({o['berg']} berg)" + (', Unimus' if l == 'Østfold' else ''), ha='right', va='center', fontsize=8.5)
    y = -len(rader); bo = V1b['bohuslan']['topp midt']
    for s_, o in V1b['sokn_bohuslan'].items(): ax.plot([100 * (o['topp midt'] - bo)] * 2, [y - 0.2, y + 0.2], 'k-', lw=1.0)
    ax.text(-5.2, y, f"sokn i Bohuslän ({len(V1b['sokn_bohuslan'])})", ha='right', va='center', fontsize=8.5)
    ax.axvline(0, color='k', lw=0.5); ax.set_xlim(-5, 8.5); ax.set_ylim(-len(rader) - 0.6, 0.6); ax.set_yticks([]); ax.spines['left'].set_visible(False)
    ax.set_xticks([-4, -2, 0, 2, 4, 6, 8]); ax.set_xticklabels([nk(t, 0) for t in [-4, -2, 0, 2, 4, 6, 8]]); ax.set_xlabel('cm per meter skipslengd')
    lagre(fig, 'r5-dialekt')

def plansje6():
    from matplotlib.patches import Patch
    V2 = json.load(open(UT / 'v2_resultat.json')); V3 = json.load(open(UT / 'v3b_resultat.json')); K2r = K2['retta'][UU]['stamnreising']
    fig = plt.figure(figsize=(TW, 7.9))
    ax = fig.add_axes([0.12, 0.6, 0.84, 0.33]); bokstav(ax, 'a', 'Korrelogrammet for stamnreisinga: berget mot modellkysten', x=-0.115, y=1.05)
    xd = np.array([0.05, 0.15, 0.55, 1.7, 5.5, 17, 55, 170, 500]); idx = list(range(5, 14))
    for x, i in zip(xd, idx):
        v = K2r['r'][i]; lo, hi = np.clip(K2r['ki'][i], -0.2, 1); ax.plot([x, x], [lo, hi], 'k-', lw=0.8); ax.plot(x, v, 'o', mfc='w', mec='k', ms=5, zorder=5)
    xm = np.array([0.05, 7, 17, 40, 95, 250]); W = '600'
    linjer = [(('sverm', 10, 0.0), dict(ls=(0, (1, 1.5)), marker='s', ms=3.5), 'sverm, lyskjegle 10 km'), (('sverm', 25, 0.0), dict(ls='--', marker='s', ms=3.5), 'sverm, 25 km'),
              (('sverm', 300, 0.0), dict(ls='-.', marker='s', ms=3.5), 'sverm, heile kysten'), (('attraksjon', 25, 0.2), dict(ls='-', marker='^', ms=4, mfc='w'), 'båt som skiftar langs kysten'),
              (('innstiging', 25, 0.2), dict(ls='-', marker='D', ms=3.5), 'éi form, drag 0,20')]
    for (l, r, g), st, lab in linjer:
        e = next(x for x in V2['res'] if x['laere'] == l and x['r'] == r and abs(x['g'] - g) < 1e-9); y = np.array(e['korr'][W])[:, 1]
        ax.plot(xm, y, color='k', lw=0.9, mec='k', label=lab, **({'mfc': 'k'} | st))
    ax.plot([], [], 'o', mfc='w', mec='k', ms=5, label='berget, retta for registratoren')
    ax.set_xscale('log'); ax.set_xlim(0.03, 900); ax.set_ylim(-0.12, 0.42); ax.axhline(0, color='k', lw=0.4)
    ax.set_xticks([0.05, 0.1, 1, 10, 100]); ax.set_xticklabels(['same\nberg', '0,1', '1', '10', '100']); ax.set_xlabel('avstand mellom berga, km'); ax.set_ylabel('korrelasjon mellom formavvika'); komma(ax, x=False)
    ax.legend(loc='upper right', fontsize=7.8, handlelength=3.2, labelspacing=0.3, frameon=False)
    # b: spreiinga innan berget mot kopifeilen
    ax = fig.add_axes([0.11, 0.07, 0.5, 0.38]); bokstav(ax, 'b', 'Kopifeil og spreiing i stamnreisinga, per meter skipslengd', x=-0.15, y=1.1)
    s_ = 100 * np.array(V3['sigma']); RG = V3['registrator']; a_, b_ = UU, UA
    ax.axvspan(100 * RG[a_]['ki'][0], 100 * RG[a_]['ki'][1], fc='none', ec='k', hatch='////', lw=0)
    ax.axvline(100 * RG[a_]['sd'], color='k', lw=0.9); ax.axvline(100 * RG[b_]['sd'], color='k', lw=0.9, ls='--')
    ax.text(100 * RG[a_]['sd'], 20.6, 'registratoren', ha='center', va='bottom', fontsize=7.8)
    ax.axhline(100 * V3['maal'][a_], color='k', lw=0.9); ax.axhline(100 * V3['maal'][b_], color='k', lw=0.9, ls='--')
    KV = [(('sverm', 25, 0.0, 0.0015, 0.002), dict(ls='-', marker='s'), 'sverm, 25 km'), (('sverm', 300, 0.0, 0.0015, 0.002), dict(ls='--', marker='s'), 'sverm, heile kysten'),
          (('sverm', 25, 0.0, 0.0, 0.002), dict(ls='-.', marker='s'), 'sverm, 25 km, utan hand'), (('sverm', 25, 0.0, 0.0, 0.0), dict(ls=(0, (1, 1.5)), marker='s'), 'sverm, 25 km, utan hand\nog nyskaping'),
          (('innstiging', 25, 0.2, 0.0015, 0.002), dict(ls='-', marker='D', mfc='k'), 'éi form eller båt, drag 0,20'), (('innstiging', 25, 0.4, 0.0015, 0.002), dict(ls='-', marker='D', mfc='w'), 'éi form, drag 0,40')]
    hd = []
    for (l, r, g, h, ep), st, lab in KV:
        e = next(x for x in V3['kurve'] if x['laere'] == l and x['r'] == r and abs(x['hand'] - h) < 1e-9 and abs(x['eps'] - ep) < 1e-9 and abs(x['g'] - g) < 1e-9)
        y = 100 * np.array(e['spreiing']); mu = np.array(e['snitt']); ax.plot(s_, y, color='k', lw=0.9, ls=st['ls'])
        mf = st.get('mfc', None)
        for xx, yy, mm in zip(s_, y, mu): ax.plot(xx, yy, st['marker'], ms=3.8, mec='k', mfc=(mf if mf else ('w' if mm < 0.15 else 'k')), zorder=4)
        hd.append(plt.Line2D([], [], color='k', lw=0.9, ls=st['ls'], marker=st['marker'], ms=3.8, mec='k', mfc=mf or 'k', label=lab))
    hd += [plt.Line2D([], [], color='k', lw=0.9, label='sann spreiing, 67 par'), plt.Line2D([], [], color='k', lw=0.9, ls='--', label='sann spreiing, 27 par'),
           plt.Line2D([], [], marker='s', ls='none', mfc='w', mec='k', ms=3.8, label='open: skipa utan stamnar')]
    ax.set_xscale('log'); ax.set_xlim(0.2, 9); ax.set_ylim(0, 20); ax.set_xticks([0.25, 0.5, 1, 2, 5]); ax.set_xticklabels(['0,25', '0,5', '1', '2', '5'])
    ax.set_yticks([0, 5, 10, 15, 20]); ax.set_yticklabels(['0', '5', '10', '15', '20'])
    ax.set_xlabel('kopifeil, standardavvik i cm'); ax.set_ylabel('spreiing innan berget, cm')
    ax.legend(handles=hd, loc='upper left', bbox_to_anchor=(1.03, 1.0), fontsize=7.4, frameon=False, handlelength=2.6, labelspacing=0.55)
    lagre(fig, 'r6-presisjon')

def plansje7():
    from matplotlib.patches import Rectangle
    N1 = json.load(open(UT / 'n1_resultat.json')); N2 = json.load(open(UT / 'n2_resultat.json')); N3 = json.load(open(UT / 'n3_resultat.json'))
    fig = plt.figure(figsize=(TW, 8.4))
    def tittel(x, y, b, t): fig.text(x, y, b, fontsize=12, fontweight='bold', va='top'); fig.text(x + 0.035, y, t, fontsize=11, va='top')
    # a: stemplinga mot namna
    tittel(0.02, 0.985, 'a', 'Stempel mot namn')
    ax = fig.add_axes([0.2, 0.7, 0.29, 0.17])
    rader = [('same_teikning', 'same teikning'), ('uklar', 'uklar'), ('uavhengig', 'uavhengig')]
    kol = [('same registrator, same år', 'same\nperson,\nsame år'), ('same registrator, anna år|same registrator, år ukjent', 'same\nperson,\nanna år*'), ('ulik registrator', 'ulike\npersonar')]
    st = N1['stempling']; mx = max(st.values())
    for i, (rk, rl) in enumerate(rader):
        ax.text(-0.6, -i, rl, ha='right', va='center', fontsize=8.5)
        for j, (ck, cl) in enumerate(kol):
            n = sum(st.get(f'{rk} | {c}', 0) for c in ck.split('|')); s_ = 0.56 * np.sqrt(n / mx)
            ax.add_patch(Rectangle((j - 0.5, -i - 0.5), 1, 1, fc='w', ec='k', lw=0.5))
            if n: ax.add_patch(Rectangle((j - s_ / 2, -i - 0.07 - s_ / 2), s_, s_, fc='k', ec='none'))
            ax.text(j + 0.45, -i + 0.45, str(n), ha='right', va='top', fontsize=7, family=MONO['family'])
    for j, (ck, cl) in enumerate(kol): ax.text(j, 0.56, cl, ha='center', va='bottom', fontsize=7.6, linespacing=1.0)
    ax.text(-0.6, 0.56, 'stempel', ha='right', va='bottom', fontsize=7.6, style='italic')
    ax.set_xlim(-0.5, 2.5); ax.set_ylim(-2.5, 0.5); ax.set_aspect('equal'); ax.axis('off')
    # b: registratorfeilen etter namn
    tittel(0.53, 0.985, 'b', 'Registratordelen etter namn')
    ax = fig.add_axes([0.72, 0.725, 0.26, 0.19])
    G = [('same teikning', 'same teikning\n'), ('same registrator, same år', 'same person,\nsame år, '), ('ulike registratorar', 'ulike\npersonar, ')]
    MK = [('profil', 'o', 'k'), ('stamnreising', 's', 'w'), ('silhuett', 'D', 'w')]
    for i, (g, gl) in enumerate(G):
        f = N2['grupper'][g]
        for j, (m, mk, mf) in enumerate(MK):
            y = -i - (j - 1) * 0.22; v = f[m]['feil']; lo, hi = f[m]['feil_ki']; ax.plot([lo, hi], [y, y], 'k-', lw=0.8); ax.plot(v, y, mk, mfc=mf, mec='k', ms=4)
        ax.text(-0.04, -i, f"{gl}{f['n']} par", ha='right', va='center', fontsize=7.4, linespacing=1.0)
    ax.set_xlim(-0.03, 0.8); ax.set_ylim(-2.5, 0.5); ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.spines['bottom'].set_bounds(0, 0.8); ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8]); ax.set_xticklabels(['0', '20', '40', '60', '80 %'])
    ax.set_xlabel('del av spreiinga', fontsize=8)
    ax.legend(handles=[plt.Line2D([], [], marker=mk, ls='none', mfc=mf, mec='k', ms=4, label=m) for m, mk, mf in MK], loc='upper right', fontsize=7, frameon=False, handletextpad=0.2, borderaxespad=0.0)
    # c: same hender, tre landskap: snittskipet
    tittel(0.02, 0.64, 'c', 'Same hender, tre landskap: snittskipet hjå Broström og Ihrestam')
    ax = fig.add_axes([0.1, 0.375, 0.87, 0.2])
    u = (np.arange(32) + 0.5) / 32; LST = {'Bohuslän': ('-', 1.5), 'Mälardalen': ('--', 1.0), 'Östergötland': ((0, (1, 1.5)), 1.3)}
    for L, (ls, lw) in LST.items():
        p = np.array(N3['snittprofil'][L]); n = N3['grupper'][f'Broström og Ihrestam, {L}']['dobbel']['n']
        for kk in range(2): ax.plot(u, p[kk], 'k', ls=ls, lw=lw, label=f'{L} ({n} skip)' if kk == 0 else None)
    ax.legend(loc='lower center', fontsize=7.8, ncol=3, bbox_to_anchor=(0.5, 0.98), handlelength=2.6, frameon=False, columnspacing=1.2)
    ax.set_xlim(0, 1); ax.set_ylim(-0.01, 0.3); ax.set_aspect('equal'); komma(ax); ax.set_xlabel('plass langs skipet (lengda = 1)'); ax.set_ylabel('høgd over kjøllina')
    # d: del med dobbel kontur
    tittel(0.02, 0.27, 'd', 'Skrog med to liner')
    ax = fig.add_axes([0.25, 0.055, 0.3, 0.18])
    for i, L in enumerate(('Bohuslän', 'Mälardalen', 'Östergötland')):
        for dy, (g, mf) in zip((0.16, -0.16), ((f'alle, {L}', 'w'), (f'Broström og Ihrestam, {L}', 'k'))):
            o = N3['grupper'][g]['dobbel']; ax.plot(np.array(o['ki']) * 100, [-i + dy] * 2, 'k-', lw=0.8); ax.plot(100 * o['v'], -i + dy, 'o', mfc=mf, mec='k', ms=4.5, zorder=4)
        ax.text(17, -i, L, ha='right', va='center', fontsize=8.5)
    ax.set_xlim(20, 80); ax.set_ylim(-2.5, 1.25); ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.set_xticks([20, 40, 60, 80]); ax.set_xticklabels(['20', '40', '60', '80 %'])
    ax.set_xlabel('del av skipa', fontsize=8)
    ax.legend(handles=[plt.Line2D([], [], marker='o', ls='none', mfc='k', mec='k', ms=4.5, label='Broström og Ihrestam'), plt.Line2D([], [], marker='o', ls='none', mfc='w', mec='k', ms=4.5, label='alle registratorar')],
              loc='upper right', fontsize=7, frameon=False, handletextpad=0.2, borderaxespad=0.0)
    # e: døme
    tittel(0.6, 0.27, 'e', 'Døme, same hender')
    z = np.load(CACHE / 'skip.npz'); Xs = z['X']; ids = z['ids']
    for r_, (lab, vel) in enumerate((('skroget som eitt band', (805, 2602)), ('skroget som to liner', (140, 2567)))):
        y0 = 0.175 - r_ * 0.11; fig.text(0.6, y0 + 0.055, lab, fontsize=8.5)
        for c_, i in enumerate(vel):
            a2 = fig.add_axes([0.6 + c_ * 0.2, y0, 0.185, 0.045]); x = Xs[i].astype(float); ys, xs = np.nonzero(x > 0.5)
            a2.imshow(x[max(ys.min() - 2, 0):ys.max() + 3], cmap='gray_r', vmin=0, vmax=1, interpolation='nearest'); a2.axis('off')
            fig.text(0.6 + c_ * 0.2 + 0.0925, y0 - 0.004, f'{raa(site[ids[i]]) or site[ids[i]]}', ha='center', va='top', fontsize=6.8)
    lagre(fig, 'r7-namn')

if __name__ == '__main__':
    for f in sys.argv[1:] or ['1', '2', '3', '4', '5', '6']: globals()['plansje' + f]()
