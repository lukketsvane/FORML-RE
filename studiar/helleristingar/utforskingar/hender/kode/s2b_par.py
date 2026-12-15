"""S2b: godkjende arkpar (≥6 treff), figurpar, formlikskap etter rotasjon, og kva slags par det er."""
import sys, pickle, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *
P = pickle.load(open(CACHE / 's2_par.pkl', 'rb'))
def norm(i, rot=0.0, R=128, ut=48):
    m = rast(i, R)
    if abs(rot) > 1e-3:
        M = cv2.getRotationMatrix2D((R / 2, R / 2), -np.degrees(rot), 0.68); m = cv2.warpAffine(m, M, (R, R), flags=cv2.INTER_LINEAR, borderValue=0)
    ys, xs = np.nonzero(m > 64)
    if len(xs) < 5: return np.zeros((ut, ut), np.float32)
    c = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = c.shape; s = (ut - 4) / max(h, w)
    c = cv2.resize(c, (max(1, int(round(w * s))), max(1, int(round(h * s)))), interpolation=cv2.INTER_AREA)
    o = np.zeros((ut, ut), np.float32); y0 = (ut - c.shape[0]) // 2; x0 = (ut - c.shape[1]) // 2; o[y0:y0 + c.shape[0], x0:x0 + c.shape[1]] = c / 255.0
    return cv2.GaussianBlur(o, (0, 0), 1.2)
def kor(a, b, rot):
    A = norm(a, rot).ravel(); B = norm(b).ravel(); return float(A @ B / (np.linalg.norm(A) * np.linalg.norm(B) + 1e-9))
if __name__ == '__main__':
    rows = []
    for a, b, k, pairs, al, be in P['res']:
        if k < 6: continue
        for i, j in pairs: rows.append(dict(a=i, b=j, sa=a, sb=b, k=k, rot=float(np.angle(al)), skala=float(abs(al)), kor=kor(i, j, float(np.angle(al))), ma=med[i], mb=med[j], ca=cls[i], cb=cls[j]))
    print('arkpar', sum(1 for r in P['res'] if r[2] >= 6), 'figurpar', len(rows))
    rot = np.degrees([r['rot'] for r in rows]); print('rotasjon (grader) kvantilar', np.percentile(rot, [1, 10, 25, 50, 75, 90, 99]).round(1), 'andel |rot|<10:', (np.abs(rot) < 10).mean().round(2))
    print('medium', collections.Counter(tuple(sorted((r['ma'][:3], r['mb'][:3]))) for r in rows))
    print('klasse lik', np.mean([r['ca'] == r['cb'] for r in rows]).round(2), collections.Counter(r['ca'] for r in rows).most_common(6))
    c = np.array([r['kor'] for r in rows]); print('formkorrelasjon kvantilar', np.percentile(c, [5, 25, 50, 75, 95]).round(2), 'andel >0,97', (c > 0.97).mean().round(2), '>0,9', (c > 0.9).mean().round(2))
    print('berg', collections.Counter(site[r['a']][:28] for r in rows).most_common(12))
    pickle.dump(rows, open(CACHE / 's2_figurpar.pkl', 'wb'))
