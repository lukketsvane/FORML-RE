"""E12c: the registered rule over corpus size and measurement error, at the default tile world."""
import json
from e12_robust import *
NS = [500, 1000, 2000, 4000, 8000, 16000]; SIG = [0.0, 0.05, 0.1, 0.25, 0.5]
R = json.load(open("e12.json")); R["C"] = {}; k = 500
for n in NS:
    for s in SIG:
        R["C"][f"{n}_{s}"] = cell(1.0, A_COST, A_L, A_SYM, N=n, sig=s, seed=k, reps=200); k += 1
    print(n, flush=True)
R["grid"]["NS"] = NS; R["grid"]["SIG"] = SIG
json.dump(R, open("e12.json", "w"), indent=1)
for n in NS: print(n, " ".join(f"{R['C'][f'{n}_{s}']['null_eq']:.2f}/{R['C'][f'{n}_{s}']['g_found']:.2f}/{R['C'][f'{n}_{s}']['null_claim']:.2f}/{R['C'][f'{n}_{s}']['null_o3']:.2f}" for s in SIG))
