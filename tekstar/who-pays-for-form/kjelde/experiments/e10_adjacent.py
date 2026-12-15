"""E10: the occupied set grows by adjacency (P1). Makers walk the tile world with the stitch grammar (one cell per
step) or, as a functionalist null with the same landscape, draw any form directly. Heavy forms (9 or more inked
cells) are forbidden until a new tool opens them at t0."""
import json, numpy as np
from tw import *

SEED = 0                                   # the empty band: first marks
HEAVY = nfill >= 9
phi = Phi(cost_stitch)
dist_seed = nfill.copy()                   # Hamming distance from the empty band = number of inked cells
T, T0, M = 1200, 400, 40

def run(kernel="local", seed=0):
    g = np.random.default_rng(seed)
    x = np.full(M, SEED); first = np.full(NT, -1); first[SEED] = 0
    occ_hist = []
    events_d = []                          # grammar distance from the nearest occupied form, for each new occupation
    occupied = np.zeros(NT, bool); occupied[SEED] = True
    for t in range(1, T + 1):
        forb = HEAVY if t < T0 else np.zeros(NT, bool)
        if kernel == "local":
            y = x ^ (1 << g.integers(0, NC, M))
        else:                              # global proposals from the grammar's base distribution (uniform for stitch)
            y = g.integers(0, NT, M)
        ok = (~forb[y]) & (g.random(M) < np.exp(-(phi[y] - phi[x])))
        x = np.where(ok, y, x)
        new = np.unique(x[~occupied[x]])
        if occupied.sum() < 150:
            occ_idx = np.flatnonzero(occupied)
            for v in new:
                events_d.append((t, int(np.min([bin(int(v) ^ int(o)).count("1") for o in occ_idx]))))
        occupied[new] = True; first[new] = t
        if t in (3, 12, 48, 399, 656): occ_hist.append((t, occupied.copy()))
    return first, occ_hist, events_d

if __name__ == "__main__":
    RES = {}
    ex = {k: run(k, seed=11) for k in ("local", "global")}
    np.save("e10_example.npy", np.array({k: dict(first=v[0], snaps=v[1]) for k, v in ex.items()}, dtype=object), allow_pickle=True)
    stats = {}
    for k in ("local", "global"):
        F, ED = [], []
        for s in range(20):
            f, _, ed = run(k, seed=200 + s); F.append(f); ED += [d for (t, d) in ed]
        F = np.array(F); stats[k] = F
        # median first-occupation time by distance from the seed, among forms occupied before t0 (light forms)
        byd = {}
        for d in range(0, 9):
            v = F[:, (dist_seed == d)]; v = v[v >= 0]
            byd[d] = round(float(np.median(v)), 1) if v.size else None
        # opened region: median delay after t0, by distance from the old boundary (fill - 8)
        lag = {}
        for d in (1, 2, 3, 4):
            v = F[:, (nfill == 8 + d)]; v = v[v >= 0]
            lag[d] = round(float(np.median(v - T0)), 1) if v.size else None
        ED = np.array(ED)
        RES[k] = dict(median_first_time_by_distance_from_seed=byd, median_lag_after_opening_by_distance=lag,
                      share_first150_new_forms_one_step_from_occupied=round(float((ED == 1).mean()), 3),
                      mean_step_of_new_forms=round(float(ED.mean()), 2),
                      share_occupied_end=round(float((F >= 0).mean()), 3),
                      share_heavy_occupied_end=round(float((F[:, HEAVY] >= 0).mean()), 3))
    np.savez("e10_stats.npz", local=stats["local"], glob=stats["global"])
    json.dump(RES, open("e10.json", "w"), indent=1)
    print(json.dumps(RES, indent=1))
