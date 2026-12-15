# Figurane i «Ei armlengd og tre hundre år», runde 28 (5. des. 2026): éin skala for alle figurane.
# Køyr i analysekjernen: CACHE = pathlib.Path(os.environ['CS_WORKDIR']) / '.cache'; R28 = ['fig09', ...]; exec((CACHE / 'runde28_figurar.py').read_text())
# Les berre .cache/, notatboka, atlaset, Moyano-filene og resultatfilene; skriv berre figurane i figurar/.

import os, pathlib, pickle, json, re

CACHE = pathlib.Path(os.environ['CS_WORKDIR']) / '.cache'

if 'R28_BOOT' not in globals():
    _src27 = (CACHE / 'runde27_figurar.py').read_text()
    exec(_src27[:_src27.find('def fig16():')])          # data og hjelparar frå runde 27, utan å teikne
    exec(_src27[_src27.find('def S(ax'):].split('\n')[0])
    from scipy.cluster.hierarchy import linkage, fcluster; from scipy.spatial.distance import squareform
    exec((CACHE / 'r28_kjelder.py').read_text())                 # kode frå notatbokcellene 314, 316 og 584
    sU = pickle.load(open(CACHE / 'r7.pkl', 'rb'))['sU']; LSu = les7(sU)            # 22 fangstbåtar etter dublettkontrollen
    use = (b_note == ''); PBu = PB[use]; ib = np.nonzero(use)[0]                     # 706 skip i Bohuslän utan merknad
    CELLER = pathlib.Path(os.environ['CS_WORKDIR']) / 'celler'; CELLER = CELLER if CELLER.exists() else pathlib.Path('/tmp/bok/celler')
    _s105 = (CELLER / 'c105.py').read_text(); exec(_s105[_s105.find('def prep'):_s105.find('def table')] if 'def table' in _s105 else '\n'.join(_s105.split('\n')[1:11]))
    import types; mp = types.ModuleType('moyano_pilot'); mp.__file__ = str(CACHE / 'import_moyano_pilot.py')   # kopi av scripts/import_moyano_pilot.py i repoet
    exec(compile((CACHE / 'import_moyano_pilot.py').read_text(), 'import_moyano_pilot.py', 'exec'), mp.__dict__)
    B_geo = mp.read_polygonz_shapefile(MOY / 'BohuslanShips.shp'); A_geo = mp.read_polygonz_shapefile(MOY / 'AspebergetFigures.shp')
    R28_BOOT = True

# --- stil: éin skala for alle figurane. Ord i Crimson Pro, tal i DejaVu Sans Mono, svart blekk.
LAB, SUB, NUM, NUMS = 12.0, 10.5, 9.5, 8.5
LW, LWT, DOT = 0.9, 0.6, (0, (1, 1.8))
KVIT = dict(fc='white', ec='none', pad=0.6)   # utsparing bak tekst som står på data

def ETI(ax, x, y, lab, sub=None, ha='left', size=LAB, ssize=SUB):
    """Feit etikett på grunnlina y, kursiv underlinje under (i punkt, så avstanden er lik i alle figurane)."""
    t = ax.annotate(lab, (x, y), ha=ha, va='baseline', fontsize=size, fontweight='bold', family=CR, annotation_clip=False)
    if sub: ax.annotate(sub, (x, y), xytext=(0, -ssize * 1.22), textcoords='offset points', ha=ha, va='baseline', fontsize=ssize, fontstyle='italic', family=CR, annotation_clip=False)
    return t

def KUR(ax, x, y, s, ha='left', va='baseline', size=SUB, **k): return ax.text(x, y, s, fontsize=size, fontstyle='italic', family=CR, ha=ha, va=va, **k)
def TAL(ax, x, y, s, ha='center', va='baseline', size=NUM, **k): return ax.text(x, y, s, fontsize=size, family=MONO, ha=ha, va=va, **k)
def tal(n): return f'{int(n):,}'.replace(',', ' ')
def flip(rings): return [np.c_[q[:, 0], -q[:, 1]] for q in rings]                   # y opp -> y ned (canvas i tommar)
def ring_omfang(rings): A = np.vstack(rings); return A.min(0), A.max(0)

def kant_ni(ax, gx, gtop, c, lw=1.5):
    """Omrisset av dei ni cellene (rad a = kjølboge nedanfrå, kolonne b = stamnreising)."""
    E = {}
    for (a, b) in NI:
        x_, y_ = gx + b * c, gtop + (6 - a) * c
        for e in (((x_, y_), (x_ + c, y_)), ((x_, y_ + c), (x_ + c, y_ + c)), ((x_, y_), (x_, y_ + c)), ((x_ + c, y_), (x_ + c, y_ + c))):
            e = tuple(sorted((tuple(np.round(e[0], 6)), tuple(np.round(e[1], 6))))); E[e] = E.get(e, 0) + 1
    for (p, q), n_ in E.items():
        if n_ == 1: ax.plot([p[0], q[0]], [p[1], q[1]], color='k', lw=lw, solid_capstyle='projecting', zorder=5)

def akse_rom(ax, gx, gtop, c, alle=True, ticklen=0.05):
    """Talverdiar for rutenettet: kjølboge til venstre, stamnreising under; ingen ramme."""
    gb = gtop + 7 * c
    ks = range(8) if alle else (0, 7)
    for k in range(8):
        ax.plot([gx - ticklen, gx], [gtop + k * c] * 2, color='k', lw=LWT); ax.plot([gx + k * c] * 2, [gb, gb + ticklen], color='k', lw=LWT)
    for k in ks:
        v = SAG[7 - k]; TAL(ax, gx - ticklen - 0.05, gtop + k * c, '0' if abs(v) < 1e-9 else nk(v, 2), ha='right', va='center', size=NUMS)
        v = RIS[k]; TAL(ax, gx + k * c, gb + ticklen + 0.05, '0' if v < 1e-9 else nk(v, 2), ha='center', va='top', size=NUMS)
    if not alle:
        k0 = int(np.argmin(np.abs(SAG))); TAL(ax, gx - ticklen - 0.05, gtop + (7 - k0) * c, '0', ha='right', va='center', size=NUMS)

# --- figur 9: formrommet etter Raup
def maal(y, xs):
    y1, y2 = np.interp(0.25, xs, y), np.interp(0.75, xs, y); mid = (xs >= 0.3) & (xs <= 0.7); chord = y1 + (y2 - y1) * (xs - 0.25) / 0.5; e1 = (xs >= 0.02) & (xs <= 0.08); e2 = (xs >= 0.92) & (xs <= 0.98); cen = (xs >= 0.4) & (xs <= 0.6)
    return np.array([np.mean((chord - y)[mid]), (y[e1].mean() + y[e2].mean()) / 2 - np.median(y[cen])])

XS = np.linspace(0, 1, 801); _u = XS - 0.5
F1 = np.where(np.abs(_u) < 0.4, -np.cos(np.pi * _u / 0.8) ** 2, 0.0); F2 = (np.clip(np.abs(_u) - 0.36, 0, None) / 0.14) ** 2; MX = np.c_[maal(F1, XS), maal(F2, XS)]

def teori_skip(ax, cx, cy, sag, ris, dmed, wmax, hmax, solid=True):
    """Det teoretiske skipet med kjølboge sag og stamnreising ris (målt som dei verkelege), sentrert i (cx, cy)."""
    B_, R_ = np.linalg.solve(MX, [sag, ris]); y = B_ * F1 + R_ * F2; y = y - (y.max() + y.min() + dmed) / 2
    h_tot = (y.max() - y.min() + dmed + 0.06); W = min(wmax, hmax / max(h_tot, 1e-9))
    kw = dict(color='k', lw=LW if solid else LWT, ls='-' if solid else DOT, solid_capstyle='round', dash_capstyle='round')
    X = cx + (XS - 0.5) * W; hull = (XS >= 0.14) & (XS <= 0.86)
    ax.plot(X, cy - y * W, **kw); ax.plot(X[hull], cy - (y[hull] + dmed) * W, **kw)
    for xe in (0.14, 0.86): ye = np.interp(xe, XS, y); ax.plot([cx + (xe - 0.5) * W] * 2, [cy - ye * W, cy - (ye + dmed) * W], **kw)
    for xc in np.linspace(0.22, 0.78, 8): yc = np.interp(xc, XS, y) + dmed; ax.plot([cx + (xc - 0.5) * W] * 2, [cy - yc * W, cy - (yc + 0.05) * W], **kw)

def fig09():
    c = 0.70; gx = 0.62; gtop = 0.86; W_, H_ = TW, gtop + 7 * c + 0.98; fig, ax = canvas(W_, H_)
    aP, bP, innP = celle(PBu); cnt = C(zip(aP.tolist(), bP.tolist())); dmed = float(np.median(PBu[:, 2])); sc = (SAG[:-1] + SAG[1:]) / 2; rc = (RIS[:-1] + RIS[1:]) / 2
    for a in range(7):
        for b in range(7):
            x0, y0 = gx + b * c, gtop + (6 - a) * c; n = cnt.get((a, b), 0); occ = n >= 3
            teori_skip(ax, x0 + c / 2, y0 + (0.30 if occ else 0.50) * c, sc[a], rc[b], dmed, 0.80 * c, (0.36 if occ else 0.62) * c, solid=occ)
            if occ:
                mm = np.nonzero((aP == a) & (bP == b))[0]; j = mm[np.argmin(((PBu[mm, 0] - sc[a]) / 0.05) ** 2 + ((PBu[mm, 1] - rc[b]) / 0.0714) ** 2)]
                rr, L, hh = canon_rings(B_geo['records'][ib[j]], UB['ud'][ib[j]]); k = min(0.60 * c, 0.30 * c / max(hh, 1e-9)); put_rings(ax, [q * k for q in flip(rr)], x0 + 0.37 * c, y0 + 0.70 * c)
            if n: TAL(ax, x0 + c - 0.035, y0 + c - 0.03, str(n), ha='right', va='bottom', size=NUMS)
    kant_ni(ax, gx, gtop, c); akse_rom(ax, gx, gtop, c)
    n9 = sum(cnt.get(k_, 0) for k_ in NI); assert n9 == 666 and len(PBu) == 706
    ETI(ax, 0.0, 0.30, 'kjølboge', 'del av spennet'); ETI(ax, gx + 7 * c, gtop + 7 * c + 0.62, 'stamnreising', 'del av spennet', ha='right')
    TAL(ax, gx + 7 * c, 0.30, f'{n9} av {len(PBu)}', ha='right', size=LAB, fontweight='bold'); KUR(ax, gx + 7 * c, 0.30 + 0.21, 'skip i dei ni cellene', ha='right')
    return fig

# --- figur 11: fangstbåtane mot skipa i Bohuslän
def rutenett(ax, gx, gtop, c, P, vmax=None):
    a, b, inn = celle(P); H = np.histogram2d(P[:, 0], P[:, 1], [SAG, RIS])[0] / len(P); vmax = vmax or H.max()
    for i in range(7):
        for j in range(7):
            if H[i, j] <= 0: continue
            side = max(c * 0.9 * np.sqrt(H[i, j] / vmax), 0.03); cx_, cy_ = gx + (j + 0.5) * c, gtop + (6 - i + 0.5) * c
            ax.add_patch(Rectangle((cx_ - side / 2, cy_ - side / 2), side, side, fc='k', ec='none'))
    kant_ni(ax, gx, gtop, c, lw=1.1); return float(inn.mean()), H

def silhuettrad(ax, rings_list, x0, y0, ncol, dx, dy, L):
    for n_, rr in enumerate(rings_list):
        lo_, hi_ = ring_omfang(rr); k = L / max(hi_[0] - lo_[0], 1e-9); cx_ = x0 + (n_ % ncol + 0.5) * dx; cy_ = y0 + (n_ // ncol + 0.5) * dy
        put_rings(ax, [(q - (lo_ + hi_) / 2) * k for q in flip(rr)], cx_, cy_)

def fig11():
    W_, H_ = TW, 7.04; fig, ax = canvas(W_, H_); c = 0.25
    Pf = LSu['P'][LSu['ok']]; vmax = max(np.histogram2d(P_[:, 0], P_[:, 1], [SAG, RIS])[0].max() / len(P_) for P_ in (PBu, Pf))
    for gx, P_, lab, sub in ((0.62, PBu, f'{len(PBu)} skip', 'Bohuslän, 1700 til 300 f.Kr.'), (3.32, Pf, f'{len(Pf)} fangstbåtar', 'Alta og Nämforsen, 5200 til 2000 f.Kr.')):
        ETI(ax, gx, 0.30, lab, sub); gtop = 0.80; d, H = rutenett(ax, gx, gtop, c, P_, vmax)
        TAL(ax, gx + 3.5 * c, gtop + 7 * c + 0.78, pros(d), size=LAB, fontweight='bold'); KUR(ax, gx + 3.5 * c, gtop + 7 * c + 0.99, 'i dei ni cellene', ha='center')
    akse_rom(ax, 0.62, 0.80, c, alle=False); KUR(ax, 0.62 + 3.5 * c, 0.80 + 7 * c + 0.27, 'stamnreising', ha='center', va='top', size=NUMS + 1); KUR(ax, 0.62 - 0.10, 0.80 - 0.10, 'kjølboge', ha='right', size=NUMS + 1)
    ordB = np.argsort(LSu['P'][:, 1]); boats = [atlas_rings(cand[sU[j]], sU[j] in Mk['snudd']) for j in ordB]
    rs18 = np.random.default_rng(RNG_SEED); okB_ = np.nonzero(use & np.isfinite(PB[:, 0]))[0]; pickB = rs18.choice(okB_, 24, replace=False); pickB = pickB[np.argsort(PB[pickB, 1])]
    ships = [canon_rings(B_geo['records'][i], UB['ud'][i])[0] for i in pickB]
    y1 = 3.62; ETI(ax, 0.0, y1, 'Fangstbåtane', 'alle 22, i same lengd, etter stamnreising'); silhuettrad(ax, boats, 0.0, y1 + 0.42, 8, TW / 8, 0.36, 0.58)
    y2 = y1 + 0.42 + 3 * 0.36 + 0.40; ETI(ax, 0.0, y2, 'Skipa i Bohuslän', '24 trekte tilfeldig, i same lengd, etter stamnreising'); silhuettrad(ax, ships, 0.0, y2 + 0.42, 8, TW / 8, 0.36, 0.58)
    return fig

# --- figur 2: kvar skipet finst, fire vindauge som zoomar ti gonger
C_ASP = (58.69392, 11.34005)
def kart_data():
    global rings_, UA, US, nS_, cA, TY, FE
    OUTL = json.loads((ATLAS / 'outline.json').read_bytes())['features']
    rings_ = [np.array(poly[0]) for ft in OUTL for poly in (ft['geometry']['coordinates'] if ft['geometry']['type'] == 'MultiPolygon' else [ft['geometry']['coordinates']])]
    allk = np.where(keep & ~np.isnan(lat) & ~np.isnan(lon))[0]; UA = np.unique(np.round(np.c_[lat[allk], lon[allk]], 5), axis=0)
    US, nS_ = np.unique(np.round(np.c_[la, lo], 5), axis=0, return_counts=True)
    TY = np.array([r['Type'] for r in A_att]); FE = np.array([r['RAAnr'] for r in A_att])
    cA = np.array([np.vstack([np.asarray(q, float)[:, :2] for q in A_geo['records'][j]['rings']]).mean(0) for j in range(len(A_att))])

def vindauge(ax, px, py, R, c, w, ks, kyst_=True, merke=None, skala=None):
    art = []; tin = lambda x, y: (px + np.asarray(x) / w * R, py - np.asarray(y) / w * R)
    if kyst_:
        for r in rings_:
            if len(r) < 3: continue
            x, y = proj(r[:, 1], r[:, 0], c)
            if (np.abs(x) < w * 1.4).any() and (np.abs(y) < w * 1.4).any(): art += ax.plot(*tin(x, y), color='k', lw=0.35)
    x, y = proj(UA[:, 0], UA[:, 1], c); m = np.hypot(x, y) < w * 1.05; art.append(ax.scatter(*tin(x[m], y[m]), s=2.4, facecolors='none', edgecolors='k', lw=0.3, zorder=3))
    x, y = proj(US[:, 0], US[:, 1], c); m = np.hypot(x, y) < w * 1.05; o = np.argsort(-nS_[m]); art.append(ax.scatter(*tin(x[m][o], y[m][o]), s=2.0 + ks * nS_[m][o], c='k', lw=0, zorder=4))
    n_in = int(nS_[np.hypot(x, y) < w].sum())
    circ = plt.Circle((px, py), R, fc='none', ec='k', lw=0.45, zorder=7); ax.add_patch(circ)
    for a_ in art: a_.set_clip_path(circ)
    if merke:
        (mla, mlo), mr, mlab = merke; X, Y = tin(*proj(np.array([mla]), np.array([mlo]), c)); rr_ = max(mr / w * R, 0.035)
        ax.add_patch(plt.Circle((X[0], Y[0]), rr_, fc='none', ec='k', lw=0.9, zorder=8)); KUR(ax, X[0] + rr_ + 0.05, Y[0], mlab, va='center', size=NUMS + 1.5, zorder=9, bbox=KVIT)
    if skala:
        L_, txt = skala; Lin = L_ / w * R; y0 = py + 0.80 * R; ax.plot([px - Lin / 2, px + Lin / 2], [y0, y0], color='k', lw=1.1, solid_capstyle='butt', zorder=8); TAL(ax, px, y0 - 0.05, txt, va='bottom', size=NUMS, zorder=8, bbox=KVIT)
    return n_in

def fig02():
    kart_data(); R = 1.30; W_, H_ = TW, 6.65; fig, ax = canvas(W_, H_); P = [(1.38, 1.95), (4.17, 1.95), (1.38, 5.25), (4.17, 5.25)]
    n0 = vindauge(ax, *P[0], R, frames[0]['c'], 500.0, 0.42, merke=(frames[1]['c'], 50.0, 'Bohuslän'), skala=(200, '200 km'))
    n1 = vindauge(ax, *P[1], R, frames[1]['c'], 50.0, 0.80, merke=(C_ASP, 5.0, 'Tanum'), skala=(20, '20 km'))
    n2 = vindauge(ax, *P[2], R, C_ASP, 5.0, 1.5, kyst_=False, merke=(C_ASP, 0.15, 'Aspeberget'), skala=(2, '2 km'))
    for (px, py), lab, sub in zip(P[:3], ['Skandinavia', 'Bohuslän', 'Tanum'], [f'{tal(n0)} skip i ruta', f'{tal(n1)} skip i ruta', f'{tal(n2)} skip i ruta']): ETI(ax, px - R, py - R - 0.40, lab, sub)
    px, py = P[3]; w = 0.21; X_ = (cA - np.median(cA, 0)) / 1000.0; sk_ = TY == 'Ship'; tin = lambda x, y: (px + x / w * R, py - y / w * R); art = []
    art.append(ax.scatter(*tin(X_[~sk_, 0], X_[~sk_, 1]), s=4.0, facecolors='none', edgecolors='k', lw=0.35, zorder=3)); art.append(ax.scatter(*tin(X_[sk_, 0], X_[sk_, 1]), s=7.0, c='k', lw=0, zorder=4))
    circ = plt.Circle((px, py), R, fc='none', ec='k', lw=0.45, zorder=7); ax.add_patch(circ)
    for a_ in art: a_.set_clip_path(circ)
    for f_ in ['Tanum 12:1', 'Tanum 25:1', 'Tanum 18:1', 'Tanum 120:1']:
        mm = FE == f_; cx_, cy_ = X_[mm].mean(0)
        if np.hypot(cx_, cy_) < w * 0.85: dx_ = -0.016 if f_ == 'Tanum 12:1' else 0.016; TAL(ax, *tin(cx_ + dx_, cy_ + 0.014), f_.replace('Tanum ', ''), ha='right' if dx_ < 0 else 'left', va='bottom', size=NUMS, zorder=9, bbox=KVIT)
    Lin = 0.1 / w * R; y0 = py + 0.80 * R; ax.plot([px - Lin / 2, px + Lin / 2], [y0, y0], color='k', lw=1.1, solid_capstyle='butt'); TAL(ax, px, y0 - 0.05, '100 m', va='bottom', size=NUMS, bbox=KVIT)
    ETI(ax, px - R, py - R - 0.40, 'Aspeberget', f'{tal(len(A_att))} figurar, {int(sk_.sum())} skip')
    print('fig02 tal', n0, n1, n2, len(A_att), int(sk_.sum()))
    return fig

# --- figur 1: arkivet etter tid (same trekk som før: frø RNG_SEED, 16 per band)
def fig01():
    rngb = np.random.default_rng(RNG_SEED)
    dfr = np.array([np.nan if r[ix['date_from']] is None else r[ix['date_from']] for r in rows], float); dto_ = np.array([np.nan if r[ix['date_to']] is None else r[ix['date_to']] for r in rows], float)
    band_of = lambda a, b: 'før 4000 f.Kr.' if b <= -4000 else ('4200–2000 f.Kr.' if (a >= -4500 and b <= -1500 and a < -2500) else ('1800–200 f.Kr.' if a >= -1800 else 'lange spenn'))
    bands = np.array([band_of(a, b) if np.isfinite(a) else '' for a, b in zip(dfr, dto_)], dtype=object)
    order = ['før 4000 f.Kr.', '4200–2000 f.Kr.', 'lange spenn', '1800–200 f.Kr.']; cnt = {b: int((keep & (bands == b)).sum()) for b in order}
    lx = 1.22; ncol = 8; cs = (TW - lx) / ncol; bh = 2 * cs; gap = 0.16; W_, H_ = TW, 4 * bh + 3 * gap + 0.02; fig, ax = canvas(W_, H_); y = 0.0
    for b in order:
        ids_b = np.nonzero(keep & (bands == b) & np.isfinite(R2_GEO['theta']))[0]; pk = rngb.choice(ids_b, 16, replace=False)
        ETI(ax, 0.0, y + 0.30, b.replace('–', '–'), f'{tal(cnt[b])} figurar')
        for n_, i in enumerate(pk):
            P = [np.c_[p[:, 0], p[:, 1]] / 100 for p in contours(T[int(i)])]; A_ = np.vstack(P); cc = (A_.max(0) + A_.min(0)) / 2; s_ = np.abs(A_ - cc).max()
            put_rings(ax, [(p - cc) / s_ * cs * 0.43 for p in P], lx + (n_ % ncol + 0.5) * cs, y + (n_ // ncol + 0.5) * cs)
        y += bh + gap
    print('fig01', cnt); return fig

# --- figur 13: vognene på Aspeberget, same målestokk
def ringar_m(j): return [np.asarray(q, float)[:, :2] for q in A_geo['records'][j]['rings']]
def dreidd(j):
    deg = (a_orient[j] - 180.0) if (np.isfinite(a_orient[j]) and a_orient[j] != 0) else 0.0; R = ringar_m(j); c0 = (np.vstack(R).max(0) + np.vstack(R).min(0)) / 2; al = np.radians(deg)
    Rm = np.array([[np.cos(al), -np.sin(al)], [np.sin(al), np.cos(al)]]); return [(q - c0) @ Rm.T for q in R]
def strek(ax, x, y, cm, sc, txt=None, size=NUMS):
    L_ = cm / 100 * sc; ax.plot([x, x + L_], [y, y], color='k', lw=1.1, solid_capstyle='butt')
    if txt: TAL(ax, x + L_ / 2, y - 0.05, txt, va='bottom', size=size)
def fig13():
    J = [(186, 'Tanum 12:1', 'kross i hjula'), (380, 'Tanum 120:1', 'prikk i hjula'), (411, 'Tanum 120:1', 'prikk i hjula')]; RR = [flip(dreidd(j)) for j, _, _ in J]
    ws = [np.ptp(np.vstack(R)[:, 0]) for R in RR]; hs = [np.ptp(np.vstack(R)[:, 1]) for R in RR]; gap_m = 0.18; sc = min((TW - 0.1) / (sum(ws) + 2 * gap_m), 2.3 / max(hs))
    hmax = max(hs) * sc; W_, H_ = TW, hmax + 0.95; fig, ax = canvas(W_, H_); x = (TW - (sum(ws) + 2 * gap_m) * sc) / 2; ytop = 0.35
    for (j, lab, sub), R, w_, h_ in zip(J, RR, ws, hs):
        lo_, hi_ = ring_omfang(R); put_rings(ax, [(q - [lo_[0], lo_[1]]) * sc for q in R], x, ytop + (hmax - h_ * sc) / 2); ETI(ax, x + w_ * sc / 2, ytop + hmax + 0.30, lab, sub, ha='center'); x += (w_ + gap_m) * sc
    strek(ax, 0.02, 0.18, 20, sc, '20 cm'); print('fig13 målestokk tommar per meter', round(sc, 3)); return fig

# --- figur 15: alle omarbeidingane på Aspeberget
def fig15():
    ia = {r['DIGARVID']: k for k, r in enumerate(A_att)}; byid = {r['DIGARVID']: r for r in A_att}
    links = [dict(ny=r['DIGARVID'], gamal=r['Updating'], felt=r['RAAnr'], type=r['Type'], fn=r['Phase'], fg=byid[r['Updating']]['Phase']) for r in A_att if r['Updating'] and r['Updating'] in byid]
    L = sorted(links, key=lambda l: (l['felt'], l['type'] != 'Ship')); ncol = 4; cw = TW / ncol; rh = 1.06; nrow = int(np.ceil(len(L) / ncol)); W_, H_ = TW, nrow * rh; fig, ax = canvas(W_, H_)
    for k, l in enumerate(L):
        i_n, i_o = ia[l['ny']], ia[l['gamal']]; al = np.radians(a_orient[i_n] - 180); Rm = np.array([[np.cos(al), -np.sin(al)], [np.sin(al), np.cos(al)]]); c0 = np.array([TA['X'][i_n], TA['Y'][i_n]])
        rn = [(r_ - c0) @ Rm.T for r_ in map_rings(A_geo['records'][i_n], 0.001)]; ro = [(r_ - c0) @ Rm.T for r_ in map_rings(A_geo['records'][i_o], 0.001)]; allp = np.vstack(rn + ro); w_ = np.ptp(allp[:, 0]); h_ = np.ptp(allp[:, 1])
        sc = min(cw * 0.88 / w_, rh * 0.56 / h_); cc = np.array([allp[:, 0].min() + w_ / 2, (allp[:, 1].max() + allp[:, 1].min()) / 2]); cx_, cy_ = (k % ncol + 0.5) * cw, (k // ncol) * rh + 0.40
        put_rings(ax, [np.c_[(q - cc)[:, 0], -(q - cc)[:, 1]] * sc for q in ro], cx_, cy_, fc='k', zorder=2); put_rings(ax, [np.c_[(q - cc)[:, 0], -(q - cc)[:, 1]] * sc for q in rn], cx_, cy_, fc='none', ec='k', lw=0.75, zorder=3)
        fz = lambda f: {'Indeterminate': '?', '>=2': '≥2'}.get(str(f), str(f)); fa = f"{fz(l['fg'])}→{fz(l['fn'])}" if not (fz(l['fg']) == '?' and fz(l['fn']) == '?') else 'fase ukjend'
        yb = (k // ncol) * rh + 0.84; TAL(ax, cx_ + cw * 0.44, yb, f"{l['felt'].replace('Tanum ', '')}  {fa}", ha='right', va='center', size=NUMS); strek(ax, cx_ - cw * 0.44, yb + 0.12, 20, sc)
    print('fig15', len(L)); return fig

# --- framsida: Tanum 12:1, eitt av dei 21 omarbeidde skipa (148 cm), eldre svart, nyare strek
def fig00():
    N4_ = pickle.load(open(CACHE / 'r4_norm.pkl', 'rb')); cands = sorted(N4_['vp'], key=lambda p: -TA['L'][p[0]])[:8]; i_n, i_o = cands[3]
    al = np.radians(a_orient[i_n] - 180); Rm = np.array([[np.cos(al), -np.sin(al)], [np.sin(al), np.cos(al)]]); c0 = np.array([TA['X'][i_n], TA['Y'][i_n]])
    rn = [(r_ - c0) @ Rm.T for r_ in map_rings(A_geo['records'][i_n], 0.0006)]; ro = [(r_ - c0) @ Rm.T for r_ in map_rings(A_geo['records'][i_o], 0.0006)]; allp = np.vstack(rn + ro); w_, h_ = np.ptp(allp[:, 0]), np.ptp(allp[:, 1])
    cc = np.array([allp[:, 0].min() + w_ / 2, allp[:, 1].min() + h_ / 2]); PW = 165 / 25.4; sc = PW / w_; fig = plt.figure(figsize=(PW, h_ * sc)); ax = fig.add_axes([0, 0, 1, 1]); bare(ax)
    put_rings(ax, [(q - cc) * sc for q in ro], fc='k'); put_rings(ax, [(q - cc) * sc for q in rn], fc='none', ec='k', lw=1.6, zorder=3); ax.set_xlim(-PW / 2, PW / 2); ax.set_ylim(-h_ * sc / 2, h_ * sc / 2)
    fig.savefig(BOK / '00-hogd-om.pdf', bbox_inches=None, pad_inches=0); print('fig00 lengd cm', round(w_ * 100), 'felt', A_att[i_n].get('RAAnr'), 'fasar', A_att[i_o].get('Phase'), '->', A_att[i_n].get('Phase'), 'høgd mm', round(h_ * sc * 25.4, 1)); return fig

# --- figur 5: mennesket, fire reglar og 48 av 461 etter armhøgda
def menneske_regel(ax, x, y, h, steg, arm=0.36, lw=LW):
    top, bot = y, y + h; bein = y + 0.62 * h
    if steg >= 1: ax.plot([x, x], [top + 0.14 * h if steg >= 4 else top, bein], color='k', lw=lw, solid_capstyle='round')
    if steg >= 2: ax.plot([x - 0.17 * h, x, x + 0.17 * h], [bot, bein, bot], color='k', lw=lw, solid_capstyle='round', solid_joinstyle='round')
    if steg >= 3: ya = top + arm * h; ax.plot([x - 0.22 * h, x + 0.22 * h], [ya, ya], color='k', lw=lw, solid_capstyle='round')
    if steg >= 4: ax.add_patch(plt.Circle((x, top + 0.07 * h), 0.07 * h, fc='k', ec='none'))
def pil_ned(ax, x0, x1, y):
    ax.annotate('', xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle='-|>', lw=LWT, color='k', shrinkA=0, shrinkB=0, mutation_scale=8))
def fig05():
    zm = np.load(CACHE / 'menneske.npz'); hid, HF = zm['hid'], zm['HF']; ok_ = keep[hid] & np.isfinite(HF[:, 3]); hid2, ay2 = hid[ok_], HF[ok_, 3]
    o = np.argsort(ay2); pick = o[np.unique(np.round(np.linspace(0, len(o) - 1, 48)).astype(int))]; q1, q2, q3 = np.percentile(ay2, [25, 50, 75])
    ncol = 12; cs = TW / ncol; W_, H_ = TW, 1.95 + 4 * cs + 0.05; fig, ax = canvas(W_, H_); h = 0.82; y0 = 0.62
    ax.add_patch(plt.Circle((0.10, y0 + 0.62 * h), 0.022, fc='k'))
    for k_, (nm, sub) in enumerate([('H1', 'kropp'), ('H2', 'bein'), ('H3', 'armar'), ('H4', 'hovud')]):
        x = 0.66 + k_ * 0.78; pil_ned(ax, x - 0.50, x - 0.24, y0 + 0.62 * h); menneske_regel(ax, x, y0, h, k_ + 1); ETI(ax, x - 0.37, 0.30, nm, sub, ha='center')
    for k_, (v, s_) in enumerate(zip((q1, q2, q3), ('fyrste kvartil', 'median', 'tredje kvartil'))):
        x = 3.95 + k_ * 0.58; menneske_regel(ax, x, y0, h, 4, arm=v); TAL(ax, x, y0 + h + 0.20, nk(v, 2), va='baseline', size=NUMS)
    ETI(ax, 3.95 - 0.25, 0.30, 'armhøgda', 'del av høgda frå toppen')
    ytop = 1.95
    for n_, j in enumerate(pick):
        r_, c_ = divmod(n_, ncol); P = [np.c_[p[:, 0], p[:, 1]] / 100 for p in contours(T[int(hid2[j])])]; A_ = np.vstack(P); cc = (A_.max(0) + A_.min(0)) / 2; s_ = np.abs(A_ - cc).max()
        put_rings(ax, [(p - cc) / s_ * cs * 0.44 for p in P], c_ * cs + cs / 2, ytop + r_ * cs + cs / 2)
    KUR(ax, 0.0, ytop - 0.08, f'48 av {len(ay2)} menneske, låg arm til høg', va='bottom')
    print('fig05 kvartilar', [round(float(v), 3) for v in (q1, q2, q3)], len(ay2)); return fig

# --- figurar teikna med y opp (formalgebra og kart i meter), same stil
def kanv_opp(w, h):
    fig = plt.figure(figsize=(w, h)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.set_aspect('equal'); ax.axis('off'); return fig, ax
def pil_opp(ax, x0, x1, y, txt=None, size=NUMS + 1.5):
    ax.annotate('', xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle='-|>', lw=LWT, color='k', mutation_scale=8, shrinkA=0, shrinkB=0))
    if txt: KUR(ax, (x0 + x1) / 2, y + 0.07, txt, ha='center', va='bottom', size=size, linespacing=0.95)

# figur 12: sirkelen (formalgebra frå fig23.py; døma frå atlaset som før, og der koden er borte: den mest like forma på same stad)
EKS12 = dict(ring=9872, kvarandre=2459, spiral=4789, kross=161, atte=1726, triskele=10145, prikk=10327, skive=7810)
HJUL12 = {1: 149, 2: 4, 3: 2, 4: 88, 5: 4, 6: 5, 7: 3, 8: 8, 9: 3, 19: 1}
def maske_ringar(R, S=96):
    A_ = np.vstack(R); lo_, hi_ = A_.min(0), A_.max(0); s_ = max(np.ptp(A_, 0).max(), 1e-9); M = np.zeros((S, S), np.uint8)
    cv2.fillPoly(M, [np.rint((q - (lo_ + hi_) / 2) / s_ * (S - 3) + S / 2).astype(np.int32) for q in R], 1); return M.astype(bool)
def likast(f, stadtekst):
    ref = maske_ringar([np.c_[q[:, 0], -q[:, 1]] for q in ringar_av(f)]); best = (-1, None)
    for i in np.nonzero(keep & np.array([stadtekst in str(x) for x in site]))[0]:
        P = contours(T[int(i)])
        if not P: continue
        m = maske_ringar([np.asarray(q, float) for q in P]); iou = (m & ref).sum() / max((m | ref).sum(), 1)
        if iou > best[0]: best = (iou, int(i))
    return best
def fig12():
    exec(open(pathlib.Path(os.environ['CS_WORKDIR']) / 'fig23.py').read(), globals())
    E = dict(EKS12); HALV = PROD(KONS4, NEDRE); V1 = SUM(HALV, STAMME); V2 = SUM(HALV, band(1.0, 0.86), STAMME)
    E.update(sol=11094, lysestake=18004, lysestake_ring=17986)   # valde med auga blant dei ti mest like formene på same stad (likast)
    H = 6.55; fig, ax = kanv_opp(TW, H); alg = lambda f, x, y, k, s=1.0: teikn_alg(ax, f, x, y, k, s=s, fc='k')
    ETI(ax, 0.0, H - 0.26, 'a  rekkjefylgja', 'same to operasjonar'); k = 0.20; xs_ = [0.25, 1.30, 2.35]
    for y_, seq, ops in [(H - 0.98, A1, ['+ kross', '− indre\nskive']), (H - 1.68, A2, ['− indre\nskive', '+ kross'])]:
        for x_, f in zip(xs_, seq): alg(f, x_, y_, k)
        for j, o in enumerate(ops): pil_opp(ax, xs_[j] + 0.25, xs_[j + 1] - 0.25, y_, o)
    keys = [1, 2, 3, 4, 5, 6, 7, 8, 9, 19]; bx0, bw, by0, bh = 3.05, 0.235, H - 1.86, 1.05; vmax = max(HJUL12.values())
    ETI(ax, bx0, H - 0.26, f'b  {sum(HJUL12.values())} hjul', 'etter rom kring midten')
    for j, q in enumerate(keys):
        v = HJUL12[q]; hh = bh * v / vmax; x_ = bx0 + j * bw; full = q in (1, 2, 4, 8)
        ax.add_patch(Rectangle((x_ + 0.03, by0), bw - 0.06, max(hh, 0.012), fc='k' if full else 'white', ec='k', lw=LWT)); TAL(ax, x_ + bw / 2, by0 + max(hh, 0.012) + 0.04, str(v), va='bottom', size=NUMS - 0.5)
        TAL(ax, x_ + bw / 2, by0 - 0.06, str(q), va='top', size=NUMS - 0.5)
    yc = H - 3.10; ETI(ax, 0.0, yc + 0.77, 'c  frå skiva til Borg', 'kvar form er sum, differanse eller snitt'); k = 0.20; X = [0.25, 1.10, 1.95, 2.80]
    for x_, f in zip(X, KJEDE[:4]): alg(f, x_, yc, k)
    for j, o in enumerate(['− indre\nskive', '+ ringar\ninne', '· halv-\nplan']): pil_opp(ax, X[j] + 0.25, X[j + 1] - 0.25, yc, o, size=NUMS + 0.5)
    for dy_, f, o, ei in [(0.40, V1, '+ stamme', E['lysestake']), (-0.40, V2, '+ ytre ring + stamme', E['lysestake_ring'])]:
        ax.annotate('', xy=(3.36, yc + dy_), xytext=(3.06, yc), arrowprops=dict(arrowstyle='-|>', lw=LWT, color='k', mutation_scale=8, shrinkA=0, shrinkB=0))
        alg(f, 3.62, yc + dy_, k); KUR(ax, 3.88, yc + dy_, o.replace(' + ', '\n+ '), va='center', size=NUMS + 0.5, linespacing=0.95); teikn_atlas(ax, ei, 5.22, yc + dy_, 0.27)
    TAL(ax, 5.22, yc - 0.76, 'Borg 176:1', va='top', size=NUMS)
    yd = H - 4.62; ETI(ax, 0.0, yd + 0.55, 'd  familien', 'rekna over, frå atlaset under'); k = 0.225
    namn = ['skive', 'ring', 'prikk', 'ringar', 'kross', 'åtte eiker', 'sol', 'spiral', 'triskele']; nok = ['skive', 'ring', 'prikk', 'kvarandre', 'kross', 'atte', 'sol', 'spiral', 'triskele']
    stad = ['Bro\n7:1', 'Svenneby\n19:1', 'Skee\n602:2', 'Brastad\n141:2', 'S. Mellby\n42:1', 'Brastad\n18:1', 'Tanum\n255:1', 'Askum\n68:2', 'Tanum\n18:1']
    for j, (nm, kk_, st) in enumerate(zip(namn, nok, stad)):
        x_ = 0.30 + j * 0.62; KUR(ax, x_, yd + 0.07, nm, ha='center', va='bottom', size=NUMS + 0.5)
        alg(F[kk_], x_, yd - 0.28, k * (1.12 if kk_ == 'triskele' else 1.0), s=None); teikn_atlas(ax, E[kk_], x_, yd - 0.90, k); TAL(ax, x_, yd - 1.20, st, va='top', size=NUMS - 1.5, linespacing=1.05)
    return fig

# figur 4: grammatikken (reglar, avleidde mot verkelege skip, omarbeidinga som sum)
REAL4 = [(310, 0.25), (243, 0.50), (326, 1.00)]
def kjol_opp(ax, x, W_, base, r=0.07, lw=1.6):
    t = np.linspace(0, 1, 40); ax.plot(x + W_ * t, base + r * (np.abs(2 * t - 1) ** 6), color='k', lw=lw, solid_capstyle='round')
def stamn_opp(ax, x, base, sg, lw=1.6):
    t = np.linspace(0, 1, 30); ax.plot(x + sg * 0.035 * np.sin(t * 2.2), base + 0.07 + 0.20 * t, color='k', lw=lw); u = np.linspace(0, 2.5, 20); ax.plot(x + sg * (0.035 * np.sin(2.2) + 0.03 * (1 - np.cos(u))), base + 0.27 - 0.03 * np.sin(u), color='k', lw=lw)
def skip_avl(ax, L, x0, y0, sc, d=0.051, r=0.08, fill=0.9):
    lw = 0.016 * sc * 72; t = np.linspace(0, 1, 200); ax.plot(x0 + L * sc * t, y0 + r * L * sc * (np.abs(2 * t - 1) ** 6), color='k', lw=lw, solid_capstyle='round'); n = int(round(fill * L / d))
    for k in range(n): xc = (L - (n - 1) * d) / 2 + k * d; tt = xc / L; yb = y0 + r * L * sc * (abs(2 * tt - 1) ** 6); ax.plot([x0 + xc * sc] * 2, [yb, yb + 0.045 * sc], color='k', lw=lw * 0.8, solid_capstyle='round')
def fig04():
    H = 6.14; fig, ax = kanv_opp(TW, H); W_ = 0.40; base = H - 0.98
    ETI(ax, 0.0, H - 0.26, 'a  fire reglar', None)
    for k_, (nm, sub) in enumerate([('R1', 'kjøl'), ('R2', 'oppbøyg'), ('R3', 'mannskap i takt'), ('R4', 'stamn')]):
        cx = 0.70 + k_ * 1.40; xl, xr = cx - 0.62, cx + 0.10; pil_opp(ax, cx - 0.18, cx + 0.04, base + 0.06); ETI(ax, cx - 0.07, base - 0.42, nm, sub, ha='center', size=LAB - 1, ssize=SUB - 1)
        if k_ == 0: ax.plot([xl + W_ / 2], [base], 'o', ms=3, color='k'); ax.plot([xr, xr + W_], [base, base], color='k', lw=1.6)
        if k_ == 1: ax.plot([xl, xl + W_], [base, base], color='k', lw=1.6); kjol_opp(ax, xr, W_, base)
        if k_ == 2:
            for xx, n_ in ((xl, 1), (xr, 2)):
                ax.plot([xx, xx + W_], [base, base], color='k', lw=1.6)
                for j in range(n_): ax.plot([xx + W_ * 0.30 + j * 0.13] * 2, [base, base + 0.16], color='k', lw=1.3)
            TAL(ax, xr + W_ * 0.30 + 0.065, base + 0.22, '5,1 cm', va='bottom', size=NUMS - 0.5)
        if k_ == 3: kjol_opp(ax, xl, W_, base); kjol_opp(ax, xr, W_, base); stamn_opp(ax, xr, base, -1); stamn_opp(ax, xr + W_, base, 1)
    SC = 1.90; yb = H - 1.95; ETI(ax, 0.0, yb, 'b  avleidd og verkeleg', 'same målestokk; stamnen er utelaten'); KUR(ax, 1.15, yb - 0.42, 'avleidd', ha='center', size=NUMS + 0.5); KUR(ax, 3.60, yb - 0.42, 'verkeleg, Bohuslän', ha='center', size=NUMS + 0.5)
    for (L, dy), (i, _) in zip(((0.25, 0.58), (0.50, 1.17), (1.00, 1.92)), REAL4):
        y = yb - dy - 0.15; skip_avl(ax, L, 0.15 + (1.05 - L) * SC / 2, y, SC); rr, Lr2, hh = canon_rings(B_geo['records'][i], UB['ud'][i]); put_rings(ax, rr, 3.60, y + 0.06, Lr2 * SC)
        TAL(ax, 2.38, y + 0.04, f'{round(100 * L)} cm', va='center', size=NUMS)
    ax.plot([0.15, 0.15 + 0.5 * SC], [yb - 2.27] * 2, color='k', lw=1.1, solid_capstyle='butt'); TAL(ax, 0.15 + 0.25 * SC, yb - 2.32, '50 cm', va='top', size=NUMS)
    N4_ = pickle.load(open(CACHE / 'r4_norm.pkl', 'rb')); cands = sorted(N4_['vp'], key=lambda p: -TA['L'][p[0]])[:8]; i_n, i_o = cands[3]
    al = np.radians(a_orient[i_n] - 180); Rm = np.array([[np.cos(al), -np.sin(al)], [np.sin(al), np.cos(al)]]); c0 = np.array([TA['X'][i_n], TA['Y'][i_n]])
    rn = [(r_ - c0) @ Rm.T for r_ in map_rings(A_geo['records'][i_n], 0.0006)]; ro = [(r_ - c0) @ Rm.T for r_ in map_rings(A_geo['records'][i_o], 0.0006)]; allp = np.vstack(rn + ro); lo2 = allp.min(0); span = np.ptp(allp, 0)
    px_ = 0.002; S2 = np.ceil(span / px_).astype(int) + 3; mk = lambda R: (lambda M: (cv2.fillPoly(M, [np.rint((q - lo2) / px_ + 1).astype(np.int32) for q in R], 1), M)[1])(np.zeros((S2[1], S2[0]), np.uint8)).astype(bool)
    mo2, mn2 = mk(ro), mk(rn); dd = mn2 & ~mo2; gap = 0.14; sc = (TW - 2 * gap - 0.7) / (3 * span[0]); y0 = 0.30; yc_ = H - 4.89
    ETI(ax, 0.0, yc_, 'c  omarbeidinga er ein sum', f'Tanum 12:1, {round(span[0] * 100)} cm')
    for j_ in range(3):
        x0 = j_ * (span[0] * sc + gap + 0.30)
        if j_ == 0: put_rings(ax, [(q - lo2) * sc + [x0, y0] for q in ro], fc='k'); KUR(ax, x0 + span[0] * sc / 2, y0 - 0.12, 'eldre', ha='center', va='top', size=NUMS + 1)
        if j_ == 1: put_rings(ax, [(q - lo2) * sc + [x0, y0] for q in ro], fc='k'); put_rings(ax, [(q - lo2) * sc + [x0, y0] for q in rn], fc='none', ec='k', lw=0.7, zorder=3); KUR(ax, x0 + span[0] * sc / 2, y0 - 0.12, 'nyare', ha='center', va='top', size=NUMS + 1)
        if j_ == 2:
            put_rings(ax, [(q - lo2) * sc + [x0, y0] for q in rn], fc='none', ec='k', lw=0.4, zorder=1); img = np.ones(dd.shape + (4,)); img[..., 3] = 0; img[dd] = [0, 0, 0, 1]
            ax.imshow(img, extent=(x0 - px_ * sc, x0 + (S2[0] - 1) * px_ * sc, y0 - px_ * sc, y0 + (S2[1] - 1) * px_ * sc), origin='lower', interpolation='nearest', zorder=3); KUR(ax, x0 + span[0] * sc / 2, y0 - 0.12, 'nyare minus eldre', ha='center', va='top', size=NUMS + 1)
        if j_ < 2: ax.text(x0 + span[0] * sc + (gap + 0.30) / 2, y0 + span[1] * sc / 2, '≤' if j_ == 0 else '−', ha='center', va='center', fontsize=LAB + 3, family=MONO)
    print('fig04 par', round(span[0] * 100), 'cm'); return fig

# figur 14: samansetjingar på Aspeberget (skip og dyr som omriss, menneske og hjul svarte)
HK14 = [('hr_1a12a9ddbd15_005', 'Tanum 158:1'), ('hr_25631309d50c_000', 'Brastad 139:1'), ('fg_0b35891ffaa9_new-shfa-110655-c91', 'Tossene 17:1')]
def scene14(ax, gra, svart, ref, x, y, k, deg=None):
    js = list(gra) + list(svart); R_all = np.vstack([np.vstack(ringar_m(j)) for j in js]); c0 = (R_all.max(0) + R_all.min(0)) / 2
    deg = ((a_orient[ref] if np.isfinite(a_orient[ref]) else 180.0) - 180.0) if deg is None else deg; al = np.radians(deg); Rm = np.array([[np.cos(al), -np.sin(al)], [np.sin(al), np.cos(al)]])
    rot_ = lambda j: [(q - c0) @ Rm.T for q in ringar_m(j)]
    for j in gra: put_rings(ax, rot_(j), x, y, k, fc='none', ec='k', lw=0.6)
    for j in svart: put_rings(ax, rot_(j), x, y, k, fc='k')
    A_ = np.vstack([np.vstack(rot_(j)) for j in js]); return A_.min(0) * k + [x, y], A_.max(0) * k + [x, y]
def omfang14(js, ref, deg=None):
    R_all = np.vstack([np.vstack(ringar_m(j)) for j in js]); c0 = (R_all.max(0) + R_all.min(0)) / 2; deg = ((a_orient[ref] if np.isfinite(a_orient[ref]) else 180.0) - 180.0) if deg is None else deg; al = np.radians(deg)
    Rm = np.array([[np.cos(al), -np.sin(al)], [np.sin(al), np.cos(al)]]); A_ = np.vstack([np.vstack([(q - c0) @ Rm.T for q in ringar_m(j)]) for j in js]); return A_.max(0) - A_.min(0)
def strek_opp(ax, x, y, k, cm=20):
    ax.plot([x, x + k * cm / 100], [y, y], color='k', lw=1.1, solid_capstyle='butt'); TAL(ax, x + k * cm / 200, y - 0.05, f'{cm} cm', va='top', size=NUMS - 0.5)
def fig14():
    id2i_ = {str(f): k for k, f in enumerate(fid)}; H = 6.55; fig, ax = kanv_opp(TW, H)
    ETI(ax, 0.0, H - 0.26, 'a  menneske på dekket', 'fire skip på Aspeberget')
    par = [([293, 299], [252], 293), ([272], [275], 272), ([625], [626], 625), ([718], [660], 718)]; w = np.array([omfang14(g + s_, ref) for g, s_, ref in par]); k = min(1.20 / w[:, 0].max(), 0.95 / w[:, 1].max())
    for n_, (g, s_, ref) in enumerate(par): scene14(ax, g, s_, ref, 0.70 + n_ * 1.38, H - 1.12, k)
    strek_opp(ax, 0.10, H - 1.75, k)
    yb = H - 3.20; ETI(ax, 0.0, yb + 1.00, 'b  hjulet i kroppen', 'Tanum 12:1, og tre frå atlaset')
    js = [265, 267, 65, 90, 89]; wb = omfang14(js, 265); kb = min(2.3 / wb[0], 1.35 / wb[1]); scene14(ax, [265], [267, 65, 90, 89], 265, 1.25, yb, kb); strek_opp(ax, 0.10, yb - 0.80, kb)
    for n_, (fid_, st) in enumerate(HK14):
        i = id2i_[fid_]; P = [np.c_[p[:, 0], 100 - p[:, 1]] for p in contours(T[int(i)])]; A_ = np.vstack(P); cc = (A_.max(0) + A_.min(0)) / 2; s_ = np.abs(A_ - cc).max()
        xx = 3.05 + n_ * 0.86; put_rings(ax, [(p - cc) / s_ for p in P], xx, yb + 0.05, 0.40); TAL(ax, xx, yb - 0.45, st, va='top', size=NUMS - 1.5)
    yc = H - 5.45; ETI(ax, 0.0, yc + 1.00, 'c  hjul og sol', 'over skipa og mellom hjortane')
    js = [255, 137, 235, 236]; wc = omfang14(js, 137); kc = min(2.4 / wc[0], 1.3 / wc[1]); scene14(ax, [137, 235, 236], [255], 137, 1.35, yc, kc); strek_opp(ax, 0.10, yc - 0.80, kc)
    js = [64, 77, 212]; wd = omfang14(js, 77, 0.0); kd = min(2.3 / wd[0], 1.3 / wd[1]); scene14(ax, [77, 212], [64], 77, 4.15, yc, kd, deg=0.0); strek_opp(ax, 3.0, yc - 0.80, kd)
    return fig

F27 = 1.2
_s27 = (CACHE / 'runde27_figurar.py').read_text(); _a = _s27.find('def fig16():'); _b = _s27.find("for nm_, f_ in (('16-hjornet")
R27_RETT = [("S(ax, gx + 3.5 * c, gb + 0.64, 'i dei ni cellene'", "S(ax, gx + 3.5 * c, gb + 0.71, 'i dei ni cellene'"), ("W_, H_ = TW, 2.5; fig, ax = canvas(W_, H_)\n    c = 0.16", "W_, H_ = TW, 2.62; fig, ax = canvas(W_, H_)\n    c = 0.16"),
            ("'ulikskap mot bakgrunnen, etter avstand'", "'ulikskap mot bakgrunnen'"), ("S(ax, 0.0, 0.55, 'spegla høgre ende'", "S(ax, 0.0, 0.58, 'spegla høgre ende'"),
            ("S(ax, 0.0, 1.47, 'skip frå same fase'", "S(ax, 0.0, 1.50, 'skip frå same fase'"), ("W_, H_ = TW, 3.05; fig, ax = canvas(W_, H_)\n    TX(ax, 0.0, 0.2, 'endane'", "W_, H_ = TW, 3.18; fig, ax = canvas(W_, H_)\n    TX(ax, 0.0, 0.2, 'endane'"),
            ("S(ax, xb + 0.2, cy_ - 0.2, 'fall'", "S(ax, xb + 0.30, cy_ - 0.2, 'fall'")]
_s27f = _s27[_a:_b]
for _o, _n in R27_RETT: assert _o in _s27f, _o; _s27f = _s27f.replace(_o, _n)
exec(_s27f.replace('def fig16(', 'def r27_fig16(').replace('def fig05(', 'def r27_fig05(').replace('def fig26(', 'def r27_fig26(').replace('def fig28(', 'def r27_fig28(').replace('def fig03(', 'def r27_fig03('))
def TX(ax, x, y, s, size=10, w='bold', st='normal', **k): return ax.text(x, y, s, fontsize=size * F27, fontweight=w, fontstyle=st, family=CR, **k)
def M(ax, x, y, s, size=7.6, **k): return ax.text(x, y, s, fontsize=size * F27, family=MONO, **k)
for _n27 in ('r27_fig16', 'r27_fig05', 'r27_fig26', 'r27_fig28', 'r27_fig03'): globals()[_n27].__globals__['TX'] = TX; globals()[_n27].__globals__['M'] = M

FILNAMN = {'r27_fig16': '16-hjornet-i-tre-landskap', 'r27_fig05': '05-slag-ramme-retning', 'r27_fig26': '26-trinnet', 'r27_fig28': '28-stamnane', 'r27_fig03': '03-skipet-veks-i-lengda', 'fig04': '22-grammatikken', 'fig12': '23-sirkelen', 'fig14': '25-samansetjingar', 'fig09': '02-formrommet', 'fig11': '18-fangstbatane', 'fig02': '10-fotavtrykket', 'fig01': '07-arkivet-i-tid', 'fig13': '27-vognene', 'fig15': '12-alle-omarbeidingane', 'fig00': '00-hogd-om-utsyn', 'fig05': '24-mennesket'}
if 'R28' in globals():
    for _n in R28:
        try: print(_n, lagre(globals()[_n](), FILNAMN[_n]))
        finally: plt.close('all')
