# Figurane 3, 6, 7, 8 og 10 i «Ei armlengd og tre hundre år», teikna om i runde 27 (5. des. 2026).

# Køyr i analysekjernen frå arbeidsmappa: exec(open(CACHE / "runde27_figurar.py").read()). Les berre filer i .cache/, atlaset og resultatfilene; skriv berre dei fem figurane.

import os, pathlib, json, csv, re

CACHE = pathlib.Path(os.environ['CS_WORKDIR']) / '.cache'

exec((CACHE / 'hss_boot2.py').read_text())

TAB = R2_TAB; GEO = R2_GEO

sel8 = np.nonzero(TAB['SL2'] & ~TAB['dup'] & ~TAB['direct'] & np.isfinite(TAB['downx']))[0]

# frå notatbokcelle 284 i runde 5 (formtala og cellene)

exec((CACHE / 'hr_fig_bok.py').read_text()); from matplotlib.patches import Rectangle
def params(H, ud):
    out = np.full((len(H), 3), np.nan); S = H.shape[1]
    for i in range(len(H)):
        m = H[i][::-1] if ud[i] else H[i]; cols = np.nonzero(m.any(0))[0]
        if len(cols) < S * 0.9: continue
        ink = m > 0; low = S - 1 - np.argmax(ink[::-1], axis=0); up = np.argmax(ink, axis=0); has = ink.any(0); x = np.arange(S) / (S - 1); ylow = (S - 1 - low) / (S - 1); yup = (S - 1 - up) / (S - 1)
        def at(x0): j = int(round(x0 * (S - 1))); w = slice(max(j - 3, 0), j + 4); return np.nanmedian(np.where(has[w], ylow[w], np.nan)) if has[w].any() else np.nan
        y1, y2 = at(0.25), at(0.75); mid = (x >= 0.3) & (x <= 0.7) & has
        if not np.isfinite(y1 + y2) or mid.sum() < 20: continue
        chord = y1 + (y2 - y1) * (x - 0.25) / 0.5; sag = float(np.mean((chord - ylow)[mid])); cen = (x >= 0.4) & (x <= 0.6) & has; e1 = (x >= 0.02) & (x <= 0.08) & has; e2 = (x >= 0.92) & (x <= 0.98) & has
        if cen.sum() < 5 or e1.sum() < 2 or e2.sum() < 2: continue
        rise = float((np.mean(ylow[e1]) + np.mean(ylow[e2])) / 2 - np.median(ylow[cen])); depth = float(np.percentile((yup - ylow)[mid], 25) + 1 / (S - 1)); out[i] = (sag, rise, depth)
    return out
def hi(rows_k, S=240):
    H = np.zeros((len(rows_k), S, S), np.uint8)
    for n, k in enumerate(rows_k):
        i = int(TAB['id'][k]); th_ = GEO['theta'][i]; c = np.array([GEO['cx'][i], GEO['cy'][i]]); a = -th_; Rm = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); P_ = [(p - c) @ Rm.T for p in contours(T[i])]
        if not P_: continue
        allp = np.vstack(P_); x0 = allp[:, 0].min(); L_ = max(np.ptp(allp[:, 0]), 1e-9); ym = (allp[:, 1].max() + allp[:, 1].min()) / 2; sgn = -1 if (TAB['downx'][k] * (-np.sin(th_)) + TAB['downy'][k] * np.cos(th_)) < 0 else 1
        cv2.fillPoly(H[n], [np.rint(np.c_[(p[:, 0] - x0) / L_ * (S - 1), (S - 1) / 2 + sgn * (p[:, 1] - ym) / L_ * (S - 1)]).astype(np.int32) for p in P_], 255)
    return H
rng = np.random.default_rng(RNG_SEED + 5); SAG = np.linspace(-0.10, 0.25, 8); RIS = np.linspace(0.0, 0.5, 8); NI = {(1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5)}
def celle(P): a = np.digitize(P[:, 0], SAG) - 1; b = np.digitize(P[:, 1], RIS) - 1; return a, b, np.array([(x, y) in NI for x, y in zip(a, b)])
def les(rows_k):
    P = params(hi(rows_k), np.zeros(len(rows_k), bool)); ok = np.isfinite(P[:, 0]); ids = TAB['id'][rows_k].astype(int); d = hav(lat[ids], lon[ids], 58.70, 11.34); g = np.where(d <= 50, 'A', np.where(d <= 300, 'B', 'C')); a, b, inn = celle(P); return dict(P=P, ok=ok, ids=ids, g=g, a=a, b=b, inn=inn)

Ls = les(sel8)

# frå notatbokcelle 286 i runde 5 (dyra snudde med dyremalane)

dk = R2_CHI['dyr_sel']; du = R2_CHI['dyr_udflip']; mk = ~TAB['dup'][dk] & ~TAB['direct'][dk] & keep[TAB['id'][dk].astype(int)]; dk, du = dk[mk], du[mk]
def hi_ud(rows_k, flips, S=240):
    H = np.zeros((len(rows_k), S, S), np.uint8)
    for n, (k, f_) in enumerate(zip(rows_k, flips)):
        i = int(TAB['id'][k]); th_ = GEO['theta'][i]; c = np.array([GEO['cx'][i], GEO['cy'][i]]); a = -th_; Rm = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); P_ = [(p - c) @ Rm.T for p in contours(T[i])]
        if not P_: continue
        allp = np.vstack(P_); x0 = allp[:, 0].min(); L_ = max(np.ptp(allp[:, 0]), 1e-9); ym = (allp[:, 1].max() + allp[:, 1].min()) / 2; sgn = -1 if f_ else 1
        cv2.fillPoly(H[n], [np.rint(np.c_[(p[:, 0] - x0) / L_ * (S - 1), (S - 1) / 2 + sgn * (p[:, 1] - ym) / L_ * (S - 1)]).astype(np.int32) for p in P_], 255)
    return H
Pd = params(hi_ud(dk, du), np.zeros(len(dk), bool)); idd = TAB['id'][dk].astype(int); dd = hav(lat[idd], lon[idd], 58.70, 11.34); a_, b_, inn_ = celle(Pd); Ld = dict(P=Pd, ok=np.isfinite(Pd[:, 0]), ids=idd, g=np.where(dd <= 50, 'A', np.where(dd <= 300, 'B', 'C')), a=a_, b=b_, inn=inn_)

# frå notatbokcellene 212, 220 og 222 (Aspeberget: retning, fall, helling)

rock = list(csv.DictReader(open(MOY.parent / 'csv/MotifsRockFeatures.csv', encoding='utf-8-sig')))

a_type = np.array([r['Type'] for r in A_att], dtype=object); a_panel = np.array([r['RAAnr'] for r in A_att], dtype=object); a_orient = np.array([float(r['Orient']) for r in A_att]); a_dir = np.array([float(r['Direction']) for r in A_att]); a_phase = np.array([r['Phase'] for r in A_att], dtype=object); a_id = np.array([r['DIGARVID'] for r in A_att], dtype=object); a_dep = np.array([r['Depiction'] for r in A_att], dtype=object)

older = {r['Updating'] for r in A_att if r['Updating']}; a_old = np.array([i in older for i in a_id]); rk = {r['DIGARVID']: r for r in rock}; a_slope = np.array([float(rk[i]['Slope']) if i in rk and rk[i]['Slope'] else np.nan for i in a_id]); a_aspect = np.array([float(rk[i]['Aspect']) if i in rk and rk[i]['Aspect'] else np.nan for i in a_id])

wrap = lambda d: (np.asarray(d) + 180) % 360 - 180

ship = (a_type == 'Ship') & ~a_old

mm = ship & (a_orient != 0) & np.isfinite(a_aspect) & (a_slope >= 5); dv = wrap(a_orient[mm] - a_aspect[mm])

# frå notatbokcellene 613 til 619 i runde 10 (dei seks endane)

nk_ = [k for k in B_att[0].keys() if k.lower().startswith('note')]
okB = np.array([(str(r[nk_[0]]).strip() in ('', 'None', '<Null>')) for r in B_att]) & np.isfinite(TB['th']) & np.isfinite(TB['L'])
pf = [k for k in B_att[0].keys() if 'raa' in k.lower() or 'panel' in k.lower()]; b_panel = np.array([str(r[pf[0]]) for r in B_att], dtype=object)
ph_b = np.array([str(r['Phase']).replace('Phase ', '') for r in B_att], dtype=object); sel = np.nonzero(okB & np.isin(ph_b, ['1', '2', '3', '4', '5']))[0]
S_ = HB.shape[1]; w_ = int(round(0.22 * S_)); uf, fi = np.unique(b_panel[sel], return_inverse=True); nF = len(uf)
eks = [int(np.nonzero(fi == f_)[0][0]) for f_ in np.argsort([-np.sum(fi == f_) for f_ in range(nF)])[:6]]; STEMS = []
for k in eks:
    i = sel[k]; m = (HB[i][::-1] if UB['ud'][i] else HB[i]) > 0; rows_ = np.nonzero(m.any(1))[0]; r0, r1 = rows_.min(), rows_.max() + 1
    STEMS.append(np.c_[m[r0:r1, :w_], np.zeros((r1 - r0, 8), bool), m[r0:r1, -w_:][:, ::-1]].astype(np.uint8) * 255)

# hjørnet etter støyreinsinga (runde 5, etter_stoyreinsing)

HJ = {}

for g_ in 'ABC':
    m = Ls['ok'] & (Ls['g'] == g_) & keep[Ls['ids']]
    HJ[g_] = dict(H=np.histogram2d(Ls['P'][m, 0], Ls['P'][m, 1], [SAG, RIS])[0] / m.sum(), n=int(m.sum()), inn=float(Ls['inn'][m].mean()), stader=int(len(np.unique(site[Ls['ids'][m]]))))
md = Ld['ok'] & keep[Ld['ids']]; HJ['dyr'] = dict(H=np.histogram2d(Ld['P'][md, 0], Ld['P'][md, 1], [SAG, RIS])[0] / md.sum(), n=int(md.sum()), inn=float(Ld['inn'][md].mean()), stader=int(len(np.unique(site[Ld['ids'][md]]))))

# tal frå resultatfilene

R3j = json.loads((RES / 'helleristingar-som-sinn-resultat-runde3.json').read_text()); P1 = R3j['P1']; P2 = R3j['P2']['skip']; P3 = R3j['P3']; Vg = R3j['estimat']['vekst']; P4 = R3j['P4']
R6j = json.loads((RES / 'helleristingar-som-sinn-resultat-runde6.json').read_text()); R8j = json.loads((RES / 'helleristingar-som-sinn-resultat-runde8.json').read_text()); R9j = json.loads((RES / 'helleristingar-som-sinn-resultat-runde9.json').read_text())
R10j = json.loads((RES / 'helleristingar-som-sinn-resultat-runde10.json').read_text())['stamnar_maalfore']['klassar']
sf = R6j['klassar']['same fase']; mn = R8j['R8 trinnet i andre motiv']['menneske']
serie = [('skip', 'silhuett', [sf[b]['silhuett'] for b in ['0–0,5 m', '0,5–2 m', '2–10 m', '10–100 m']], 'skip'), ('menneske', 'silhuett', [mn[b] for b in ['0–0.5 m', '0.5–2 m', '2–10 m', '10–50 m']], 'hum'),
         ('skålgroper', 'storleik', [R9j['T21'][b] for b in ['0–0.5 m', '0.5–2 m', '2–10 m', '10–50 m']], 'grop'), ('skip', 'lengd', [R9j['T28'][b] for b in ['0–0.5 m', '0.5–2 m', '2–10 m']], 'lengd'), ('skip', 'takt', [R9j['T42'][b] for b in ['0–0,5 m', '0,5–2 m', '2–10 m']], 'takt')]
T45g = R9j['robustheit (etterpå, skildrande)']['T45 grundig tilpassing']; obsR = R9j['T45']['observert_R']
cls28 = ['<0,5 m', '0,5–2 m', '2–10 m', '10–100 m', '100 m–1 km', '1–10 km']; lab28 = ['0–0,5 m', '0,5–2 m', '2–10 m', '10–100 m', '0,1–1 km', '1–10 km']
cols = [('A', 'innan fem mil', 'skip'), ('B', 'fem til tretti mil', 'skip'), ('C', 'over tretti mil', 'skip'), ('dyr', 'firbeinte dyr', 'dyr')]

# skipa i same målestokk (runde 3, celle 240)

b_note = np.array([r['Notes'] for r in B_att], dtype=object); b_hull = np.array([r['Hull'] for r in B_att], dtype=object)
okB3 = (b_note == '') & np.isfinite(TB['L']); crew = np.array([float(r['CrewN']) if r['CrewN'] not in ('', None) else np.nan for r in B_att])
PB = np.load(CACHE / 'r3_params_B.npy'); okP = okB3 & np.isfinite(PB[:, 0]); crewed = okP & np.isfinite(crew) & (crew >= 4) & np.isin(b_hull, ['Outlined', 'Framed', 'Hollowed']); sel6 = []
for w_6 in [0.15, 0.30, 0.45, 0.75, 1.10, 2.00]:
    c_ = [i for i in np.nonzero(crewed)[0] if i not in sel6]; sel6.append(int(c_[np.argmin(np.abs(np.log(TB['L'][c_] / w_6)))]))
rowsv = [('mannskapstal', 'talet på mannskapsstrekar', Vg['mannskap_mot_lengd']), ('høgd', 'tvers på lengdeaksen', Vg['hogd_mot_lengd']), ('proporsjon', 'hovudakse mot tverrakse', P4['proporsjon']),
         ('strekbreidd', 'breidda på streken', P4['strek_outlined_framed']), ('strekavstand', 'lengd per mannskapsstrek', Vg['strekavstand_mot_lengd'])]

# stil: svart blekk, Crimson Pro til ord, DejaVu Sans Mono til tal

from matplotlib.patches import Polygon, Rectangle
from matplotlib.path import Path as MPath
MONO = 'DejaVu Sans Mono'; CR = 'Crimson Pro'

def crop(m): r = np.nonzero(m.any(1))[0]; c = np.nonzero(m.any(0))[0]; return m[r.min():r.max() + 1, c.min():c.max() + 1]

def mask_of_rings(P_, S=240):
    allp = np.vstack(P_); x0, y0 = allp.min(0); L_ = max(np.ptp(allp, 0).max(), 1e-9); H = np.zeros((S, S), np.uint8)
    cv2.fillPoly(H, [np.rint((p - [x0, y0]) / L_ * (S - 1)).astype(np.int32) for p in P_], 255); return H

def canvas(w, h):
    fig = plt.figure(figsize=(w, h)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.set_aspect('equal'); ax.axis('off'); return fig, ax

def TX(ax, x, y, s, size=10, w='bold', st='normal', **k): return ax.text(x, y, s, fontsize=size, fontweight=w, fontstyle=st, family=CR, **k)

def M(ax, x, y, s, size=7.6, **k): return ax.text(x, y, s, fontsize=size, family=MONO, **k)

def pros(v): return f'{round(100 * v):d} %'

def rings_of(mask, eps=0.7):
    m = np.pad((mask > 0).astype(np.uint8), 2); cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    for c in cs:
        c = cv2.approxPolyDP(c, eps, True).reshape(-1, 2).astype(float) - 2
        if len(c) >= 3: out.append(c)
    return out

def draw_shape(ax, mask, x, y, w=None, h=None, anchor='lc', mirror=False, k_out=False):
    m = crop(mask > 0)
    if mirror: m = m[:, ::-1]
    Hh, Ww = m.shape; s = min(w / Ww if w else 1e9, h / Hh if h else 1e9); bw, bh = Ww * s, Hh * s
    x0 = {'l': x, 'c': x - bw / 2, 'r': x - bw}[anchor[0]]; y0 = {'c': y - bh / 2, 't': y, 'b': y - bh}[anchor[1]]
    V, Cd = [], []
    for q in rings_of(m):
        V += (q * s + [x0, y0]).tolist() + [[0, 0]]; Cd += [MPath.MOVETO] + [MPath.LINETO] * (len(q) - 1) + [MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(V, Cd), fc='k', ec='none', lw=0)); return (x0, y0, bw, bh)

def cupmarks(ax, x, y, h):
    for (dx, dy, s_), m_ in zip(((0.0, 0.0, 1.0), (0.17, -0.07, 0.62), (0.3, 0.05, 0.78)), grop_ms): draw_shape(ax, m_, x + dx * h / 0.24, y + dy * h / 0.24, w=0.13 * s_ * h / 0.24, h=0.13 * s_ * h / 0.24, anchor='lc')

def fig16():
    W_, H_ = TW, 2.5; fig, ax = canvas(W_, H_)
    c = 0.16; x0s = [0.48, 1.77, 3.06, 4.35]; gtop = 0.55; gb = gtop + 7 * c; vmax = max(HJ[k]['H'].max() for k, _, _ in cols)
    for (key, tit, kind), gx in zip(cols, x0s):
        d = HJ[key]; TX(ax, gx, 0.2, tit, size=10, va='baseline')
        S(ax, gx, 0.39, f"{d['n']:,}".replace(',', ' ') + (' skip, ' if kind == 'skip' else ' dyr, ') + f"{d['stader']} stader", size=8.6, va='baseline')
        for i in range(7):
            for j in range(7):
                v = d['H'][i, j]
                if v <= 0: continue
                side = max(c * 0.9 * np.sqrt(v / vmax), 0.022); cx_, cy_ = gx + (j + 0.5) * c, gtop + (6 - i + 0.5) * c
                ax.add_patch(Rectangle((cx_ - side / 2, cy_ - side / 2), side, side, fc='k', ec='none'))
        E = {}
        for (i, j) in NI:
            x_, y_ = gx + j * c, gtop + (6 - i) * c
            for e in (((x_, y_), (x_ + c, y_)), ((x_, y_ + c), (x_ + c, y_ + c)), ((x_, y_), (x_, y_ + c)), ((x_ + c, y_), (x_ + c, y_ + c))):
                e = tuple(sorted((tuple(np.round(e[0], 6)), tuple(np.round(e[1], 6))))); E[e] = E.get(e, 0) + 1
        for (p, q), n_ in E.items():
            if n_ == 1: ax.plot([p[0], q[0]], [p[1], q[1]], color='k', lw=0.75, solid_capstyle='projecting')
        ax.plot([gx, gx + 7 * c], [gb + 0.03] * 2, color='k', lw=0.45)
        M(ax, gx + 3.5 * c, gb + 0.47, pros(d['inn']), size=11.5, ha='center', va='baseline', fontweight='bold'); S(ax, gx + 3.5 * c, gb + 0.64, 'i dei ni cellene', size=8.6, ha='center', va='baseline')
    gx = x0s[0]
    M(ax, gx - 0.06, gtop + 0.01, nk(SAG[-1], 2), size=7.2, ha='right', va='top'); M(ax, gx - 0.06, gb, '−0,1', size=7.2, ha='right', va='bottom')
    y0k = gtop + (7 - np.searchsorted(SAG, 0.0 - 1e-9)) * c; M(ax, gx - 0.06, y0k, '0', size=7.2, ha='right', va='center')
    S(ax, gx - 0.4, gtop + 3.5 * c, 'kjølboge', size=8.6, rotation=90, ha='center', va='center')
    M(ax, gx, gb + 0.07, '0', size=7.2, ha='center', va='top'); M(ax, gx + 7 * c, gb + 0.07, '0,5', size=7.2, ha='center', va='top'); S(ax, gx + 3.5 * c, gb + 0.075, 'stamnreising', size=8.6, ha='center', va='top')
    return fig

def fig05():
    W_, H_ = TW, 2.5; fig, ax = canvas(W_, H_)
    def head(x, letter, tit, sub):
        TX(ax, x, 0.2, letter, size=11, va='baseline'); TX(ax, x + 0.17, 0.2, tit, size=10, va='baseline'); S(ax, x, 0.39, sub, size=8.6, va='baseline')
    head(0.0, 'a', 'slag', 'næraste nabo er av same slag')
    rows_a = [('dyr', P1['dyr'], 'dyr'), ('menneske', P1['menneske'], 'hum'), ('groper', P1['groper_alle_figurar'], 'grop'), ('skip', P1['skip'], 'skip')]
    xs0, xs1, v0, v1 = 0.95, 1.80, 0.8, 4.0; fx = lambda v: xs0 + (v - v0) / (v1 - v0) * (xs1 - xs0)
    ax.plot([fx(1)] * 2, [0.56, 1.92], color='k', lw=0.5, ls=(0, (1, 2)))
    for k, (nm, d, ic) in enumerate(rows_a):
        y = 0.74 + k * 0.35
        if ic == 'dyr': draw_shape(ax, dyr_m, 0.0, y, w=0.40, h=0.22)
        elif ic == 'hum': draw_shape(ax, hum_m, 0.12, y, w=0.30, h=0.27)
        elif ic == 'grop': cupmarks(ax, 0.02, y, 0.24)
        else: draw_shape(ax, ship_m, 0.0, y, w=0.42, h=0.2)
        M(ax, 0.84, y, nk(d['O_over_E'], 2), size=8, ha='right', va='center')
        ax.plot([fx(d['ki95'][0]), fx(d['ki95'][1])], [y, y], color='k', lw=0.8, solid_capstyle='butt'); ax.plot([fx(d['O_over_E'])], [y], 'o', color='k', ms=4)
    for v in (1, 2, 3, 4): M(ax, fx(v), 2.0, str(v), size=7.2, ha='center', va='top')
    S(ax, (xs0 + xs1) / 2, 2.2, 'gonger tilfeldig merking', size=8.6, ha='center', va='top')
    xb = 2.12; head(xb, 'b', 'ramme', 'botnnormalen peikar ned fallet')
    cx_, cy_, Rr = 3.02, 1.2, 0.56; hh_, ee = np.histogram(dv, np.arange(-180, 181, 15)); mx = hh_.max()
    for k, n_ in enumerate(hh_):
        if n_ == 0: continue
        phi = ee[k] + 7.5; r = Rr * n_ / mx; aa = np.radians(np.linspace(phi - 6.8, phi + 6.8, 12))
        ax.add_patch(Polygon(np.r_[[[cx_, cy_]], np.c_[cx_ + r * np.sin(aa), cy_ + r * np.cos(aa)]], closed=True, fc='k', ec='none'))
    tt = np.linspace(0, 2 * np.pi, 200); ax.plot(cx_ + Rr * np.cos(tt), cy_ + Rr * np.sin(tt), color='k', lw=0.4, ls=(0, (1, 2)))
    ax.annotate('', xy=(xb + 0.12, cy_ + 0.38), xytext=(xb + 0.12, cy_ - 0.3), arrowprops=dict(arrowstyle='-|>', color='k', lw=0.8, mutation_scale=7))
    S(ax, xb + 0.2, cy_ - 0.2, 'fall', size=8.6, va='center')
    M(ax, cx_, 2.0, f"{pros(P2['del_innan_45'])} innan 45°", size=8, ha='center', va='top')
    S(ax, cx_, 2.2, f"snitt cos {nk(P2['snitt_cos'], 2)}, stokka {nk(P2['null_snitt'], 2)}", size=8.6, ha='center', va='top')
    xc = 3.98; head(xc, 'c', 'retning', 'fartsretning hjå naboskip')
    draw_shape(ax, ship_m, xc + 0.05, 0.78, w=0.55, h=0.24, mirror=True); draw_shape(ax, ship_m, xc + 0.92, 0.78, w=0.55, h=0.24)
    n_h = round(P3['del_hogre'] * P3['n_med_retning']); n_v = P3['n_med_retning'] - n_h
    ax.annotate('', xy=(xc + 0.05, 1.03), xytext=(xc + 0.35, 1.03), arrowprops=dict(arrowstyle='-|>', color='k', lw=0.7, mutation_scale=6)); M(ax, xc + 0.42, 1.03, str(n_v), size=8, va='center')
    ax.annotate('', xy=(xc + 1.47, 1.03), xytext=(xc + 1.17, 1.03), arrowprops=dict(arrowstyle='-|>', color='k', lw=0.7, mutation_scale=6)); M(ax, xc + 1.10, 1.03, str(n_h), size=8, va='center', ha='right')
    xs0c, xs1c = xc + 0.08, xc + 1.48; gx_ = lambda v: xs0c + (v + 0.25) / 0.5 * (xs1c - xs0c); yc = 1.62
    ax.plot([xs0c, xs1c], [yc, yc], color='k', lw=0.45)
    for v in (-0.15, 0.15): ax.plot([gx_(v)] * 2, [yc - 0.12, yc + 0.05], color='k', lw=0.7)
    ax.plot([gx_(-0.15), gx_(0.15)], [yc - 0.12] * 2, color='k', lw=0.7); S(ax, gx_(0), yc - 0.17, 'fri', size=8.6, ha='center', va='baseline')
    ax.plot([gx_(P3['ki95'][0]), gx_(P3['ki95'][1])], [yc, yc], color='k', lw=1.6, solid_capstyle='butt'); ax.plot([gx_(P3['samsvar_minus_forventa'])], [yc], 'o', color='k', ms=4)
    for v, s_ in ((-0.15, '−0,15'), (0, '0'), (0.15, '0,15')): M(ax, gx_(v), yc + 0.1, s_, size=7.2, ha='center', va='top')
    M(ax, (xs0c + xs1c) / 2, 2.0, f"{nk(100 * P3['nabosamsvar'], 1)} % mot {nk(100 * P3['forventa'], 1)} %", size=8, ha='center', va='top')
    S(ax, (xs0c + xs1c) / 2, 2.2, 'same veg, målt mot stokka', size=8.6, ha='center', va='top')
    return fig

def fig26():
    W_, H_ = TW, 5.05; fig, ax = canvas(W_, H_)
    X = [2.42, 3.28, 4.14, 5.0]; v0, v1 = 0.42, 1.2
    TX(ax, 0.0, 0.2, 'a', size=11, va='baseline'); TX(ax, 0.17, 0.2, 'trinnet', size=10, va='baseline'); S(ax, 0.0, 0.39, 'ulikskap mot bakgrunnen, etter avstand', size=8.6, va='baseline')
    for x, s_ in zip(X, ['0–0,5 m', '0,5–2 m', '2–10 m', 'over 10 m']): TX(ax, x, 0.2, s_, size=9.4, ha='center', va='baseline')
    S(ax, X[0], 0.39, 'ei armlengd', size=8.6, ha='center', va='baseline')
    y_top0, rh, bh = 0.58, 0.6, 0.52
    for k, (nm, sub, vals, ic) in enumerate(serie):
        bt = y_top0 + k * rh; bb = bt + bh; yc = (bt + bb) / 2
        fy = lambda v: bb - (min(max(v, v0), v1) - v0) / (v1 - v0) * bh
        xs = X[:len(vals)]; ys = [fy(v['R']) for v in vals]
        ax.plot([X[0] - 0.25, xs[-1] + 0.05], [fy(1)] * 2, color='k', lw=0.5, ls=(0, (1, 2))); ax.plot(xs, ys, color='k', lw=0.9)
        for x, v in zip(xs, vals):
            lo, hi = v['ki95']; ax.plot([x, x], [fy(lo), fy(hi)], color='k', lw=0.65); ax.plot([x], [fy(v['R'])], 'o', color='k', ms=4.2)
            if lo < v0: ax.plot([x], [fy(v0)], marker='v', color='k', ms=3.2)
            if hi > v1: ax.plot([x], [fy(v1)], marker='^', color='k', ms=3.2)
        M(ax, X[0] - 0.14, ys[0], nk(vals[0]['R'], 2), size=7.8, ha='right', va='center'); M(ax, xs[-1] + 0.13, ys[-1], nk(vals[-1]['R'], 2), size=7.8, ha='left', va='center')
        if ic == 'skip': draw_shape(ax, ship_m, 0.0, yc, w=0.5, h=0.24)
        elif ic == 'hum': draw_shape(ax, hum_m, 0.14, yc, w=0.3, h=0.34)
        elif ic == 'grop': cupmarks(ax, 0.04, yc, 0.26)
        else:
            b_ = draw_shape(ax, ship_m, 0.0, yc - 0.03, w=0.5, h=0.2); yb = b_[1] + b_[3] + 0.05
            if ic == 'lengd':
                ax.plot([b_[0], b_[0] + b_[2]], [yb, yb], color='k', lw=0.7)
                for xx in (b_[0], b_[0] + b_[2]): ax.plot([xx, xx], [yb - 0.035, yb + 0.035], color='k', lw=0.7)
            else:
                for xx in np.linspace(b_[0] + 0.12, b_[0] + b_[2] - 0.12, 4): ax.plot([xx, xx], [yb - 0.035, yb + 0.035], color='k', lw=0.7)
        TX(ax, 0.66, yc - 0.02, nm, size=10, va='baseline'); S(ax, 0.66, yc + 0.16, sub, size=8.6, va='baseline')
    yb_ = y_top0 + 5 * rh + 0.06
    S(ax, 0.0, yb_ + 0.12, 'Det største spranget ligg ved ein halv meter, i alle fem måla.', size=8.6, va='baseline')
    ax.plot([X[2] - 0.2, X[2] + 0.05], [yb_ + 0.09] * 2, color='k', lw=0.5, ls=(0, (1, 2))); S(ax, X[2] + 0.11, yb_ + 0.12, 'som bakgrunnen (1)', size=8.6, va='baseline')
    ax.plot([0, W_], [yb_ + 0.3] * 2, color='k', lw=0.6)
    yb0 = yb_ + 0.56; TX(ax, 0.0, yb0, 'b', size=11, va='baseline'); TX(ax, 0.17, yb0, 'tre prosessar', size=10, va='baseline'); S(ax, 0.0, yb0 + 0.19, 'simulerte på dei 706 skipa', size=8.6, va='baseline')
    ax.plot([0.08], [yb0 + 0.47], 'o', color='k', ms=4); S(ax, 0.18, yb0 + 0.5, 'målt', size=8.6, va='baseline')
    ax.add_patch(Rectangle((0.03, yb0 + 0.62), 0.1, 0.07, fc='none', ec='k', lw=0.6)); S(ax, 0.18, yb0 + 0.69, '95 % av simuleringane', size=8.6, va='baseline')
    mods = [('økt', 'delt lokal effekt', T45g['økt']), ('nabokopi', 'kopierer næraste skip', T45g['nabokopi']), ('felles mal', 'éin mal for alle', T45g['mal'])]
    for (tit, sub, m_), x0 in zip(mods, [1.62, 2.93, 4.24]):
        TX(ax, x0, yb0, tit, size=10, va='baseline'); S(ax, x0, yb0 + 0.19, sub, size=8.6, va='baseline')
        bt, bb = yb0 + 0.3, yb0 + 0.86; xb = [x0 + 0.08 + i * 0.34 for i in range(4)]; fy = lambda v: bb - (min(max(v, 0.45), 1.4) - 0.45) / 0.95 * (bb - bt)
        ax.plot([xb[0] - 0.08, xb[-1] + 0.08], [fy(1)] * 2, color='k', lw=0.5, ls=(0, (1, 2)))
        poly = np.c_[xb + xb[::-1], [fy(v) for v in m_['R_lo']] + [fy(v) for v in m_['R_hi'][::-1]]]; ax.add_patch(Polygon(poly, closed=True, fc='none', ec='k', lw=0.6))
        ax.plot(xb, [fy(v) for v in obsR], 'o', color='k', ms=3.6)
        nin = sum(m_['klassar_innanfor']); S(ax, x0, bb + 0.17, {4: 'alle fire innanfor', 3: 'tre av fire innanfor', 2: 'to av fire innanfor', 1: 'éin av fire innanfor', 0: 'ingen innanfor'}[nin], size=8.6, va='baseline')
    return fig

def fig28():
    W_, H_ = TW, 3.05; fig, ax = canvas(W_, H_)
    TX(ax, 0.0, 0.2, 'endane', size=10, va='baseline'); S(ax, 0.0, 0.39, 'seks skip: venstre ende og', size=8.6, va='baseline'); S(ax, 0.0, 0.55, 'spegla høgre ende', size=8.6, va='baseline')
    xs_ = 1.55; gap = 0.2; hh = 0.5; Ms = [crop(s > 128) for s in STEMS]; ws = [hh * m.shape[1] / m.shape[0] for m in Ms]; sc = min(1.0, (W_ - 0.02 - xs_ - gap * 5) / sum(ws)); x = xs_
    for m, w in zip(Ms, ws):
        b_ = draw_shape(ax, m, x, 0.12, w=w * sc, h=hh * sc, anchor='lt'); x += b_[2] + gap
    ax.plot([0, W_], [0.86, 0.86], color='k', lw=0.6)
    TX(ax, 0.0, 1.12, 'ulikskap', size=10, va='baseline'); S(ax, 0.0, 1.31, 'i endane, mot bakgrunnen', size=8.6, va='baseline'); S(ax, 0.0, 1.47, 'skip frå same fase', size=8.6, va='baseline')
    X = [1.75 + i * 0.73 for i in range(6)]; bt, bb = 1.12, 2.3; v0, v1 = 0.6, 1.08; fy = lambda v: bb - (min(max(v, v0), v1) - v0) / (v1 - v0) * (bb - bt)
    ax.plot([X[0] - 0.25, X[-1] + 0.25], [fy(1)] * 2, color='k', lw=0.5, ls=(0, (1, 2))); S(ax, X[0] - 0.25, fy(1) - 0.06, 'som bakgrunnen', size=8.6, ha='left', va='baseline')
    ys = []
    for x, c_ in zip(X, cls28):
        d = R10j[c_]; lo, hi = d['ki95']; ys.append(fy(d['R']))
        ax.plot([x, x], [fy(lo), fy(hi)], color='k', lw=0.7); ax.plot([x], [fy(d['R'])], 'o', color='k', ms=4.4)
    ax.plot(X, ys, color='k', lw=0.9)
    for x, c_ in zip(X, cls28):
        d = R10j[c_]; M(ax, x, fy(d['ki95'][0]) + 0.06, nk(d['R'], 2), size=7.8, ha='center', va='top')
    for x, s_ in zip(X, lab28): TX(ax, x, bb + 0.42, s_, size=9.4, ha='center', va='baseline')
    S(ax, X[0], bb + 0.6, 'ei armlengd', size=8.6, ha='center', va='baseline'); S(ax, (X[4] + X[5]) / 2, bb + 0.6, 'mellom felt', size=8.6, ha='center', va='baseline')
    return fig

def fig03():
    W_, H_ = TW, 3.95; fig, ax = canvas(W_, H_)
    TX(ax, 0.0, 0.2, 'same målestokk', size=10, va='baseline'); S(ax, 0.0, 0.39, 'seks skip, kjølen ned', size=8.6, va='baseline')
    gap, minw = 0.07, 0.46; Ls_ = np.array([TB['L'][i] for i in sel6]); avail = W_ - 0.02 - gap * 5
    k_ = 1.0
    for _ in range(50): k_ *= avail / np.maximum(Ls_ * k_, minw).sum()
    x = 0.0; base = 0.98
    for i, L_ in zip(sel6, Ls_):
        slot = max(L_ * k_, minw); m = (HB[i][::-1] if UB['ud'][i] else HB[i]) > 0; mc = crop(m); hfrac = mc.shape[0] / mc.shape[1]
        b_ = draw_shape(ax, mc, x + slot / 2, base, w=L_ * k_, h=L_ * k_ * hfrac + 1e-9, anchor='cb'); M(ax, x + slot / 2, base + 0.16, f'{round(100 * L_)} cm', size=7.6, ha='center', va='baseline'); x += slot + gap
    xb0 = W_ - 0.5 * k_ - 0.02; ax.plot([xb0, xb0 + 0.5 * k_], [0.12, 0.12], color='k', lw=0.8); M(ax, xb0 + 0.25 * k_, 0.07, '50 cm', size=7.6, ha='center', va='bottom')
    ax.plot([0, W_], [1.36, 1.36], color='k', lw=0.6)
    x0v, x1v = 2.0, 4.55; fv = lambda v: x0v + v * (x1v - x0v); y0r, dr = 1.68, 0.38
    for v in (0, 1): ax.plot([fv(v)] * 2, [y0r - 0.22, y0r + 4 * dr + 0.18], color='k', lw=0.5, ls=(0, (1, 2)))
    for k, (nm, sub, d) in enumerate(rowsv):
        y = y0r + k * dr; TX(ax, 0.0, y, nm, size=10, va='baseline'); S(ax, 0.0, y + 0.17, sub, size=8.6, va='baseline')
        yy = y - 0.04; ax.plot([fv(d['ki95'][0]), fv(d['ki95'][1])], [yy, yy], color='k', lw=0.9, solid_capstyle='butt'); ax.plot([fv(d['b'])], [yy], 'o', color='k', ms=4.4)
        M(ax, x1v + 0.3, yy, nk(d['b'], 2), size=7.8, ha='left', va='center')
    yb = y0r + 4 * dr + 0.34
    for v, s_, t_ in ((0, '0', 'fast mål'), (1, '1', 'veks med lengda')): M(ax, fv(v), yb, s_, size=7.6, ha='center', va='baseline'); S(ax, fv(v), yb + 0.18, t_, size=8.6, ha='center', va='baseline')
    xbk = W_ - 0.2
    for (r0, r1, lab) in ((0, 2, 'skroget'), (3, 4, 'streken')):
        ya, yb2 = y0r + r0 * dr - 0.14, y0r + r1 * dr + 0.06; ax.plot([xbk - 0.06, xbk, xbk, xbk - 0.06], [ya, ya, yb2, yb2], color='k', lw=0.6)
        S(ax, xbk + 0.06, (ya + yb2) / 2, lab, size=8.6, rotation=270, ha='left', va='center')
    return fig

def S(ax, x, y, s, size=9, **k): return TX(ax, x, y, s, size=size, w='normal', st='italic', **k)

# ikon: verkelege figurar frå Bohuslän (HB), arkivet (T) og Aspeberget (HA)
hid = np.load(CACHE / 'menneske.npz', allow_pickle=True)['hid']
ship_m = (HB[26][::-1] if UB['ud'][26] else HB[26]); hum_m = mask_of_rings(contours(T[int(hid[0])])); dyr_m = HA[6][::-1]; grop_ms = [HA[1], HA[80], HA[262]]
for nm_, f_ in (('16-hjornet-i-tre-landskap', fig16), ('05-slag-ramme-retning', fig05), ('26-trinnet', fig26), ('28-stamnane', fig28), ('03-skipet-veks-i-lengda', fig03)): print(nm_, lagre(f_(), nm_))
