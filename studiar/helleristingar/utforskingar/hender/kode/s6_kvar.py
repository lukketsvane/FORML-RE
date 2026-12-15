"""S6: kvar sit stilen? Langs skipet: (a) kor usamde to registratorar er om same skip, (b) kor ulike skipa er på berget
(kovariansen mellom dei to teikningane, der registratorstøyen fell bort), (c) forholdet. Flatt forhold = variasjonen er oppsamla kopifeil."""
import sys, pickle, json, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *
from d1_annan_baat import blur, REF
from s4_maal import profil, kr
from s2_par import raa
P = pickle.load(open(CACHE / 's4_skipspar.pkl', 'rb')); z = np.load(CACHE / 'skip.npz'); Xs = z['X'].astype(np.float32)
c_lab = np.array([kr(x, REF) for x in Xs[::7]]); terskel = float(np.percentile(c_lab, 10)); print('skipslik-terskel (10-persentilen for merkte skip mot snittskipet):', round(terskel, 3))
def utval(slag):
    # skip: minst éi av dei to teikningane er merkt som skip, og ingen er merkt som eit anna motiv
    o = [p for p in P if p['slag'] in slag and (cls[p['a']] == 'bronze_age_ship' or cls[p['b']] == 'bronze_age_ship') and all(cls[p[k]] in ('bronze_age_ship', 'unclassified_motif') for k in 'ab')]
    return o
def prof2(x, nb=32):
    t, b = profil(x); H = x.shape[0]; h = np.stack([72 - t, 72 - b])                       # høgd over kjøllina (rad 72), topp og botn
    W = x.shape[1]; e = np.linspace(0, W, nb + 1).astype(int); return np.array([[np.nanmean(h[k, e[j]:e[j + 1]]) if np.isfinite(h[k, e[j]:e[j + 1]]).any() else np.nan for j in range(nb)] for k in range(2)]) / W
def rekn(o, nbs=600, seed=0):
    A = np.array([prof2(p['xa']) for p in o]); B = np.array([prof2(p['xb']) for p in o]); berg = np.array([raa(site[p['a']]) or site[p['a']] for p in o]); ub = np.unique(berg)
    def stat(idx):
        a, b = A[idx], B[idx]; d = a - b; vrec = np.nanmean(d ** 2, 0) / 2
        am = a - np.nanmean(a, 0); bm = b - np.nanmean(b, 0); vtrue = np.nanmean(am * bm, 0); vobs = (np.nanvar(a, 0) + np.nanvar(b, 0)) / 2
        return vrec, vtrue, vobs
    v0 = stat(np.arange(len(o))); rng = np.random.default_rng(SEED + 300 + seed); idx = {b: np.nonzero(berg == b)[0] for b in ub}; bs = []
    for _ in range(nbs):
        k = np.concatenate([idx[b] for b in rng.choice(ub, len(ub))]); bs.append(stat(k))
    return v0, np.array(bs), len(o), len(ub)
if __name__ == '__main__':
    R = {}
    for nm, slag in (('uavhengig', ('uavhengig',)), ('uavhengig+uklar', ('uavhengig', 'uklar')), ('same teikning', ('same teikning',))):
        o = utval(slag); (vrec, vtrue, vobs), bs, n, nb = rekn(o)
        tot = lambda v: float(np.nansum(v)); rel = tot(vtrue) / tot(vobs)
        relb = np.nansum(bs[:, 1], (1, 2)) / np.nansum(bs[:, 2], (1, 2))
        lv, lt = np.log(vrec.ravel()), np.log(np.clip(vtrue.ravel(), 1e-9, None)); ok = np.isfinite(lv) & np.isfinite(lt) & (vtrue.ravel() > 0)
        r = float(np.corrcoef(lv[ok], lt[ok])[0, 1]); hel = float(np.polyfit(lv[ok], lt[ok], 1)[0])
        rb = []
        for b in bs:
            a_, t_ = np.log(b[0].ravel()), np.log(np.clip(b[1].ravel(), 1e-9, None)); k = np.isfinite(a_) & np.isfinite(t_) & (b[1].ravel() > 0)
            if k.sum() > 10: rb.append((np.corrcoef(a_[k], t_[k])[0, 1], np.polyfit(a_[k], t_[k], 1)[0]))
        rb = np.array(rb)
        R[nm] = dict(n=n, berg=nb, pålitelegheit=rel, pålitelegheit_ki=[float(np.percentile(relb, 2.5)), float(np.percentile(relb, 97.5))], r_log=r, r_ki=[float(np.percentile(rb[:, 0], 2.5)), float(np.percentile(rb[:, 0], 97.5))],
                     helling=hel, helling_ki=[float(np.percentile(rb[:, 1], 2.5)), float(np.percentile(rb[:, 1], 97.5))], vrec=vrec.tolist(), vtrue=vtrue.tolist(), vobs=vobs.tolist(),
                     ki_rec=np.nanpercentile(bs[:, 0], [5, 95], 0).tolist(), ki_true=np.nanpercentile(bs[:, 1], [5, 95], 0).tolist())
        print(f"{nm}: par {n}, berg {nb} | del av profilvariansen som er berget {rel:.2f} ({R[nm]['pålitelegheit_ki'][0]:.2f} til {R[nm]['pålitelegheit_ki'][1]:.2f}) | log-log r {r:.2f} ({R[nm]['r_ki'][0]:.2f} til {R[nm]['r_ki'][1]:.2f}) helling {hel:.2f} ({R[nm]['helling_ki'][0]:.2f} til {R[nm]['helling_ki'][1]:.2f})")
        if nm == 'uavhengig':
            f = vtrue / vrec; print('   forhold berg/registrator, topp, 8 bolkar frå venstre:', np.round(np.nanmean(f[0].reshape(8, 4), 1), 2)); print('   forhold, botn:', np.round(np.nanmean(f[1].reshape(8, 4), 1), 2))
    json.dump(R, open(UT / 's6_resultat.json', 'w'), indent=1, ensure_ascii=False)
