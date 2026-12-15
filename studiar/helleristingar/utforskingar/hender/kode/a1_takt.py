"""A1: takta og streken i heile atlaset. For kvart retta skip: lengd på arket (pikslar), strekbreidd, tal mannskapsstrekar og avstanden mellom dei.
Innan same ark er målestokken den same, så eksponenten i  avstand ∝ lengd^γ  kan målast utan meter."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from scipy.signal import find_peaks
from scipy.ndimage import distance_transform_edt
WW = 480
def hogopp(i, fx, fy, R=640):
    m = rast(i, R); ys, xs = np.nonzero(m)
    if len(xs) < 30: return None
    P = np.c_[xs, ys].astype(np.float32); c = P.mean(0); ev, V = np.linalg.eigh(np.cov((P - c).T)); ang = np.degrees(np.arctan2(V[1, 1], V[0, 1]))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), ang, 1.0); r = cv2.warpAffine(m, M, (R, R), flags=cv2.INTER_LINEAR, borderValue=0)
    ys, xs = np.nonzero(r > 64)
    if len(xs) < 30: return None
    r = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = r.shape
    s = cv2.resize(r, (WW, max(1, int(round(h * WW / w)))), interpolation=cv2.INTER_AREA) > 96
    if fx: s = s[:, ::-1]
    if fy: s = s[::-1, :]
    return s, w * 100.0 / (R - 1)                         # silhuett (bool), lengd i thumb-einingar
def maal(s):
    """strekbreidd (median 2·avstandstransform på ryggen), mannskapsstrekar: tal, medianavstand, alt i einingar av skipslengda"""
    dt = distance_transform_edt(s); nh = s.shape[0]
    rygg = (dt >= cv2.dilate(dt.astype(np.float32), np.ones((3, 3), np.uint8)) - 1e-6) & s; w = 2 * np.median(dt[rygg]) / WW if rygg.any() else np.nan
    cols = s.any(0); top = np.where(cols, np.argmax(s, 0), nh).astype(float); bot = np.where(cols, nh - 1 - np.argmax(s[::-1], 0), 0).astype(float)
    u = (np.arange(WW) + 0.5) / WW; mid = (u > 0.14) & (u < 0.86); h = (bot - top)[mid]                    # høgd over kjølen i midtpartiet
    pk, pr = find_peaks(h, prominence=0.018 * WW, width=(None, 0.045 * WW), distance=0.012 * WW)
    if len(pk) >= 4:
        d = np.diff(pk) / WW; med_ = np.median(d); jamn = np.mean(np.abs(d - med_) < 0.35 * med_)
        return w, len(pk), med_, jamn, float(np.median(h) / WW)
    return w, len(pk), np.nan, np.nan, float(np.median(h) / WW)
if __name__ == '__main__':
    z = np.load(CACHE / 'skip.npz'); ids = z['ids']; fx, fy = z['flipx'], z['flipy']
    sk = np.zeros(N); 
    for s_ in SCENES:
        for m in s_['members']: sk[int(m[0])] = m[1]
    out = []
    for i, a, b in zip(ids, fx, fy):
        r = hogopp(int(i), a, b)
        if r is None: out.append([np.nan] * 6); continue
        s, lt = r; w, n, d, j, hh = maal(s); out.append([lt * sk[i], w, n, d, j, hh])
    A = np.array(out); np.save(CACHE / 'a1_takt.npy', A)
    L, w, n, d, j, hh = A.T; ok = np.isfinite(d) & (j >= 0.6) & (L > 0)
    print('skip', len(ids), '| med ≥4 jamne strekar', ok.sum(), '| median tal strekar', np.median(n[ok]), '| avstand/lengd median', np.median(d[ok]).round(3), '| strekbreidd/lengd median', np.nanmedian(w).round(4), '| avstand/breidd median', np.median(d[ok] / w[ok]).round(2))
