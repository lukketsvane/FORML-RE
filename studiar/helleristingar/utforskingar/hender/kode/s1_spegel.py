"""S1 Speglingsprøva. Er skip som siglar mot høgre spegelbilete av skip som siglar mot venstre?
Retta skip (stamnen same veg for alle); merkelappen er om skipet laut speglast. Symmetrigruppa under H0 er spegling av heile berg."""
import sys, json, pickle; sys.path.insert(0, '/home/claude/utf')
from felles import *
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

def feat(X, s=2.0): B = np.array([cv2.GaussianBlur(x.astype(np.float32), (0, 0), s)[::2, ::2].ravel() for x in X]); return B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-9)
def folds(s, k=5, seed=0):
    us = np.unique(s); rng = np.random.default_rng(seed); f = dict(zip(us, rng.permutation(len(us)) % k)); return np.array([f[v] for v in s])
def cvscore(F, y, fold, C=0.3):
    p = np.zeros(len(y))
    for k in np.unique(fold):
        tr, te = fold != k, fold == k
        if y[tr].min() == y[tr].max(): continue
        w = np.where(y[tr] == 1, 0.5 / y[tr].mean(), 0.5 / (1 - y[tr].mean()))
        c = LogisticRegression(C=C, max_iter=3000).fit(F[tr], y[tr], sample_weight=w); p[te] = c.decision_function(F[te])
    return p
def prov(X, y, s, nperm=200, npc=30, seed=0, verbose=True):
    """AUC kryssvalidert over berg; null: spegl (byt merkelapp på) tilfeldige berg"""
    F = feat(X); F = F - F.mean(0); F = F @ np.linalg.svd(F, full_matrices=False)[2][:npc].T
    fold = folds(s, seed=seed); a0 = roc_auc_score(y, cvscore(F, y, fold))
    rng = np.random.default_rng(SEED + 100 + seed); us, inv = np.unique(s, return_inverse=True); null = []
    for _ in range(nperm):
        fl = rng.random(len(us)) < 0.5; yp = np.where(fl[inv], 1 - y, y); null.append(roc_auc_score(yp, cvscore(F, yp, fold)))
    null = np.array(null); r = dict(auc=float(a0), null95=float(np.percentile(null, 95)), null_median=float(np.median(null)), p=float((1 + (null >= a0).sum()) / (1 + nperm)), n=int(len(y)), berg=int(len(us)), del_hogre=float(y.mean()))
    if verbose: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    return r

if __name__ == '__main__':
    z = np.load(CACHE / 'skip.npz'); ids = z['ids']; X = z['X'].astype(np.float32); fx, fy, ang = z['flipx'], z['flipy'], z['ang']
    s = site[ids]; r = reg[ids]; boh = np.array(['Bohuslän' in x for x in r])
    m = (~fy) & (np.abs(ang) <= 30)
    print('oppreiste, |vinkel| ≤ 30:', m.sum(), 'av', len(ids), '| Bohuslän', (m & boh).sum(), '| resten', (m & ~boh).sum())
    print('Bohuslän (oppdaging):'); R = dict(bohus=prov(X[m & boh], fx[m & boh].astype(int), s[m & boh]))
    json.dump(R, open(UT / 's1_resultat.json', 'w'), indent=1)
