# Kode frå notatbokcellene 314, 316 og 584 (runde 7 og 10), kopiert hit 5. des. 2026 så runde28_figurar.py ikkje heng på celleindeksar.
# hi_atlas og les7 (celle 314)
def hi_atlas(ids_, flips, S=240):
    H = np.zeros((len(ids_), S, S), np.uint8)
    for n_, (i, fl) in enumerate(zip(ids_, flips)):
        i = int(i); th_ = R2_GEO['theta'][i]; c = np.array([R2_GEO['cx'][i], R2_GEO['cy'][i]]); a = -th_; Rm = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); P_ = [(p - c) @ Rm.T for p in contours(T[i])]
        allp = np.vstack(P_); x0 = allp[:, 0].min(); L_ = max(np.ptp(allp[:, 0]), 1e-9); ym = (allp[:, 1].max() + allp[:, 1].min()) / 2; sgn = -1 if fl else 1
        cv2.fillPoly(H[n_], [np.rint(np.c_[(p[:, 0] - x0) / L_ * (S - 1), (S - 1) / 2 + sgn * (p[:, 1] - ym) / L_ * (S - 1)]).astype(np.int32) for p in P_], 255)
    return H
Mk = pickle.load(open(CACHE / 'r7_merke.pkl', 'rb')); cand = Mk['cand']
def les7(klist):
    ids_ = cand[klist]; H = hi_atlas(ids_, [k in Mk['snudd'] for k in klist]); P = params(H, np.zeros(len(klist), bool)); ok = np.isfinite(P[:, 0]); a, b, inn = celle(P); return dict(P=P, ok=ok, ids=ids_, inn=inn, a=a, b=b, H=H)
# atlas_rings (celle 316)
def atlas_rings(i, fl):
    i = int(i); th_ = R2_GEO['theta'][i]; c = np.array([R2_GEO['cx'][i], R2_GEO['cy'][i]]); a = -th_; Rm = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); P_ = [(p - c) @ Rm.T for p in contours(T[i])]
    allp = np.vstack(P_); x0, x1 = allp[:, 0].min(), allp[:, 0].max(); L_ = max(x1 - x0, 1e-9); ym = (allp[:, 1].max() + allp[:, 1].min()) / 2; sgn = -1 if fl else 1
    return [np.c_[(p[:, 0] - (x0 + x1) / 2) / L_, -sgn * (p[:, 1] - ym) / L_] for p in P_ if len(p) >= 3]
# kartvindauge (celle 584; LAB omdøypt til LABc)
idx = np.where((cls == 'bronze_age_ship') & keep & ~np.isnan(lat) & ~np.isnan(lon))[0]; la, lo = lat[idx], lon[idx]
key = np.round(np.c_[la, lo], 5); Uq, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
D = hav(Uq[:, None, 0], Uq[:, None, 1], Uq[None, :, 0], Uq[None, :, 1]); np.fill_diagonal(D, 0); Z = linkage(squareform(D, checks=False), 'complete')
LABc = {c: fcluster(Z, t=c, criterion='distance')[inv] for c in (100.0, 10.0, 1.0, 0.1)}
def proj(lat1, lon1, c):
    d = hav(c[0], c[1], lat1, lon1); p = np.pi / 180; y = np.sin((lon1 - c[1]) * p) * np.cos(lat1 * p); x = np.cos(c[0] * p) * np.sin(lat1 * p) - np.sin(c[0] * p) * np.cos(lat1 * p) * np.cos((lon1 - c[1]) * p)
    b = np.arctan2(y, x); return d * np.sin(b), d * np.cos(b)
def senter_(m): return (float(np.median(la[m])), float(np.median(lo[m])))
frames = []; mask = np.ones(len(idx), bool)
for title, win, cap in [('Skandinavia', 500.0, 100.0), ('Regionen', 50.0, 10.0), ('Distriktet', 5.0, 1.0), ('Feltet', 0.5, 0.1)]:
    labs = LABc[cap]; kids = sorted([(int((mask & (labs == u)).sum()), u) for u in np.unique(labs[mask])], reverse=True)
    top = mask & (labs == kids[0][1]); frames.append(dict(title=title, win=win, cap=cap, c=senter_(mask), n=int(mask.sum()), nkids=len(kids), top_n=kids[0][0], share=kids[0][0] / mask.sum(), top_c=senter_(top), top_m=top.copy(), m=mask.copy(), sites=C(site[idx][top]).most_common(3)))
    mask = top
