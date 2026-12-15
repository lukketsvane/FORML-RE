# Methods: 24-mennesket.pdf
# 1. a: fire reglar teikna som strekar: kropp (H1), bein (H2), armar (H3), hovud (H4); til høgre H3 med armane på 0,21, 0,36 og 0,51 av høgda frå toppen, kvartilane i b.
# 2. b: dei 461 menneska i databasen sitt kuraterte utval (human-morphospace), kalkeringar teikna slik dei ligg på arket, ordna etter armhøgda: rada med størst breidd i dei øvre 65 % av figuren, delt på høgda.
# Methods: 25-samansetjingar.pdf
# 1. a til c: kartomriss frå Moyano Di Carlo (Aspeberget, Tanum), dreidde etter orienteringa til skipet eller hovudfiguren slik at opp i figuren er opp; grått er skipet eller dyret, svart mennesket eller hjulet.
# 2. a: dei fire menneska som står på dekket: høgare enn ein fjerdedel av skipshøgda over kjølen, lægre enn skipet er langt, og innanfor endane.
# 3. b: Tanum 12:1 med krigarane 267 og 65, hjula 90 og 89 og skipet 265; til høgre tre kalkeringar frå atlaset med eit hjul der kroppen skulle vore.
# 4. c: hjulet 255 over skipa 137, 235 og 236; sola 64 mellom hjortane 77 og 212. Strekane er 20 cm.
import numpy as np, pickle, types, subprocess
if 'A_att' not in globals():
    MOY = pathlib.Path('/mnt/user-data/uploads/petroglyf.iverfinne.no/database/.local/pilots/moyano/extracted/data')
    src = subprocess.run(['git', '-C', str(REPO), 'show', 'origin/main:scripts/import_moyano_pilot.py'], capture_output=True, text=True).stdout
    mp = types.ModuleType('moyano_pilot'); mp.__file__ = str(REPO / 'scripts' / 'import_moyano_pilot.py'); exec(compile(src, 'import_moyano_pilot.py', 'exec'), mp.__dict__)
    A_att = mp.read_dbf(MOY / 'shp/AspebergetFigures.dbf'); A_geo = mp.read_polygonz_shapefile(MOY / 'shp/AspebergetFigures.shp')
a_or = np.array([float(r['Orient']) for r in A_att])
def ringar_m(j): return [np.asarray(q, float)[:, :2] for q in A_geo['records'][j]['rings']]
def senter(js): A_ = np.vstack([np.vstack(ringar_m(j)) for j in js]); return (A_.max(0) + A_.min(0)) / 2
def dreie(R, c0, deg):
    al = np.radians(deg); Rm = np.array([[np.cos(al), -np.sin(al)], [np.sin(al), np.cos(al)]]); return [(q - c0) @ Rm.T for q in R]
def scene(ax, grå, svart, ref, x, y, k, c0=None, deg=None):
    js = list(grå) + list(svart); c0 = senter(js) if c0 is None else c0; deg = ((a_or[ref] if np.isfinite(a_or[ref]) else 180.0) - 180.0) if deg is None else deg
    for j in grå: put_rings(ax, dreie(ringar_m(j), c0, deg), x, y, k, fc='0.62')
    for j in svart: put_rings(ax, dreie(ringar_m(j), c0, deg), x, y, k, fc='k')
def omfang(js, ref, deg=None):
    c0 = senter(js); deg = ((a_or[ref] if np.isfinite(a_or[ref]) else 180.0) - 180.0) if deg is None else deg; A_ = np.vstack([np.vstack(dreie(ringar_m(j), c0, deg)) for j in js]); return A_.min(0), A_.max(0)
def strek_mal(ax, x, y, k, cm=20, txt=True):
    ax.plot([x, x + k * cm / 100], [y, y], color='k', lw=0.8, solid_capstyle='butt')
    if txt: ax.text(x + k * cm / 200, y - 0.04, f'{cm} cm', ha='center', va='top', fontsize=7)
def menneske_skjema(ax, x, y, h, armar=0.36, bein=True, hovud=True, kropp=True, fc='k', lw=1.6):
    top = y + h / 2; bot = y - h / 2; hb = 0.30 * h
    if kropp: ax.plot([x, x], [bot + (hb if bein else 0), top - (0.10 * h if hovud else 0)], color=fc, lw=lw, solid_capstyle='round')
    if bein: ax.plot([x - 0.16 * h, x, x + 0.16 * h], [bot, bot + hb, bot], color=fc, lw=lw, solid_capstyle='round', solid_joinstyle='round')
    if armar is not None: ya = top - armar * h; ax.plot([x - 0.2 * h, x + 0.2 * h], [ya, ya], color=fc, lw=lw, solid_capstyle='round')
    if hovud: ax.add_patch(plt.Circle((x, top - 0.05 * h), 0.075 * h, color=fc, lw=0))
def teikn_fig24(hid, ay, H=4.35):
    fig = plt.figure(figsize=(TW, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, TW); ax.set_ylim(0, H); ax.set_aspect('equal'); ax.axis('off')
    ax.text(0, H - 0.08, 'a', fontsize=10, fontweight='bold', va='top'); y0 = H - 0.55; h = 0.62; X = [0.25, 0.95, 1.65, 2.35, 3.05]
    ax.add_patch(plt.Circle((X[0], y0), 0.035, color='k', lw=0))
    steg = [dict(armar=None, bein=False, hovud=False), dict(armar=None, bein=True, hovud=False), dict(armar=0.36, bein=True, hovud=False), dict(armar=0.36, bein=True, hovud=True)]
    for j, kw in enumerate(steg): menneske_skjema(ax, X[j + 1], y0, h, **kw)
    for j in range(4):
        ax.annotate('', xy=(X[j + 1] - 0.2, y0), xytext=(X[j] + 0.17, y0), arrowprops=dict(arrowstyle='-|>', lw=0.6, color='k', mutation_scale=6, shrinkA=0, shrinkB=0)); ax.text((X[j] + X[j + 1]) / 2 - 0.01, y0 + 0.07, f'H{j + 1}', ha='center', va='bottom', fontsize=8.5)
    for j, a_ in enumerate([0.21, 0.36, 0.51]):
        xx = 3.95 + j * 0.55; menneske_skjema(ax, xx, y0, h, armar=a_, fc='0.45'); ax.text(xx, y0 - h / 2 - 0.06, nk(a_), ha='center', va='top', fontsize=7.5)
    ax.text(4.50, y0 + h / 2 + 0.06, 'H3', ha='center', va='bottom', fontsize=8.5)
    ax.text(0, H - 1.28, 'b', fontsize=10, fontweight='bold', va='top'); o = np.argsort(ay); ncol = 31; cs_ = TW / ncol; ytop = H - 1.42
    for n_, j in enumerate(o):
        r_, c_ = divmod(n_, ncol); P = [np.c_[p[:, 0], 100 - p[:, 1]] for p in contours(T[int(hid[j])])]; A_ = np.vstack(P); cc = (A_.max(0) + A_.min(0)) / 2; s = np.abs(A_ - cc).max()
        put_rings(ax, [(p - cc) / s for p in P], c_ * cs_ + cs_ / 2, ytop - r_ * cs_ - cs_ / 2, cs_ * 0.44)
    return fig
def teikn_fig25(atlas_hjulkropp, H=4.9):
    fig = plt.figure(figsize=(TW, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, TW); ax.set_ylim(0, H); ax.set_aspect('equal'); ax.axis('off')
    # a: menneske på dekket
    ax.text(0, H - 0.08, 'a', fontsize=10, fontweight='bold', va='top')
    par = [([293, 299], [252], 293), ([272], [275], 272), ([625], [626], 625), ([718], [660], 718)]
    w = []; 
    for g, s_, ref in par: lo, hi = omfang(g + s_, ref); w.append(hi - lo)
    w = np.array(w); k = min(1.22 / w[:, 0].max(), 0.95 / w[:, 1].max())
    for n_, (g, s_, ref) in enumerate(par): scene(ax, g, s_, ref, 0.70 + n_ * 1.38, H - 0.72, k)
    strek_mal(ax, 0.10, H - 1.33, k)
    # b: hjulet i kroppen
    yb = H - 2.35; ax.text(0, yb + 0.78, 'b', fontsize=10, fontweight='bold', va='top')
    js = [265, 267, 65, 90, 89]; lo, hi = omfang(js, 265); kb = min(2.3 / (hi - lo)[0], 1.35 / (hi - lo)[1])
    scene(ax, [265], [267, 65, 90, 89], 265, 1.25, yb, kb); strek_mal(ax, 0.10, yb - 0.72, kb)
    for n_, (i, st) in enumerate(atlas_hjulkropp):
        P = [np.c_[p[:, 0], 100 - p[:, 1]] for p in contours(T[int(i)])]; A_ = np.vstack(P); cc = (A_.max(0) + A_.min(0)) / 2; s = np.abs(A_ - cc).max()
        xx = 3.05 + n_ * 0.86; put_rings(ax, [(p - cc) / s for p in P], xx, yb + 0.05, 0.40); ax.text(xx, yb - 0.45, st, ha='center', va='top', fontsize=7, linespacing=0.95)
    # c: hjulet over skipa, sola mellom hjortane
    yc = H - 3.95; ax.text(0, yc + 0.78, 'c', fontsize=10, fontweight='bold', va='top')
    js = [255, 137, 235, 236]; lo, hi = omfang(js, 137); kc = min(2.4 / (hi - lo)[0], 1.3 / (hi - lo)[1]); scene(ax, [137, 235, 236], [255], 137, 1.35, yc, kc); strek_mal(ax, 0.10, yc - 0.75, kc)
    js = [64, 77, 212]; lo, hi = omfang(js, 77, 0.0); kd = min(2.3 / (hi - lo)[0], 1.3 / (hi - lo)[1]); scene(ax, [77, 212], [64], 77, 4.15, yc, kd, deg=0.0); strek_mal(ax, 3.0, yc - 0.75, kd)
    return fig
