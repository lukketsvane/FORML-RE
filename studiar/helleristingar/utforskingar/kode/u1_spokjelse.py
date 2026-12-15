"""U1 Spøkjelsesskipa: snittskipet i tolv sokn, og kva del av skipet som er lokal (same ark, same sokn, anna sokn)."""
import sys, json, collections; sys.path.insert(0, '/home/claude/utf')
from felles import *

TITTEL_B = 'Berre arket gjer skipa likare, og mest i skroget'
KJOL = 72
z = np.load(CACHE / 'skip.npz'); X = z['X'].astype(np.float32); ids = z['ids']; n, H, W = X.shape
def sokn(r):
    if 'Boglösa' in r or 'Södermanlands' in r or 'Uppsala' in r: return 'Uppland'
    if 'Östergötland' in r: return 'Östergötland'
    if '(Bohuslän' in r and ' — ' in r: return r.split(' — ')[1]
    return 'anna'
S = np.array([sokn(r) for r in reg[ids]]); A = ark[ids]
cnt = collections.Counter(S); grupper = [g for g, c in cnt.most_common() if g != 'anna' and c >= 60][:12]
print('grupper', [(g, cnt[g]) for g in grupper])

# ---- b: ulikskap langs lengda på tre skalaer ----
B = np.array([cv2.GaussianBlur(x, (0, 0), 1.5) for x in X])
rng = np.random.default_rng(SEED)
def par(kind, m=6000):
    out = []
    while len(out) < m:
        i, j = rng.integers(0, n, 2)
        if i == j: continue
        if kind == 'ark' and A[i] == A[j] and A[i] >= 0: out.append((i, j))
        elif kind == 'sokn' and S[i] == S[j] and S[i] != 'anna' and A[i] != A[j]: out.append((i, j))
        elif kind == 'ute' and S[i] != S[j] and 'anna' not in (S[i], S[j]): out.append((i, j))
    return np.array(out)
# par på same ark er sjeldne: trekk dei uttømmande
byark = collections.defaultdict(list)
for k, a in enumerate(A): byark[a].append(k)
P_ark = np.array([(i, j) for v in byark.values() if len(v) > 1 for ii, i in enumerate(v) for j in v[ii + 1:]])
P = {'ark': P_ark, 'sokn': par('sokn'), 'ute': par('ute')}
def prof(pp): return np.sqrt(((B[pp[:, 0]] - B[pp[:, 1]]) ** 2).mean(1))      # (par, W): avstand per kolonne
D = {k: prof(v) for k, v in P.items()}
# bootstrap over ark (klyngjer) for intervall
def boot(pp, d, nb=400):
    a = A[pp[:, 0]]; ua, inv = np.unique(a, return_inverse=True); out = np.zeros((nb, W))
    sums = np.zeros((len(ua), W)); np.add.at(sums, inv, d); cnts = np.bincount(inv, minlength=len(ua)).astype(float)
    for b in range(nb):
        c = np.bincount(rng.integers(0, len(ua), len(ua)), minlength=len(ua)).astype(float)
        out[b] = (c @ sums) / (c @ cnts)
    return np.percentile(out, [2.5, 97.5], 0)
CI = {k: boot(P[k], D[k]) for k in P}
M = {k: D[k].mean(0) for k in D}
# soner: endar (0-15 % og 85-100 %) mot skrog (30-70 %)
x = (np.arange(W) + 0.5) / W; ende = (x < 0.15) | (x > 0.85); skrog = (x > 0.3) & (x < 0.7)
res = {'n_skip': int(n), 'n_ark': int(len(set(A))), 'par': {k: int(len(v)) for k, v in P.items()},
       'grupper': {g: int(cnt[g]) for g in grupper}}
for k in M: res[f'{k}_ende'] = float(M[k][ende].mean()); res[f'{k}_skrog'] = float(M[k][skrog].mean())
# delen av ulikskapen ute som alt finst på same ark, per sone
res['ende_ark_over_ute'] = res['ark_ende'] / res['ute_ende']; res['skrog_ark_over_ute'] = res['ark_skrog'] / res['ute_skrog']
res['ende_sokn_over_ute'] = res['sokn_ende'] / res['ute_ende']; res['skrog_sokn_over_ute'] = res['sokn_skrog'] / res['ute_skrog']
# kor mykje meir varierer endane enn skroget mellom sokn
res['ute_ende_over_skrog'] = res['ute_ende'] / res['ute_skrog']
json.dump(res, open(UT / 'u1_resultat.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))

# ratio langs skipet med klyngebootstrap (ark) for teljar og nemnar
def bootmat(pp, d, nb=400):
    a = A[pp[:, 0]]; ua, inv = np.unique(a, return_inverse=True)
    sums = np.zeros((len(ua), W)); np.add.at(sums, inv, d); cnts = np.bincount(inv, minlength=len(ua)).astype(float); out = np.zeros((nb, W))
    for b in range(nb):
        c = np.bincount(rng.integers(0, len(ua), len(ua)), minlength=len(ua)).astype(float); out[b] = (c @ sums) / (c @ cnts)
    return out
BM = {k: bootmat(P[k], D[k]) for k in P}
R = {k: M[k] / M['ute'] for k in ('ark', 'sokn')}; RCI = {k: np.percentile(BM[k] / BM['ute'], [2.5, 97.5], 0) for k in ('ark', 'sokn')}
for k in R:
    res[f'R_{k}_skrog'] = float(R[k][skrog].mean()); res[f'R_{k}_ende'] = float(R[k][ende & (x > 0.03) & (x < 0.97)].mean())
    lo, hi = RCI[k]; res[f'R_{k}_skrog_ki'] = [float(lo[skrog].mean()), float(hi[skrog].mean())]; res[f'R_{k}_ende_ki'] = [float(lo[ende & (x > 0.03) & (x < 0.97)].mean()), float(hi[ende & (x > 0.03) & (x < 0.97)].mean())]
json.dump(res, open(UT / 'u1_resultat.json', 'w'), indent=1, ensure_ascii=False)
print({k: v for k, v in res.items() if k.startswith('R_')})

# ---- figur ----
fig = plt.figure(figsize=(TW, 7.9))
gs = fig.add_gridspec(5, 3, height_ratios=[1, 1, 1, 1, 1.9], hspace=0.42, wspace=0.10, left=0.02, right=0.98, top=0.955, bottom=0.07)
u = np.arange(W)
from scipy.ndimage import median_filter
def profil(x):
    ink = x > 0.5; cols = ink.any(0)
    bot = np.where(cols, H - 1 - np.argmax(ink[::-1], 0), np.nan).astype(float)
    sm = median_filter(np.nan_to_num(bot, nan=KJOL), size=15, mode='nearest'); bot[np.abs(bot - sm) > 6] = np.nan
    top = np.where(cols, np.argmax(ink, 0), np.nan).astype(float)
    tips = []
    for zone in (u < 0.12 * W, u > 0.88 * W):
        t = np.where(zone, top, np.nan)
        if np.isfinite(t).any():
            k = int(np.nanargmin(t))
            if KJOL - t[k] > 0.08 * W and 2 < k < W - 3: tips.append((k, t[k]))
    return bot, tips
PR = [profil(x) for x in X]
for k, g in enumerate(grupper):
    ax = fig.add_subplot(gs[k // 3, k % 3]); sel = np.where(S == g)[0]
    for j in sel: ax.plot(u, PR[j][0], color='k', lw=0.1)
    tp = np.array([t for j in sel for t in PR[j][1]])
    ax.scatter(tp[:, 0], tp[:, 1], s=0.6, c='k', lw=0)
    mb = np.nanmedian(np.array([PR[j][0] for j in sel]), 0)
    ax.plot(u, mb, color='w', lw=2.4); ax.plot(u, mb, color='k', lw=1.0)
    ax.set_xlim(-3, W + 3); ax.set_ylim(KJOL + 8, 4); bare(ax)
    ax.text(0, KJOL + 11, f'{g} · {len(sel)}', **MONO, va='top')
    if k == 0: bokstav(ax, 'a', 'Underkanten og stamntoppane til alle skipa i soknet', x=0.0, y=1.08)
ax = fig.add_subplot(gs[4, :]); xs = x * 100; vis = (x > 0.03) & (x < 0.97)
pos = ax.get_position(); ax.set_position([0.09, pos.y0, 0.88, pos.height])
for x0 in (15, 85): ax.axvline(x0, color='k', lw=0.4, ls=(0, (1, 2)))
ax.axhline(1, color='k', lw=0.5)
for k, lw in (('ark', 1.6), ('sokn', 0.8)):
    ax.plot(xs[vis], R[k][vis], color='k', lw=lw)
    ax.plot(xs[vis], RCI[k][0][vis], color='k', lw=0.3, ls=(0, (2, 1.5))); ax.plot(xs[vis], RCI[k][1][vis], color='k', lw=0.3, ls=(0, (2, 1.5)))
ax.text(50, 0.875, f'same ark · {tal(len(P["ark"]))} par', ha='center', va='center', fontsize=9)
ax.text(50, 1.075, f'same sokn, anna ark · {tal(len(P["sokn"]))} par', ha='center', va='center', fontsize=9)
ax.set_xlim(0, 100); ax.set_xlabel('stad langs skipet, % av lengda'); ax.set_ylabel('ulikskap mot anna sokn')
ax.set_ylim(0.86, 1.10); ax.set_yticks([0.9, 1.0, 1.1]); ax.set_yticklabels(['0,9', '1', '1,1'])
for xx, t in ((8, 'stamn'), (92, 'stamn'), (50, 'skrog')): ax.text(xx, 1.098, t, ha='center', va='top', fontsize=9, style='italic')
bokstav(ax, 'b', TITTEL_B, x=0.0, y=1.05)
lagre(fig, 'u1-spokjelsesskipa')
