import argparse, collections, json, pathlib
import numpy as np, pandas as pd, pikepdf
from matplotlib.path import Path as MPath
from PIL import Image
from scipy import ndimage as ndi

PAINT = {'f', 'F', 'f*', 'S', 's', 'B', 'B*', 'b', 'b*', 'n'}
FEIL = {'O1263993', 'O368671', 'O368672', 'O371782'}
STOLAR = ['OK-09688', 'OK-07253', 'OK-1989-0002E', 'OK-1992-0122A', 'OK-1978-0217B', 'OK-02274', 'OK-09687', 'OK-17261',
          'OK-07283', 'OK-11529A', 'OK-06932']


def _m(ops):
    a, b, c, d, e, f = [float(x) for x in ops]
    return np.array([[a, b, 0], [c, d, 0], [e, f, 1]], float)


def _col(ops):
    v = [float(x) for x in ops]
    if len(v) == 1:
        return (v[0],) * 3
    if len(v) == 3:
        return tuple(v)
    if len(v) == 4:
        c, m, y, k = v
        return ((1 - c) * (1 - k), (1 - m) * (1 - k), (1 - y) * (1 - k))
    return (0, 0, 0)


def _run(stream, res, ctm0, out, gsdict):
    st = [dict(ctm=ctm0, fill=(0, 0, 0), stroke=(0, 0, 0), lw=1.0, fa=1.0, sa=1.0, dash=None)]
    verts, codes = [], []
    for operands, op in pikepdf.parse_content_stream(stream):
        o = str(op)
        s = st[-1]
        if o == 'q':
            st.append(dict(s))
        elif o == 'Q':
            st.pop()
        elif o == 'cm':
            s['ctm'] = _m(operands) @ s['ctm']
        elif o in ('g', 'rg', 'k', 'sc', 'scn'):
            s['fill'] = _col(operands)
        elif o in ('G', 'RG', 'K', 'SC', 'SCN'):
            s['stroke'] = _col(operands)
        elif o == 'w':
            s['lw'] = float(operands[0])
        elif o == 'd':
            s['dash'] = ([float(x) for x in operands[0]], float(operands[1]))
        elif o == 'gs':
            g = gsdict.get(str(operands[0])) if gsdict is not None else None
            if g is not None:
                if '/ca' in g:
                    s['fa'] = float(g['/ca'])
                if '/CA' in g:
                    s['sa'] = float(g['/CA'])
        elif o == 'm':
            verts.append(np.array([float(operands[0]), float(operands[1]), 1.0]) @ s['ctm']); codes.append(MPath.MOVETO)
        elif o == 'l':
            verts.append(np.array([float(operands[0]), float(operands[1]), 1.0]) @ s['ctm']); codes.append(MPath.LINETO)
        elif o == 'c':
            p = [float(x) for x in operands]
            for k in range(3):
                verts.append(np.array([p[2 * k], p[2 * k + 1], 1.0]) @ s['ctm']); codes.append(MPath.CURVE4)
        elif o in ('v', 'y'):
            p = [float(x) for x in operands]
            last = verts[-1] if verts else np.array([0, 0, 1.0])
            if o == 'v':
                pts = [last, np.array([p[0], p[1], 1.0]) @ s['ctm'], np.array([p[2], p[3], 1.0]) @ s['ctm']]
            else:
                q = np.array([p[2], p[3], 1.0]) @ s['ctm']
                pts = [np.array([p[0], p[1], 1.0]) @ s['ctm'], q, q]
            for q in pts:
                verts.append(q); codes.append(MPath.CURVE4)
        elif o == 'h':
            if verts:
                verts.append(verts[-1]); codes.append(MPath.CLOSEPOLY)
        elif o == 're':
            x, y, w, h = [float(v) for v in operands]
            for k, (px, py) in enumerate([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]):
                verts.append(np.array([px, py, 1.0]) @ s['ctm']); codes.append(MPath.MOVETO if k == 0 else MPath.LINETO)
            verts.append(verts[-1]); codes.append(MPath.CLOSEPOLY)
        elif o in PAINT:
            if verts and o != 'n':
                V = np.array([v[:2] for v in verts])
                out.append(dict(path=MPath(V, list(codes)), fill=o not in ('S', 's'), stroke=o in ('S', 's', 'B', 'B*', 'b', 'b*'),
                                fc=s['fill'], ec=s['stroke'], lw=s['lw'] * np.sqrt(abs(np.linalg.det(s['ctm'][:2, :2]))),
                                fa=s['fa'], sa=s['sa'], dash=s['dash'], evenodd=o in ('f*', 'B*', 'b*')))
            verts, codes = [], []
        elif o == 'Do':
            xo = res.XObject[str(operands[0])] if '/XObject' in res else None
            if xo is not None and str(xo.get('/Subtype')) == '/Form':
                M = _m(xo.Matrix) if '/Matrix' in xo else np.eye(3)
                sub = xo.get('/Resources', res)
                gd = sub.get('/ExtGState', gsdict) if hasattr(sub, 'get') else gsdict
                _run(xo, sub, M @ s['ctm'], out, gd)


def vektor(path, page=0):
    pdf = pikepdf.open(path)
    pg = pdf.pages[page]
    res = pg.Resources
    out = []
    _run(pg, res, np.eye(3), out, res.get('/ExtGState', None))
    return out, [float(x) for x in pg.MediaBox]


def ext(o):
    e = o['path'].get_extents()
    return (e.x0, e.y0, e.x1, e.y1)


def pj(path, T):
    V = np.asarray(path.vertices, float)
    return dict(v=np.round(T(V), 4).tolist(), c=[int(c) for c in path.codes])


def skip(bok, ut):
    o3, _ = vektor(bok / '03-skipet-veks-i-lengda.pdf')
    bar = ext(o3[7])
    s3 = 50.0 / (bar[2] - bar[0])
    skip3 = []
    for o in o3[1:7]:
        x0, y0, x1, y1 = ext(o)
        skip3.append(dict(lengd_cm=round((x1 - x0) * s3, 1), hogd_cm=round((y1 - y0) * s3, 1),
                          **pj(o['path'], lambda V, x0=x0, y0=y0: (V - [x0, y0]) * s3)))

    o2, _ = vektor(bok / '02-formrommet.pdf')
    AX = (51.0, 40.0, 353.6, 423.5)
    to_data = lambda V: np.c_[(V[:, 0] - AX[0]) / AX[2] * 0.5, -0.1 + (V[:, 1] - AX[1]) / AX[3] * 0.35]
    el = []
    for k, o in enumerate(o2):
        if k in (0, 1, 616, 617):
            continue
        x0, y0, x1, y1 = ext(o)
        kind = 'ramme' if k == 615 else ('skip' if (o['fill'] and o['fc'][0] == 0 and (x1 - x0) > 5) or (not o['fill'] and abs(o['lw'] - 0.9) < 0.05)
                                         else ('prikk' if o['fill'] else 'glyf'))
        el.append(dict(kind=kind, fill=bool(o['fill']), lw=round(o['lw'], 2), dash=o['dash'][0] if o['dash'] else None, **pj(o['path'], to_data)))

    o6, _ = vektor(bok / '06-omarbeiding-i-tid.pdf')
    bar6 = ext(o6[5])
    s6 = 50.0 / (bar6[2] - bar6[0])
    ar = lambda px: 1700 - (px - 45.6) / ((367.2 - 45.6) / 1400)
    omb = dict(skip=[], bogar=[], prikkar=[])
    namn = [('Tanum 18:1', 1, 2), ('Tanum 12:1', 2, 4), ('Tanum 12:1', 1, 2), ('Tanum 12:1', 1, 3)]
    for j in range(4):
        gam, ny = o6[1 + j], o6[6 + j]
        x0 = min(ext(gam)[0], ext(ny)[0])
        y0 = min(ext(gam)[1], ext(ny)[1])
        T = lambda V, x0=x0, y0=y0: (V - [x0, y0]) * s6
        omb['skip'].append(dict(stad=namn[j][0], fra=namn[j][1], til=namn[j][2], gamal=pj(gam['path'], T), ny=pj(ny['path'], T),
                                lengd_cm=round((max(ext(gam)[2], ext(ny)[2]) - x0) * s6, 1)))
    for k, n in zip(range(11, 15), (11, 5, 2, 1)):
        x0, y0, x1, y1 = ext(o6[k])
        omb['bogar'].append(dict(fra=round(ar(x0)), til=round(ar(x1)), lw=round(o6[k]['lw'], 2), n=n,
                                 **pj(o6[k]['path'], lambda V: np.c_[ar(V[:, 0]), (V[:, 1] - 44.9)])))
    for k, n in zip((21, 22), (2, 1)):
        x0, y0, x1, y1 = ext(o6[k])
        omb['prikkar'].append(dict(ar=round(ar((x0 + x1) / 2)), n=n))

    json.dump(dict(kjelde='03-skipet-veks-i-lengda.pdf', skip=skip3), open(ut / 'skip_lengd.json', 'w'))
    json.dump(dict(kjelde='02-formrommet.pdf', akse=dict(x=[0, 0.5], y=[-0.1, 0.25]), element=el), open(ut / 'formrom_skip.json', 'w'))
    json.dump(dict(kjelde='06-omarbeiding-i-tid.pdf', **omb), open(ut / 'omarbeiding_tid.json', 'w'))
    print(collections.Counter(e['kind'] for e in el))


def skjer(png):
    a = np.asarray(Image.open(png).convert('RGB')).astype(int)
    m = ndi.binary_opening((255 - a).max(2) > 24, iterations=1)
    lab, n = ndi.label(m)
    if n:
        sz = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, 1 + np.where(sz >= 0.004 * sz.max())[0])
    ys, xs = np.where(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = 700 / m.shape[0]
    im = Image.fromarray((m * 255).astype(np.uint8)).resize((max(1, round(m.shape[1] * k)), 700), Image.LANCZOS)
    return im.point(lambda v: 255 if v >= 128 else 0).convert('1')


def stolar(db, ut):
    api = pd.DataFrame(json.load(open(db / 'api.json'))['chairs']).set_index('id')
    sd = ut / 'stolar'
    sd.mkdir(parents=True, exist_ok=True)
    rad = []
    for cid in STOLAR:
        im = skjer(db / 'bguw' / f'{cid}_bguw.png')
        im.save(sd / f'{cid}.png', optimize=True)
        r = api.loc[cid]
        rad.append(dict(id=cid, namn=r['name'], datering=r['dating'], hogd_cm=r['height_cm'], sete_cm=r['seat_height_cm'], breidd_cm=r['width_cm'],
                        djupn_cm=r['depth_cm'], px_h=700, px_w=im.size[0], fyll=round(float(np.asarray(im).mean()), 3)))
    pd.DataFrame(rad).to_csv(sd / 'stolar.csv', index=False)
    print(len(rad), 'stolar')


def rutenett(db, reinsa, ut):
    d = pd.read_csv(reinsa, encoding='utf-8-sig')
    t = d[(d.vaksenstol == 1) & (d.maal_ok == 1) & (d.sete_ok == 1)].copy()
    t[['id', 'museum', 'H', 'B', 'D', 'sete', 'aar_fraa', 'aar_til']].to_csv(ut / 'opplaering_510.csv', index=False)
    xe, ye = np.arange(55, 156, 10), np.arange(30, 66, 5)
    t['ix'] = np.clip(np.searchsorted(xe, t.H.values, side='right') - 1, 0, len(xe) - 2)
    t['iy'] = np.clip(np.searchsorted(ye, t.sete.values, side='right') - 1, 0, len(ye) - 2)
    sd = ut / 'stolar'
    sd.mkdir(parents=True, exist_ok=True)
    rad = []
    for (iy, ix), c in t.groupby(['iy', 'ix']):
        n = len(c)
        xc, yc = (xe[ix] + xe[ix + 1]) / 2, (ye[iy] + ye[iy + 1]) / 2
        c = c.assign(dd=((c.H - xc) / 10) ** 2 + ((c.sete - yc) / 5) ** 2).sort_values('dd', kind='stable')
        c = c[~c.id.isin(FEIL) & c.id.map(lambda i: (db / 'bguw' / f'{i}_bguw.png').exists())]
        r = c.iloc[0]
        im = skjer(db / 'bguw' / f'{r.id}_bguw.png')
        im.save(sd / f'{r.id}.png', optimize=True)
        rad.append(dict(iy=iy, ix=ix, n=n, id=r.id, museum=r.museum, H=r.H, sete=r.sete,
                        D=r.D, B=r.B, aar=r.aar_fraa, px_h=700, px_w=im.size[0]))
    pd.DataFrame(rad).to_csv(ut / 'rutenett_val.csv', index=False)
    print(len(rad), 'celler,', len(t), 'stolar')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--bokfigurar', required=True)
    ap.add_argument('--stolar-db', required=True)
    ap.add_argument('--reinsa', required=True)
    ap.add_argument('--ut', required=True)
    a = ap.parse_args()
    ut = pathlib.Path(a.ut)
    ut.mkdir(parents=True, exist_ok=True)
    skip(pathlib.Path(a.bokfigurar), ut)
    stolar(pathlib.Path(a.stolar_db), ut)
    rutenett(pathlib.Path(a.stolar_db), a.reinsa, ut)
