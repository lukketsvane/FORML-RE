"""D1 del 3: kan heile omrisset skilje nord frå sør i same medium? Logistisk regresjon på 20 PC-ar, kryssvalidert over berg,
med nullfordeling frå å stokke gruppene på bergnivå. Og kvar skil dei seg: snittsilhuettar og asymmetri i stamnane."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score
G = pickle.load(open(CACHE / 'd1_grupper.pkl', 'rb'))

def feat(X): B = np.array([cv2.GaussianBlur(x.astype(np.float32), (0, 0), 2)[::2, ::2].ravel() for x in X]); return B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-9)
def auc(F, y, s, k=5, seed=0):
    p = np.zeros(len(y)); us = np.unique(s); rng = np.random.default_rng(seed); perm = dict(zip(us, rng.permutation(len(us))))
    g = np.array([perm[v] for v in s])
    for tr, te in GroupKFold(k).split(F, y, g % k if len(us) > k else g):
        w = np.where(y[tr] == 1, 0.5 / y[tr].mean(), 0.5 / (1 - y[tr].mean()))
        c = LogisticRegression(C=0.5, max_iter=2000).fit(F[tr], y[tr], sample_weight=w); p[te] = c.predict_proba(F[te])[:, 1]
    return roc_auc_score(y, p)
def prov(a, b, nperm=150, maxn=600, seed=1):
    rng = np.random.default_rng(SEED + seed); A, B = G[a], G[b]
    ib = np.arange(len(B['ids']))
    if len(ib) > maxn: ib = rng.choice(ib, maxn, replace=False)
    X = np.r_[A['X'], B['X'][ib]]; y = np.r_[np.ones(len(A['ids'])), np.zeros(len(ib))]; s = np.r_[A['site'], B['site'][ib]]
    F = feat(X); F = F - F.mean(0); F = F @ np.linalg.svd(F, full_matrices=False)[2][:20].T   # PCA utan etikettar
    a0 = auc(F, y, s)
    us = np.unique(s); ys = {u: y[s == u].mean() > 0.5 for u in us}; lab = np.array([ys[u] for u in us])
    null = []
    for p in range(nperm):
        sh = dict(zip(us, rng.permutation(lab))); yp = np.array([sh[v] for v in s], float); null.append(auc(F, yp, s, seed=p))
    null = np.array(null); return dict(auc=float(a0), null_95=float(np.percentile(null, 95)), null_median=float(np.median(null)), p=float((1 + (null >= a0).sum()) / (1 + nperm)), nA=int(len(y) - len(ib)), nB=int(len(ib)))

if __name__ == '__main__':
    t = 2.2; R = {}
    for a, b in [(('S gn', t), ('S bw', t)), (('N stein', t), ('S gn', t)), (('N bronse rti', t), ('S rti', t)), (('N stein', t), ('S bw', t))]:
        R[f'{a[0]} | {b[0]}'] = r = prov(a, b); print(a[0], '|', b[0], r)
    # null-kontroll: to tilfeldige halvdelar av berga i S gn
    S = G[('S gn', t)]; us = np.unique(S['site']); rng = np.random.default_rng(5); h = set(rng.choice(us, len(us) // 2, replace=False))
    G[('S gn a', t)] = {k: (v[np.array([x in h for x in S['site']])] if isinstance(v, np.ndarray) and len(v) == len(S['site']) else v) for k, v in S.items()}
    G[('S gn b', t)] = {k: (v[np.array([x not in h for x in S['site']])] if isinstance(v, np.ndarray) and len(v) == len(S['site']) else v) for k, v in S.items()}
    R['S gn a | S gn b'] = r = prov(('S gn a', t), ('S gn b', t)); print('kontroll', r)
    # asymmetri og snittsilhuettar
    A = {}
    for g in ['N stein', 'N bronse rti', 'S gn', 'S rti']:
        d = G[(g, t)]; A[g] = dict(asym_median=float(np.median(d['hi'] - d['lo'])), asym_q=[float(x) for x in np.percentile(d['hi'] - d['lo'], [25, 75])],
                                   hi=float(np.median(d['hi'])), lo=float(np.median(d['lo'])))
    R['asymmetri'] = A; print(A)
    json.dump(R, open(UT / 'd1_klassar.json', 'w'), indent=1, ensure_ascii=False)
