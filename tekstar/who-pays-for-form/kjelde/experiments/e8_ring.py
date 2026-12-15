"""E8: style as swarm in the tile world. A ring of makers copies a neighbour's band and re-makes it with the
stitch grammar under its own habit and the shared landscape. Space-time diagram: each row a generation, each
row the ring's bands side by side, so the corpus of one generation is itself a band."""
import json, numpy as np
from tw import *

MOTIF = {0: 1445, 1: 1365}            # checker and vertical stripes: equal tension (0.9), K = 4, fill 6
phi0 = Phi(cost_stitch)
hamT = lambda T: np.array([bin(x ^ T).count("1") for x in range(NT)])

def run_ring(N=24, T=100, n_steps=1, p_h=0.5, beta=3.0, block=6, swap_at=None, c_det=0.0, target=240,
             seed=0, copy=True, p_mut=1.0, p_copy=0.5):
    g = np.random.default_rng(seed)
    pol = (np.arange(N) // block) % 2
    phi = phi0 + c_det * hamT(target)
    x = g.integers(0, NT, N)
    hist, pols = [x.copy()], [pol.copy()]
    for t in range(1, T + 1):
        if swap_at is not None and t == swap_at:
            pol = 1 - pol
        if copy:
            j = (np.arange(N) + g.choice([-1, 1], N)) % N
            j = np.where(g.random(N) < p_copy, j, np.arange(N))
            x = hist[-1][j].copy()
        else:
            x = hist[-1].copy()
        for _ in range(n_steps):
            mot = np.array([MOTIF[p] for p in pol])
            diff = x ^ mot
            use_h = g.random(N) < p_h
            flip = np.empty(N, np.int64)
            for i in range(N):
                if use_h[i] and diff[i]:
                    cand = np.flatnonzero((diff[i] >> np.arange(NC)) & 1)
                    flip[i] = g.choice(cand)
                else:
                    flip[i] = g.integers(NC)
            y = x ^ (1 << flip)
            acc = (g.random(N) < np.exp(-beta * (phi[y] - phi[x]))) & (g.random(N) < p_mut)
            x = np.where(acc, y, x)
        hist.append(x.copy()); pols.append(pol.copy())
    return np.array(hist), np.array(pols)

def follow(hist, pols):
    """Share of makers whose band is nearer (Hamming) to their own policy's motif than to the other's."""
    hA, hB = hamT(MOTIF[0]), hamT(MOTIF[1])
    own = np.where(pols == 0, hA[hist], hB[hist]); other = np.where(pols == 0, hB[hist], hA[hist])
    return (own < other).mean(1) - (own > other).mean(1)     # +1 all follow, -1 all follow the other style

def runs_of_identical(row):
    """Mean length of runs of identical neighbouring bands around the ring (domain size)."""
    same = np.r_[row[1:] == row[:-1], row[0] == row[-1]]
    if same.all(): return float(len(row))
    k = np.flatnonzero(~same); runs = np.diff(np.r_[k, k[0] + len(row)])
    return float(runs.mean())

if __name__ == "__main__":
    RES = {}
    SW = 50
    free, fpol = run_ring(swap_at=SW, seed=8)
    det, dpol = run_ring(swap_at=SW, seed=8, c_det=1.0)
    noc, npol = run_ring(swap_at=SW, seed=8, copy=False)
    np.savez("e8_example.npz", free=free, fpol=fpol, det=det, dpol=dpol, noc=noc, npol=npol)
    S = {}
    for name, kw in (("free", {}), ("det", dict(c_det=1.0)), ("noc", dict(copy=False))):
        F, DOM, TG = [], [], []
        for s_ in range(40):
            h, p = run_ring(swap_at=SW, seed=100 + s_, **kw)
            F.append(follow(h, p)); DOM.append([runs_of_identical(r) for r in h]); TG.append((h == 240).mean(1))
        F, DOM, TG = map(np.array, (F, DOM, TG)); S[name] = F
        mF = F.mean(0)
        RES[name] = dict(follow_before=round(float(mF[SW - 10:SW].mean()), 3), follow_sd_before=round(float(F[:, SW - 10:SW].mean(1).std()), 3),
                         follow_after_swap=round(float(mF[SW]), 3), follow_end=round(float(mF[-10:].mean()), 3),
                         gens_to_positive=int(np.argmax(mF[SW:] > 0)),
                         gens_to_half=int(np.argmax(mF[SW:] > mF[SW - 10:SW].mean() / 2)),
                         domain_len=round(float(DOM[:, SW - 10:SW].mean()), 2), share_target=round(float(TG[:, SW - 10:SW].mean()), 3))
    np.savez("e8_stats.npz", **S)
    json.dump(RES, open("e8.json", "w"), indent=1)
    print(json.dumps(RES, indent=1))
