"""U5 Formnaboane på kartet. For kvart skip: det likaste skipet på ein annan stad. Kor langt unna ligg det,
mot eit tilfeldig skip på ein annan stad?"""
import sys, json; sys.path.insert(0, '/home/claude/utf')
from felles import *
from mpl_toolkits.basemap import Basemap

def vektorar(X):
    V = np.array([cv2.resize(cv2.GaussianBlur(x.astype(np.float32), (0, 0), 2.0), (48, 28), interpolation=cv2.INTER_AREA).ravel() for x in X])
    V -= V.mean(1, keepdims=True); return V / (np.linalg.norm(V, axis=1, keepdims=True) + 1e-9)
def naboar(V, idx, nb_null=200, seed=SEED):
    rng = np.random.default_rng(seed); n = len(idx); la, lo, st = lat[idx], lon[idx], site[idx]
    ok = np.isfinite(la) & np.isfinite(lo); V, idx, la, lo, st = V[ok], idx[ok], la[ok], lo[ok], st[ok]; n = len(idx)
    S = V @ V.T; same = st[:, None] == st[None, :]; S[same] = -np.inf
    j = S.argmax(1); dnn = hav(la, lo, la[j], lo[j])
    null = np.zeros((nb_null, n))
    for b in range(nb_null):
        r = rng.integers(0, n, n); bad = st[r] == st
        while bad.any(): r[bad] = rng.integers(0, n, bad.sum()); bad = st[r] == st
        null[b] = hav(la, lo, la[r], lo[r])
    return dict(idx=idx, la=la, lo=lo, j=j, dnn=dnn, null=null)
z = np.load(CACHE / 'skip.npz'); Xs = z['X'].astype(np.float32); ids_s = z['ids']
R_s = naboar(vektorar(Xs), ids_s)
D = np.array([1, 2, 5, 10, 20, 50, 100, 200, 500])
def kurve(R):
    obs = np.array([(R['dnn'] <= d).mean() for d in D]); nul = np.array([(R['null'] <= d).mean(1) for d in D])
    return obs, nul.mean(1), np.percentile(nul, 2.5, 1), np.percentile(nul, 97.5, 1)
Ks = kurve(R_s)
nulc = np.array([(R_s['null'] <= d).mean(1) for d in D]); ratio = Ks[0] / Ks[1]; rki = np.percentile(Ks[0][:, None] / nulc, [2.5, 97.5], 1)
res = dict(skip=int(len(R_s['idx'])), stader=int(len(set(site[R_s['idx']]))), avstandar_km=D.tolist(),
           naboar_innan=Ks[0].tolist(), tilfeldig_innan=Ks[1].tolist(), tilfeldig_ki=[Ks[2].tolist(), Ks[3].tolist()],
           overskot=ratio.tolist(), overskot_ki=[rki[0].tolist(), rki[1].tolist()],
           median_nabo_km=float(np.median(R_s['dnn'])), median_tilfeldig_km=float(np.median(R_s['null'])))
json.dump(res, open(UT / 'u5_resultat.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))

# ---------- figur ----------
from matplotlib.collections import LineCollection
fig = plt.figure(figsize=(TW, 7.0))
la, lo, j = R_s['la'], R_s['lo'], R_s['j']
def kart(ax, ext, resl, lw, ms, berre_inne=False):
    m = Basemap(projection='lcc', lat_1=56, lat_2=60, lat_0=(ext[1] + ext[3]) / 2, lon_0=(ext[0] + ext[2]) / 2, llcrnrlon=ext[0], llcrnrlat=ext[1], urcrnrlon=ext[2], urcrnrlat=ext[3], resolution=resl, ax=ax)
    m.drawcoastlines(linewidth=0.4, color='k'); m.drawcountries(linewidth=0.3, color='k', linestyle=(0, (1, 2)))
    x1, y1 = m(lo, la); x2, y2 = m(lo[j], la[j])
    if berre_inne:
        inne = lambda a, b: (a >= ext[0]) & (a <= ext[2]) & (b >= ext[1]) & (b <= ext[3]); k = inne(lo, la) & inne(lo[j], la[j]); x1, y1, x2, y2 = x1[k], y1[k], x2[k], y2[k]
    ax.add_collection(LineCollection(np.stack([np.c_[x1, y1], np.c_[x2, y2]], 1), colors='k', linewidths=lw))
    us = np.unique(np.c_[x1, y1], axis=0); ax.scatter(us[:, 0], us[:, 1], s=ms, c='k', lw=0, zorder=3); return m
ax1 = fig.add_axes([0.0, 0.40, 0.56, 0.54]); m1 = kart(ax1, (10.4, 55.2, 19.8, 60.4), 'i', 0.12, 2.0)
Z = (10.95, 58.30, 11.95, 59.12)
bx, by = m1([Z[0], Z[2], Z[2], Z[0], Z[0]], [Z[1], Z[1], Z[3], Z[3], Z[1]]); ax1.plot(bx, by, color='k', lw=0.8)
ax2 = fig.add_axes([0.58, 0.40, 0.41, 0.54]); kart(ax2, Z, 'h', 0.3, 4.0, berre_inne=True)
ax1.text(0.0, 1.03, 'a', transform=ax1.transAxes, fontsize=12, fontweight='bold'); ax1.text(0.06, 1.03, 'Kvart skip og det likaste skipet på ein annan stad', transform=ax1.transAxes, fontsize=11)
ax2.text(0.97, 0.98, 'Bohuslän: berre par\ninnanfor ramma', transform=ax2.transAxes, fontsize=9, style='italic', ha='right', va='top')
a1 = fig.add_axes([0.11, 0.07, 0.36, 0.22]); a2 = fig.add_axes([0.61, 0.07, 0.36, 0.22])
a1.fill_between(D, Ks[2], Ks[3], fc='none', ec='k', lw=0, hatch='......'); a1.plot(D, Ks[1], color='k', lw=0.6, ls=(0, (3, 2))); a1.plot(D, Ks[0], color='k', lw=1.6, marker='o', ms=3)
a1.set_xscale('log'); a1.set_xticks([1, 10, 100]); a1.set_xticklabels(['1', '10', '100']); a1.set_ylim(0, 1); komma(a1, x=False)
a1.set_xlabel('avstand, km'); a1.set_ylabel('del innanfor'); a1.text(1.1, 0.95, 'heil: likaste skip\nprikka: tilfeldig skip', fontsize=8.5, va='top')
a2.axhline(1, color='k', lw=0.5); a2.fill_between(D, rki[0], rki[1], fc='none', ec='k', lw=0, hatch='......'); a2.plot(D, ratio, color='k', lw=1.6, marker='o', ms=3)
a2.set_xscale('log'); a2.set_xticks([1, 10, 100]); a2.set_xticklabels(['1', '10', '100']); komma(a2, x=False); a2.set_xlabel('avstand, km'); a2.set_ylabel('overskot mot tilfeldig')
a1.text(-0.27, 1.16, 'b', transform=a1.transAxes, fontsize=12, fontweight='bold'); a1.text(-0.13, 1.16, 'Kor langt unna ligg den likaste forma?', transform=a1.transAxes, fontsize=11)
a2.text(0.0, 1.16, 'c', transform=a2.transAxes, fontsize=12, fontweight='bold'); a2.text(0.1, 1.16, 'Lyskjegla i landskapet', transform=a2.transAxes, fontsize=11)
lagre(fig, 'u5-formnaboane')
