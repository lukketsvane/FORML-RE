"""Beinbreidd frå fullt oppløyste foto (ikkje 512-silhuetten), for å unngå avrunding til heile punkt."""
import numpy as np, pandas as pd, os
from PIL import Image
from scipy import ndimage as ndi
from multiprocessing import Pool
UT = os.environ.get('UT', '/home/claude/stol'); STOLAR = os.environ.get('STOLAR', '/home/claude/src/stolar-db')
BG = np.array([254, 251, 251])
def ein(args):
    oid, H = args
    a = np.asarray(Image.open(f'{STOLAR}/STOLAR/bguw/{oid}_bguw.png').convert('RGB')).astype(int)
    diff = np.abs(a - BG).max(2).astype(np.float32)
    m = diff > 14
    m = ndi.binary_opening(m, iterations=1)
    lab, n = ndi.label(m)
    if n == 0: return oid, np.nan, 0
    area = ndi.sum(m, lab, range(1, n + 1)); keep = np.isin(lab, 1 + np.where(area >= max(200, 0.02 * area.max()))[0])
    ys, xs = np.where(keep); keep = keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cov = np.clip((diff[ys.min():ys.max() + 1, xs.min():xs.max() + 1] - 4) / 20, 0, 1) * ndi.binary_dilation(keep, iterations=1)
    h = keep.shape[0]; s = h / H
    band = slice(int(h * (1 - 0.15)), int(h * (1 - 0.03)))
    br, ns = [], []
    for row, crow in zip(keep[band], cov[band]):
        x = np.r_[0, row.astype(np.int8), 0]; dx = np.diff(x)
        st, en = np.where(dx == 1)[0], np.where(dx == -1)[0]
        ns.append(len(st))
        for a_, b_ in zip(st, en):
            br.append(crow[max(0, a_ - 1):b_ + 1].sum())       # delvis dekning i kantpunkta tel med
    if not br: return oid, np.nan, 0
    return oid, float(np.median(br) / s), int(np.median(ns))
if __name__ == '__main__':
    m = pd.read_csv(f'{UT}/meta.csv'); m = m[m.ok_cm]
    with Pool(4) as p:
        r = p.map(ein, list(zip(m.id, m.H)), chunksize=8)
    pd.DataFrame(r, columns=['id', 't_hi', 'ns_hi']).to_csv(f'{UT}/bein_hires.csv', index=False)
    print(len(r))
