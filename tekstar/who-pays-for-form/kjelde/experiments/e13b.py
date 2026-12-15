"""E13b: design effect against forms per chain, and recovery when the corpus is enlarged by the design effect."""
import json, numpy as np
from e13_chains import *
R = json.load(open("e13.json"))
D = {}
for p in (0.5, 0.1):
    for M in (500, 1000, 2000, 4000):
        g = np.random.default_rng(int(p * 1000) + M)
        rs = [study(0.0, M, p, g) for _ in range(100)]
        D[f"p{p}_M{M}"] = round(float(np.median([x["deff"] for x in rs])), 2)
        print(p, M, D[f"p{p}_M{M}"], flush=True)
R["deff_extra"] = D
REC = {}
for p, M, N in ((0.5, 200, 40000), (0.1, 400, 200000)):
    for gamma in (0.0, 0.1):
        g = np.random.default_rng(int(N + gamma * 100))
        rs = [study(gamma, M, p, g, N=N) for _ in range(100)]
        oj = np.bincount([x["o_jk"] for x in rs], minlength=5)[1:] / 100
        on = np.bincount([x["o_naive"] for x in rs], minlength=5)[1:] / 100
        REC[f"p{p}_M{M}_N{N}_g{gamma}"] = dict(jackknife=[round(float(v), 3) for v in oj], naive=[round(float(v), 3) for v in on],
                                               deff=round(float(np.median([x["deff"] for x in rs])), 2))
        print(p, M, N, gamma, REC[f"p{p}_M{M}_N{N}_g{gamma}"], flush=True)
R["recovery"] = REC
json.dump(R, open("e13.json", "w"), indent=1)
