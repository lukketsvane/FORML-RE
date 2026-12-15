"""U4 Ornament utan førebilete. Alle band ein skjelpadde kan teikne på eit rutenett: ei celle av F (fram ei rute), L og R
(snu 90°) som vert gjentaken langs banden. Oppskrifta K er talet på teikn i den kortaste cella; hoggeprisen Φ er
streklengd pluss eit halvt slag per sving, per rute langs banden. Innstiginga spår P ∝ 2^−K, handa P ∝ exp(−βΦ)."""
import sys, json, itertools; sys.path.insert(0, '/home/claude/utf')
from felles import *
from scipy.stats import spearmanr

MMAX, NMAX, HMAX, SVING = 8, 4, 4, 0.5
DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]
def celle_str(seg): return ''.join(('F' * n) + t for n, t in seg) if seg else 'F'
def gaa(cell, reps=1, h0=0):
    x = y = 0; h = h0; pts = [(0, 0)]
    for _ in range(reps):
        for c in cell:
            if c == 'F': x += DIRS[h][0]; y += DIRS[h][1]; pts.append((x, y))
            elif c == 'L': h = (h + 1) % 4
            else: h = (h + 3) % 4
    return pts, h
def kanon(pts, dx):
    E = set()
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]): E.add(tuple(sorted(((a, b), (c, d)))))
    best = None
    for fx, fy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        F = [((fx * a, fy * b), (fx * c, fy * d)) for (a, b), (c, d) in E]
        ymin = min(min(p[1], q[1]) for p, q in F)
        for sh in range(dx):
            G = set()
            for p, q in F:
                p2 = (p[0] + sh, p[1] - ymin); q2 = (q[0] + sh, q[1] - ymin); m = min(p2[0], q2[0]) // dx * dx
                G.add(tuple(sorted(((p2[0] - m, p2[1]), (q2[0] - m, q2[1])))))
            t = tuple(sorted(G))
            if best is None or t < best: best = t
    return best
seen = {}
def legg_til(seg):
    s = celle_str(seg); p1, h = gaa(s); dx = p1[-1][0]
    m = len(seg)
    if m and any(m % d == 0 and seg == seg[:d] * (m // d) for d in range(1, m)): return
    pts, _ = gaa(s, 4)
    if len(set(pts)) != len(pts): return
    ys = [p[1] for p in pts]
    if max(ys) - min(ys) > HMAX: return
    key = kanon(gaa(s, 3)[0], dx); L = sum(n for n, t in seg) if seg else 1
    K = 2 * m if m else 1; phi = (L + SVING * m) / dx
    if key not in seen or K < seen[key]['K']: seen[key] = dict(cell=s, seg=seg, K=K, dx=dx, phi=phi, h=max(ys) - min(ys), m=m)
legg_til([])
def dfs(seg, x, y, h, vis):
    if len(seg) >= MMAX: return
    for n in range(1, NMAX + 1):
        xx, yy = x, y; ok = True; nv = []
        for _ in range(n):
            xx += DIRS[h][0]; yy += DIRS[h][1]
            if (xx, yy) in vis or abs(yy) > HMAX: ok = False; break
            nv.append((xx, yy))
        if not ok: break
        for t in 'LR':
            h2 = (h + (1 if t == 'L' else 3)) % 4; s2 = seg + [(n, t)]
            if h2 == 0 and yy == 0 and xx > 0: legg_til(s2)
            dfs(s2, xx, yy, h2, vis | set(nv))
dfs([], 0, 0, 0, {(0, 0)})
B = sorted(seen.values(), key=lambda b: (b['K'], b['phi']))
Kv = np.array([b['K'] for b in B]); Pv = np.array([b['phi'] for b in B])
rs = spearmanr(Kv, Pv)
# par der ordningane er usamde: kortare oppskrift, men dyrare for handa
iu = np.triu_indices(len(B), 1); dK = np.sign(Kv[iu[0]] - Kv[iu[1]]); dP = np.sign(Pv[iu[0]] - Pv[iu[1]])
usamd = float(((dK * dP) < 0).sum() / ((dK != 0) & (dP != 0)).sum())
innst = sorted(B, key=lambda b: (b['K'], b['phi']))[:8]; hand = sorted(B, key=lambda b: (b['phi'], b['K']))[:8]
# avgjerande døme: kort oppskrift og dyr, mot lang oppskrift og billeg
kort_dyr = sorted([b for b in B if b['K'] <= 8], key=lambda b: -b['phi'])[:4]
lang_billeg = sorted([b for b in B if b['K'] >= 14], key=lambda b: b['phi'])[:4]
res = dict(band=len(B), mmax=MMAX, nmax=NMAX, hmax=HMAX, sving=SVING, spearman=float(rs.statistic), p=float(rs.pvalue), del_usamde_par=usamd,
           innstiging_vel=[b['cell'] for b in innst], handa_vel=[b['cell'] for b in hand], kort_dyr=[(b['cell'], b['K'], round(b['phi'], 3)) for b in kort_dyr],
           lang_billeg=[(b['cell'], b['K'], round(b['phi'], 3)) for b in lang_billeg], tal_per_K={int(k): int((Kv == k).sum()) for k in np.unique(Kv)})
json.dump(res, open(UT / 'u4_resultat.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))

# ---------- figur ----------
def strip(ax, b, x0, y0, w, rep=None, lw=1.6, u=None):
    """teikn banden med breidd w (data), rutestorleik u"""
    u = u or w / (3 * b['dx']); rep = rep or max(1, int(np.ceil(w / (u * b['dx']))))
    pts, _ = gaa(b['cell'], rep + 1); P = np.array(pts, float); P = P[P[:, 0] <= w / u + 1e-9]
    ymin = P[:, 1].min(); ax.plot(x0 + P[:, 0] * u, y0 + (P[:, 1] - ymin) * u, color='k', lw=lw, solid_joinstyle='miter', solid_capstyle='butt')
import pickle; pickle.dump(B, open(CACHE / 'u4_band.pkl', 'wb'))
nivaa = [k for k in sorted(set(Kv)) if k > 1]
fig = plt.figure(figsize=(TW, 7.6))
gs = fig.add_gridspec(3, 1, height_ratios=[1.35, 0.9, 1.0], hspace=0.42, left=0.03, right=0.97, top=0.95, bottom=0.03)
# a: billegast og dyrast ved kvar oppskriftslengd
ax = fig.add_subplot(gs[0]); ax.set_xlim(0, 20); ax.set_ylim(len(nivaa) * 1.25 + 0.1, -0.75); ax.axis('off')
ax.text(0, -0.55, 'a', fontsize=12, fontweight='bold', va='bottom'); ax.text(0.75, -0.55, 'Same oppskrift, ulik pris: billegast og dyrast band for kvar lengd', fontsize=11, va='bottom')
ax.text(1.0, -0.05, 'billegast', fontsize=9, style='italic'); ax.text(11.0, -0.05, 'dyrast', fontsize=9, style='italic')
for r, k in enumerate(nivaa):
    lst = sorted([b for b in B if b['K'] == k], key=lambda b: b['phi']); y0 = 0.25 + r * 1.25
    for c, b in enumerate((lst[0], lst[-1])):
        strip(ax, b, 1.0 + 10 * c, y0, 6.2, u=0.155, lw=1.1)
        ax.text(7.5 + 10 * c, y0 + 0.35, f'K {k}\nΦ {nk(b["phi"], 2)}', **MONO, va='center')
    ax.text(0.0, y0 + 0.35, f'{tal(len(lst))}', **MONO, va='center')
# b: alle band, pris mot oppskrift
ax = fig.add_subplot(gs[1]); pos = ax.get_position(); ax.set_position([0.11, pos.y0, 0.84, pos.height]); rng = np.random.default_rng(SEED)
for k in nivaa:
    v = Pv[Kv == k]; ax.scatter(v, k + rng.uniform(-0.9, 0.9, len(v)), s=1.6, c='k', lw=0)
ax.set_yticks(nivaa); ax.set_ylabel('oppskrift $K$'); ax.set_xlabel(r'hoggepris $\Phi$: streklengd og halve slag per sving, per rute'); komma(ax)
ax.set_ylim(nivaa[0] - 2, nivaa[-1] + 2)
ax.text(1.0, 1.08, f'{tal(len(B))} band · rangkorrelasjon {nk(rs.statistic, 2)} · usamde par {nk(usamd * 100, 0)} %', transform=ax.transAxes, ha='right', va='bottom', fontsize=9)
ax.text(-0.09, 1.08, 'b', transform=ax.transAxes, fontsize=12, fontweight='bold'); ax.text(-0.04, 1.08, 'Oppskrift og pris heng ikkje saman', transform=ax.transAxes, fontsize=11)
# c: det avgjerande paret
ax = fig.add_subplot(gs[2]); ax.set_xlim(0, 20); ax.set_ylim(2.9, -0.7); ax.axis('off')
ax.text(0, -0.5, 'c', fontsize=12, fontweight='bold', va='bottom'); ax.text(0.75, -0.5, 'Prøva båten ikkje kan forvirre: lærene vel kvar sitt band', fontsize=11, va='bottom')
kd, lb = kort_dyr[0], lang_billeg[0]
strip(ax, kd, 1.0, 0.1, 12.5, u=0.16, lw=1.3); ax.text(14.2, 0.45, f'K {kd["K"]} · Φ {nk(kd["phi"], 2)}\ninnstiginga vel', **MONO, va='center')
strip(ax, lb, 1.0, 1.75, 12.5, u=0.16, lw=1.3); ax.text(14.2, 2.0, f'K {lb["K"]} · Φ {nk(lb["phi"], 2)}\nhanda vel', **MONO, va='center')
lagre(fig, 'u4-ornament')
