"""Rett opp alle skip i svart-kvitt-kalkering: lengdeakse vassrett, same lengd, spegling og opp/ned mot snittet."""
import sys; sys.path.insert(0, '/home/claude/utf')
from felles import *

W, H, KJOL = 160, 96, 72
def opprett(i, R=256):
    m = rast(i, R); ys, xs = np.nonzero(m)
    if len(xs) < 30: return None
    P = np.c_[xs, ys].astype(np.float32); c = P.mean(0); C = np.cov((P - c).T); ev, V = np.linalg.eigh(C)
    ang = np.degrees(np.arctan2(V[1, 1], V[0, 1]))          # hovudakse
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), ang, 1.0)
    r = cv2.warpAffine(m, M, (R, R), flags=cv2.INTER_LINEAR, borderValue=0)
    ys, xs = np.nonzero(r > 64)
    if len(xs) < 30: return None
    r = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = r.shape
    if w < 2.2 * h: return None                              # berre langstrakte skip
    nh = max(1, int(round(h * W / w))); s = cv2.resize(r, (W, nh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    return s, ang, w / h

def plasser(s):
    """kjølen (lågaste blekk i midtre tredel) på rad KJOL"""
    nh = s.shape[0]; mid = s[:, int(W * 0.35):int(W * 0.65)] > 0.5
    rows = np.nonzero(mid.any(1))[0]; b = rows.max() if len(rows) else nh - 1
    out = np.zeros((H, W), np.float32); y0 = KJOL - b
    a0, a1 = max(0, y0), min(H, y0 + nh); out[a0:a1] = s[a0 - y0:a1 - y0]
    return out

if __name__ == '__main__':
    ids = np.where((cls == 'bronze_age_ship') & keep & (med == 'bw_tracing'))[0]
    inkf = np.array([(rast(i, 64) > 0).mean() for i in ids]); ids = ids[(inkf > 0.03) & (inkf < 0.5)]
    S0, ok, ang, asp = [], [], [], []
    for i in ids:
        r = opprett(i)
        if r is None: continue
        S0.append(r[0]); ok.append(i); ang.append(r[1]); asp.append(r[2])
    ok = np.array(ok); ang = np.array(ang)
    def blur(a): return cv2.GaussianBlur(a, (0, 0), 2.0)
    def sentrer(s):
        out = np.zeros((H, W), np.float32); nh = min(s.shape[0], H); y0 = (H - nh) // 2; out[y0:y0 + nh] = s[:nh]; return out
    B = np.array([blur(sentrer(s)) for s in S0])
    ref = B[np.abs(ang) < 10].mean(0)                      # start: skip som alt ligg vassrett på arket
    for it in range(5):
        cand = [B, B[:, :, ::-1], B[:, ::-1, :], B[:, ::-1, ::-1]]
        sc = np.stack([(c * ref).sum((1, 2)) / (np.linalg.norm(c.reshape(len(c), -1), axis=1) * np.linalg.norm(ref) + 1e-9) for c in cand], 1)
        best = sc.argmax(1); ref = np.mean([cand[b][k] for k, b in enumerate(best)], 0)
    flipx = np.isin(best, (1, 3)); flipy = np.isin(best, (2, 3))
    Xa, kap, rho = [], [], []
    for s, fx, fy in zip(S0, flipx, flipy):
        if fx: s = s[:, ::-1]
        if fy: s = s[::-1, :]
        x = plasser(s); Xa.append(x)
        ink = x > 0.5; cols = ink.any(0); bot = np.where(cols, H - 1 - np.argmax(ink[::-1], 0), np.nan)
        top = np.where(cols, np.argmax(ink, 0), np.nan); u = (np.arange(W) + 0.5) / W
        bmid = np.nanmax(bot[(u > 0.35) & (u < 0.65)]); bend = np.nanmean(bot[((u > 0.15) & (u < 0.2)) | ((u > 0.8) & (u < 0.85))])
        tl = np.nanmin(top[u < 0.12]); tr = np.nanmin(top[u > 0.88])
        kap.append((bmid - bend) / W); rho.append((bmid - (tl + tr) / 2) / W)
    Xa = np.array(Xa)
    np.savez_compressed(CACHE / 'skip.npz', X=Xa.astype(np.float16), ids=ok, flipx=flipx, flipy=flipy, ang=ang, asp=np.array(asp), kap=np.array(kap), rho=np.array(rho))
    print('skip i alt', len(ids), 'retta', len(ok), 'speglar', flipx.sum(), 'opp ned', flipy.sum())
    print('kappa', np.nanpercentile(kap, [1, 5, 25, 50, 75, 95, 99]).round(3), 'rho', np.nanpercentile(rho, [1, 5, 25, 50, 75, 95, 99]).round(3))
