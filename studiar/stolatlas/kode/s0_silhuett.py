"""s0: trekk ut svart silhuett av kvart bakgrunnsfjerna foto i STOLAR.

Inn:  $STOLAR/STOLAR/bguw/*.png, $STOLAR/analyse/data/stolar_reinsa.csv, $STOLAR/STOLAR/api.json
Ut:   $UT/sil/<id>.png   (1-bits silhuett, beskoren, lengste side 512 px)
      $UT/sil.npz        (64x64-raster, spegla raster, symmetri, fyllgrad, høgd/breidd i px)
      $UT/meta.csv       (éi rad per stol med silhuett)
"""
import os, sys, json, numpy as np, pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from multiprocessing import Pool

STOLAR = os.environ.get('STOLAR', '/home/claude/src/stolar-db')
UT = os.environ.get('UT', '/home/claude/stol')
os.makedirs(f'{UT}/sil', exist_ok=True)
BG = np.array([254, 251, 251])
R = 64


def raster(m, n=R):
    """Silhuett inn i n x n, lik skala på begge aksar, botn mot golvet, midtstilt."""
    h, w = m.shape
    s = (n - 2) / max(h, w)
    im = Image.fromarray((m * 255).astype(np.uint8)).resize((max(1, round(w * s)), max(1, round(h * s))), Image.BILINEAR)
    a = np.zeros((n, n), np.float32)
    hh, ww = im.size[1], im.size[0]
    y0, x0 = n - 1 - hh, (n - ww) // 2
    a[y0:y0 + hh, x0:x0 + ww] = np.asarray(im, np.float32) / 255
    return a


def ein(fil):
    oid = fil[:-len('_bguw.png')]
    try:
        a = np.asarray(Image.open(f'{STOLAR}/STOLAR/bguw/{fil}').convert('RGB')).astype(int)
    except Exception:
        return None
    m = np.abs(a - BG).max(2) > 14
    m = ndi.binary_opening(m, iterations=1)
    lab, n = ndi.label(m)
    if n == 0:
        return None
    area = ndi.sum(m, lab, range(1, n + 1))
    keep = np.isin(lab, 1 + np.where(area >= max(200, 0.02 * area.max()))[0])
    # fyll berre små hol (støy i tekstil), store opningar i ryggen står
    hol = ndi.binary_fill_holes(keep) & ~keep
    hl, hn = ndi.label(hol)
    if hn:
        ha = ndi.sum(hol, hl, range(1, hn + 1))
        keep |= np.isin(hl, 1 + np.where(ha < 400)[0])
    ys, xs = np.where(keep)
    m = keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape
    s = 512 / max(h, w)
    Image.fromarray((~m * 255).astype(np.uint8)).resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS) \
        .point(lambda v: 255 if v > 127 else 0).convert('1').save(f'{UT}/sil/{oid}.png', optimize=True)
    r = raster(m)
    sym = (np.minimum(m, m[:, ::-1]).sum() / max(1, np.maximum(m, m[:, ::-1]).sum()))
    # tyngdepunkt-skeivleik: spegl slik at tyngda ligg til venstre (likare 3/4-vinklar)
    cx = (np.arange(w) * m.sum(0)).sum() / m.sum() / w
    return dict(id=oid, h_px=h, w_px=w, fyll=float(m.mean()), sym=float(sym), cx=float(cx), r=r)


if __name__ == '__main__':
    filer = sorted(f for f in os.listdir(f'{STOLAR}/STOLAR/bguw') if f.endswith('_bguw.png'))
    with Pool(4) as p:
        res = [x for x in p.imap(ein, filer, chunksize=8) if x]
    tab = pd.read_csv(f'{STOLAR}/analyse/data/stolar_reinsa.csv')
    api = {c['id']: c for c in json.load(open(f'{STOLAR}/STOLAR/api.json'))['chairs']}
    rows = []
    for x in res:
        c = api.get(x['id'], {})
        rows.append(dict(id=x['id'], h_px=x['h_px'], w_px=x['w_px'], fyll=x['fyll'], sym=x['sym'], cx=x['cx'],
                         materialar=c.get('materials', ''), namn=c.get('name', ''), designar=c.get('designer', ''),
                         rygg_type=c.get('rygg_type', ''), ornament=c.get('ornament_nivaa', '')))
    meta = pd.DataFrame(rows).merge(tab, on='id', how='left')
    R_ = np.stack([x['r'] for x in res])
    np.savez_compressed(f'{UT}/sil.npz', ids=np.array([x['id'] for x in res]), r=R_)
    meta.to_csv(f'{UT}/meta.csv', index=False)
    print(len(res), 'silhuettar;', meta.vaksenstol.fillna(0).sum(), 'vaksenstolar;', meta.maal_ok.fillna(0).sum(), 'med mål')
