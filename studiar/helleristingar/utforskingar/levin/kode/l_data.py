"""Dataprøvene til Levin-inngrepa på dei 2 671 skipa: isolasjonsprøva (blokka samtale) og aust mot vest (kaotisk start)."""
import json
from felles import *
from l_modell import SP

z = np.load(CACHE / 'skip.npz', allow_pickle=True); ids = z['ids']; X = z['X'].astype(np.float32)
kap = z['kap'].astype(float); rho = z['rho'].astype(float); F = np.c_[kap, rho] / SP
la, lo, s = lat[ids], lon[ids], site[ids]
us, inv = np.unique(s, return_inverse=True); S = len(us); nsh = np.bincount(inv)
sla = np.array([la[inv == k].mean() for k in range(S)]); slo = np.array([lo[inv == k].mean() for k in range(S)])
D = hav(sla[:, None], slo[:, None], sla[None], slo[None]); np.fill_diagonal(D, np.inf)
Bl = np.array([cv2.GaussianBlur(x, (0, 0), 2)[::2, ::2].ravel() for x in X]); Bl /= np.linalg.norm(Bl, axis=1, keepdims=True)
Bc = Bl - Bl.mean(0); _, _, Vt = np.linalg.svd(Bc, full_matrices=False); PC = Bc @ Vt[:10].T

def mellom(Fm, sider):
    g = Fm.mean(0); v, w = [], []
    for k in sider:
        f = Fm[inv == k]; n = len(f); v.append(((f.mean(0) - g) ** 2).sum() - f.var(0, ddof=1).sum() / n); w.append(n)
    return np.average(v, weights=w)

def isolasjon(nbs=1000):
    rng = np.random.default_rng(SEED); res = {}
    ok = np.nonzero(nsh >= 2)[0]
    for R in (2, 5, 10):
        nb = (D <= R).sum(1); q = np.quantile(nb[ok], [1 / 3, 2 / 3])
        gi, gt = ok[nb[ok] <= q[0]], ok[nb[ok] > q[1]]
        for nm, Fm in (('silhuett', PC), ('kjol_stamn', F)):
            est = mellom(Fm, gi) / mellom(Fm, gt)
            bs = []
            for _ in range(nbs):
                a, b = mellom(Fm, rng.choice(gi, len(gi))), mellom(Fm, rng.choice(gt, len(gt)))
                bs.append(a / b if b > 0 else np.nan)
            bs = np.array(bs); bs = bs[np.isfinite(bs)]
            res[f'{nm}_{R}km'] = dict(ratio=float(est), ki=[float(np.percentile(bs, 5)), float(np.percentile(bs, 95))],
                                      berg_isolerte=int(len(gi)), berg_tette=int(len(gt)), grenser=[float(q[0]), float(q[1])])
    return res

def aust_vest(nbs=2000):
    rng = np.random.default_rng(SEED + 1); W = lo < 12; E = lo > 16
    sw, se = np.unique(inv[W]), np.unique(inv[E])
    def d(iw, ie):
        mw = np.concatenate([F[inv == k] for k in iw]).mean(0); me = np.concatenate([F[inv == k] for k in ie]).mean(0)
        return float(np.linalg.norm(mw - me)), mw * SP, me * SP
    d0, mw, me = d(sw, se)
    bs = [d(rng.choice(sw, len(sw)), rng.choice(se, len(se)))[0] for _ in range(nbs)]
    return dict(d=d0, ki=[float(np.percentile(bs, 5)), float(np.percentile(bs, 95))], vest=mw.tolist(), aust=me.tolist(),
                n_vest=int(W.sum()), n_aust=int(E.sum()), berg_vest=int(len(sw)), berg_aust=int(len(se)),
                avstand_km=float(np.median(hav(la[W].mean(), lo[W].mean(), la[E], lo[E]))))

if __name__ == '__main__':
    R = dict(isolasjon=isolasjon(), aust_vest=aust_vest())
    json.dump(R, open(UT / 'l_data_resultat.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(R, indent=1, ensure_ascii=False))
