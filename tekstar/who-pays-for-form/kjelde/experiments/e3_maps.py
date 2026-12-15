"""E3 extended: the light cone each starting form demands (foresight map) and bundles of runs."""
import json, math, numpy as np
from collections import deque
GH, GW = 21, 45; GOAL = (10, 42); A_HALF = 4

def make_cup(L, a=A_HALF, cb=24):
    forb = np.zeros((GH, GW), bool)
    forb[10 - a:10 + a + 1, cb] = True
    forb[10 - a, cb - L:cb + 1] = True; forb[10 + a, cb - L:cb + 1] = True
    return forb
def graph(forb):
    cells = [(r, c) for r in range(GH) for c in range(GW) if not forb[r, c]]
    idx = {p: i for i, p in enumerate(cells)}; nb = []
    for (r, c) in cells:
        nb.append([idx[(r + dr, c + dc)] for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if 0 <= r + dr < GH and 0 <= c + dc < GW and not forb[r + dr, c + dc]])
    n = len(cells); D = np.full((n, n), 10**6, dtype=np.int32)
    for s in range(n):
        D[s, s] = 0; q = deque([s])
        while q:
            u = q.popleft()
            for v in nb[u]:
                if D[s, v] > D[s, u] + 1: D[s, v] = D[s, u] + 1; q.append(v)
    pos = np.array(cells); est = np.hypot(pos[:, 0] - GOAL[0], pos[:, 1] - GOAL[1])
    return cells, idx, nb, D, est

def run_from(G, start, h, g, tmax=3000, thermal_T=None):
    """As in the supplement (cell 6)."""
    cells, idx, nb, D, est = G; x = idx[start]; goal = idx[GOAL]; traj = [x]
    for t in range(tmax):
        if x == goal: break
        if thermal_T is not None:
            y = nb[x][g.integers(len(nb[x]))]
            if g.random() < math.exp(-max(0.0, est[y] - est[x]) / thermal_T): x = y
        else:
            cand = np.flatnonzero(D[x] <= h); bv = est[cand].min()
            if bv < est[x] - 1e-9:
                tgt = g.choice(cand[np.isclose(est[cand], bv)])
                st = [v for v in nb[x] if D[v, tgt] == D[x, tgt] - 1]; x = st[g.integers(len(st))]
            else:
                x = nb[x][g.integers(len(nb[x]))]
        traj.append(x)
    return dict(success=(x == goal), steps=len(traj) - 1, traj=traj)

def needs_luck(G, x, h):
    """Deterministic greedy rule from x with light cone h: True if it ever has nothing better in view."""
    cells, idx, nb, D, est = G; goal = idx[GOAL]; seen = set()
    while x != goal:
        if x in seen: return True
        seen.add(x)
        cand = np.flatnonzero(D[x] <= h); bv = est[cand].min()
        if bv >= est[x] - 1e-9: return True
        tgt = cand[np.isclose(est[cand], bv)][0]
        x = [v for v in nb[x] if D[v, tgt] == D[x, tgt] - 1][0]
    return False

def foresight_map(L, hmax=40):
    G = graph(make_cup(L)); cells, idx = G[0], G[1]
    M = np.full((GH, GW), np.nan)
    for (r, c), i in idx.items():
        for h in range(1, hmax + 1):
            if not needs_luck(G, i, h): M[r, c] = h; break
    return M, G

if __name__ == "__main__":
    RES = {}
    maps = {}
    for L in (2, 4, 6, 8):
        M, G = foresight_map(L); maps[L] = M
        RES[f"L{L}"] = dict(h_at_start=float(M[10, 23]), h_max_inside=float(np.nanmax(M)),
                           cells_needing_more_than_1=int(np.nansum(M > 1)))
    np.savez("e3_maps.npz", **{f"L{L}": maps[L] for L in maps})
    # bundles from the start cell inside the cup with arm 6
    G = graph(make_cup(6)); g = np.random.default_rng(3406); B = {}
    for h in (5, 16, 17, "thermal"):
        runs = [run_from(G, (10, 23), 1, g, thermal_T=1.0) if h == "thermal" else run_from(G, (10, 23), h, g) for _ in range(60)]
        B[str(h)] = [np.array([G[0][i] for i in r["traj"]]) for r in runs]
        RES[f"bundle_{h}"] = dict(success=float(np.mean([r["success"] for r in runs])),
                                  median_steps=float(np.median([r["steps"] for r in runs])))
    np.save("e3_bundles.npy", np.array(B, dtype=object), allow_pickle=True)
    json.dump(RES, open("e3_maps.json", "w"), indent=1)
    print(json.dumps(RES, indent=1))

def can_escape(G, x0, h):
    """True if some choice among equally good targets and steps reaches the goal without ever having nothing better in view."""
    cells, idx, nb, D, est = G; goal = idx[GOAL]
    stack, seen = [x0], {x0}
    while stack:
        x = stack.pop()
        if x == goal: return True
        cand = np.flatnonzero(D[x] <= h); bv = est[cand].min()
        if bv >= est[x] - 1e-9: continue
        for tgt in cand[np.isclose(est[cand], bv)]:
            for v in nb[x]:
                if D[v, tgt] == D[x, tgt] - 1 and v not in seen:
                    seen.add(v); stack.append(v)
    return False
