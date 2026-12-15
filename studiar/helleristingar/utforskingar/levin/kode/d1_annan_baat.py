"""D1: ein annan båt i atlaset. Rett opp steinalderbåtane (og bronsealderskip i same medium) med same røyrleidning som e0_skip,
mål κ, ρ og asymmetri, og samanlikn med bronsealderskipa. Medium kontrollert: gnidning mot gnidning."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from e0_skip import opprett, plasser, W, H, KJOL

def blur(a): return cv2.GaussianBlur(a, (0, 0), 2.0)
SK = np.load(CACHE / 'skip.npz'); REF = blur(SK['X'].astype(np.float32).mean(0))

def maal(x):
    ink = x > 0.5; cols = ink.any(0); bot = np.where(cols, H - 1 - np.argmax(ink[::-1], 0), np.nan)
    top = np.where(cols, np.argmax(ink, 0), np.nan); u = (np.arange(W) + 0.5) / W
    bmid = np.nanmax(bot[(u > 0.35) & (u < 0.65)]); bend = np.nanmean(bot[((u > 0.15) & (u < 0.2)) | ((u > 0.8) & (u < 0.85))])
    tl = np.nanmin(top[u < 0.12]); tr = np.nanmin(top[u > 0.88])
    kap = (bmid - bend) / W; rho = (bmid - (tl + tr) / 2) / W
    hi, lo = (bmid - min(tl, tr)) / W, (bmid - max(tl, tr)) / W          # høg og låg stamn
    return kap, rho, hi, lo

def rett(ids, terskel=2.2):
    """opprett, vel spegling/opp-ned mot skipssnittet (plassert form), mål"""
    out = dict(ids=[], X=[], kap=[], rho=[], hi=[], lo=[], asp=[], flip=[])
    for i in ids:
        r = opprett(i) if terskel == 2.2 else opprett_t(i, terskel)
        if r is None: continue
        s = r[0]; cand = [s, s[:, ::-1], s[::-1, :], s[::-1, ::-1]]
        P = [plasser(c) for c in cand]; sc = [(blur(p) * REF).sum() / (np.linalg.norm(blur(p)) * np.linalg.norm(REF) + 1e-9) for p in P]
        b = int(np.argmax(sc)); x = P[b]
        k, rh, hi, lo = maal(x)
        if not np.isfinite([k, rh, hi, lo]).all(): continue
        out['ids'].append(i); out['X'].append(x); out['kap'].append(k); out['rho'].append(rh); out['hi'].append(hi); out['lo'].append(lo)
        out['asp'].append(r[2]); out['flip'].append(b)
    return {k: np.array(v) for k, v in out.items()}

def opprett_t(i, t, R=256):
    import e0_skip as e
    m = rast(i, R); ys, xs = np.nonzero(m)
    if len(xs) < 30: return None
    P = np.c_[xs, ys].astype(np.float32); c = P.mean(0); C = np.cov((P - c).T); ev, V = np.linalg.eigh(C)
    ang = np.degrees(np.arctan2(V[1, 1], V[0, 1]))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), ang, 1.0)
    r = cv2.warpAffine(m, M, (R, R), flags=cv2.INTER_LINEAR, borderValue=0)
    ys, xs = np.nonzero(r > 64)
    if len(xs) < 30: return None
    r = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = r.shape
    if w < t * h: return None
    nh = max(1, int(round(h * W / w)))
    if nh > H: return None
    s = cv2.resize(r, (W, nh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    return s, ang, w / h

def gruppe(namn):
    if namn == 'stein': m = (cls == 'stone_age_boat') & keep
    else: m = (cls == 'bronze_age_ship') & keep & (med == namn)
    ids = np.where(m)[0]
    inkf = np.array([(rast(i, 64) > 0).mean() for i in ids]); return ids[(inkf > 0.03) & (inkf < 0.5)], len(ids)

if __name__ == '__main__':
    R = {}
    for g in ['stein', 'rubbing_frottage', 'rti_3d']:
        ids, n0 = gruppe(g)
        for t in (2.2, 1.6):
            R[(g, t)] = rett(ids, t); R[(g, t)]['n0'] = n0
            print(g, t, 'i alt', n0, 'blekk ok', len(ids), 'retta', len(R[(g, t)]['ids']))
    # kontroll: same metode på bw-skipa, samsvar med e0
    rng = np.random.default_rng(SEED); sub = rng.choice(SK['ids'], 400, replace=False)
    R[('bw', 2.2)] = rett(sub, 2.2)
    o = {int(i): k for i, k in zip(SK['ids'], SK['kap'])}
    print('bw kontroll: n', len(R[('bw', 2.2)]['ids']), 'median |Δκ| mot e0', np.median(np.abs(R[('bw', 2.2)]['kap'] - np.array([o[int(i)] for i in R[('bw', 2.2)]['ids']]))))
    ids16, _ = gruppe('bw_tracing'); R[('bw', 1.6)] = rett(rng.choice(ids16, 800, replace=False), 1.6)
    pickle.dump(R, open(CACHE / 'd1_rett.pkl', 'wb'))
