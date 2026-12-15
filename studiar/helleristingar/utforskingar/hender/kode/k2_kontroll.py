"""K2: kontrollar til K1. (a) storleik: er naboskip like store, og følgjer forma storleiken? Same korrelogram på restar etter storleik.
(b) flåtar: naboskip med same retning og same storleik er dei beste kandidatane for «same hand, same stund».
(c) retta korrelogram: (observert minus registratorstil) delt på pålitelegheita, med uvissa frå båe ledd."""
import sys, pickle, json; sys.path.insert(0, '/home/claude/utf')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import k1_korrelogram as k
from felles import *
I, J, kl, ki, si, pos, Lmed, Z, MAAL, NAMN, NK = k.I, k.J, k.kl, k.ki, k.si, k.pos, k.Lmed, k.Z, k.MAAL, k.NAMN, k.NK
z = k.z; ang = z['ang']; n = k.n
R = {}
# ---------- (a) storleik ----------
ls = np.log(pos[:, 2] / Lmed); la_ = np.log(pos[:, 2])                                   # storleik relativt til arket, og rå
same = ki[I] == ki[J]; flerark = np.bincount(ki)[ki] > 1
def kor(a, b): return float(np.corrcoef(a, b)[0, 1])
nab = (kl >= 0) & (kl <= 1); fjern = (kl == 3) | (kl == 4)
R['storleik'] = dict(nabo_r=kor(np.r_[ls[I[nab]], ls[J[nab]]], np.r_[ls[J[nab]], ls[I[nab]]]), fjern_r=kor(np.r_[ls[I[fjern]], ls[J[fjern]]], np.r_[ls[J[fjern]], ls[I[fjern]]]),
                     form_mot_storleik={m: float(np.sqrt(((np.linalg.lstsq(np.c_[ls[flerark], np.ones(flerark.sum())], zz[flerark], rcond=None)[0][0] * ls[flerark][:, None]) ** 2).mean(0).sum() / (zz[flerark] ** 2).mean(0).sum())) for m, zz in zip(MAAL, Z)})
print('storleik: naboskip r', round(R['storleik']['nabo_r'], 3), '| fjerne på same ark r', round(R['storleik']['fjern_r'], 3), '| del av forma som følgjer storleiken (R):', {m: round(v, 3) for m, v in R['storleik']['form_mot_storleik'].items()})
Zr = []
for zz in Z:
    A = np.c_[ls, ls ** 2, np.ones(n)]; b = np.linalg.lstsq(A[flerark], zz[flerark], rcond=None)[0]; r_ = zz - A @ b * flerark[:, None]; Zr.append(r_)
R['restar'] = {}
for m, zz, z0 in zip(MAAL, Zr, Z):
    g = np.einsum('ij,ij->i', zz[I], zz[J]) if zz.shape[1] < 100 else (zz @ zz.T)[I, J]
    S, N = k.klassesum(g, si); r0 = S.sum((1, 2)) / np.maximum(N.sum((1, 2)), 1); R['restar'][m] = r0.tolist()
    print('restar etter storleik', m.ljust(13), ' '.join(f'{v:+.3f}' for v in r0[:6]))
# ---------- (b) flåtar ----------
dv = np.abs((ang[I] - ang[J] + 90) % 180 - 90); lr = np.abs(np.log(pos[I, 2] / pos[J, 2]))
naer = (kl >= 0) & (kl <= 1)
grupper = {'flåte (retning <15°, storleik <1,3×)': naer & (dv < 15) & (lr < np.log(1.3)), 'nabo, ikkje flåte': naer & ~((dv < 15) & (lr < np.log(1.3))),
           'flåte, tett (<1 skipslengd)': (kl == 0) & (dv < 15) & (lr < np.log(1.3)), 'fjern, same retning og storleik': ((kl == 3) | (kl == 4)) & (dv < 15) & (lr < np.log(1.3))}
R['flaate'] = {}; FB = {}
rng = np.random.default_rng(SEED + 700); us = np.unique(si)
for nm, msk in grupper.items():
    w = np.nonzero(msk)[0]; ut = dict(n=int(len(w)))
    for m, zz in zip(MAAL, Z):
        g = np.einsum('ij,ij->i', zz[I[w]], zz[J[w]]); sk = si[I[w]]; bs = []
        for _ in range(1000):
            c = np.bincount(rng.choice(us, len(us)), minlength=us.max() + 1)[sk]; bs.append((g * c).sum() / max(c.sum(), 1))
        ut[m] = dict(r=float(g.mean()), ki=np.percentile(bs, [2.5, 97.5]).tolist()); FB[(nm, m)] = np.array(bs)
    R['flaate'][nm] = ut
    print(f'{nm:40s} n {ut["n"]:5d} | ' + ' | '.join(f'{m[:6]} {ut[m]["r"]:+.3f} ({ut[m]["ki"][0]:+.2f}–{ut[m]["ki"][1]:+.2f})' for m in MAAL))
# ---------- (c) retta korrelogram ----------
B = pickle.load(open(CACHE / 'k1_boot.pkl', 'rb')); BO = B['BO']; RR = B['R']; R['retta'] = {}
rng = np.random.default_rng(SEED + 800)
for kilde in ('uavhengig / skip', 'uavhengig+uklar / skip'):
    reg = RR['registrator'][kilde]; R['retta'][kilde] = {}
    for m in MAAL:
        bo = BO[m]; e = np.array(reg[m]['boot_feil']); s = np.clip(np.array(reg[m]['boot_stil']), 0, None)
        ii = rng.integers(0, len(bo), 4000); jj = rng.integers(0, len(e), 4000)
        st = np.where(np.arange(NK) < 5, 1.0, 0.0)[None] * s[jj][:, None]                 # stil berre på same ark
        ret = (bo[ii] - st) / np.clip(1 - e[jj], 0.05, None)[:, None]
        r0 = (np.array(RR['obs'][m]['r']) - np.where(np.arange(NK) < 5, max(reg[m]['stil'], 0), 0)) / max(1 - reg[m]['feil'], 0.05)
        R['retta'][kilde][m] = dict(r=r0.tolist(), ki=np.percentile(ret, [2.5, 97.5], 0).T.tolist(), rel=1 - reg[m]['feil'], rel_ki=[1 - reg[m]['feil_ki'][1], 1 - reg[m]['feil_ki'][0]])
        print(kilde[:16], m.ljust(13), 'rel', round(1 - reg[m]['feil'], 2), '|', ' '.join(f'{v:+.2f}({a:+.2f},{b:+.2f})' for v, (a, b) in list(zip(r0, R['retta'][kilde][m]['ki']))[:8]))
R['flaate_retta'] = {}
for kilde in ('uavhengig / skip', 'uavhengig+uklar / skip'):
    reg = RR['registrator'][kilde]; R['flaate_retta'][kilde] = {}
    for nm in grupper:
        R['flaate_retta'][kilde][nm] = {}
        for m in MAAL[1:]:
            e = np.array(reg[m]['boot_feil']); s = np.clip(np.array(reg[m]['boot_stil']), 0, None); bo = FB[(nm, m)]
            ii = rng.integers(0, len(bo), 4000); jj = rng.integers(0, len(e), 4000); ret = (bo[ii] - s[jj]) / np.clip(1 - e[jj], 0.05, None)
            r0 = (R['flaate'][nm][m]['r'] - max(reg[m]['stil'], 0)) / max(1 - reg[m]['feil'], 0.05)
            R['flaate_retta'][kilde][nm][m] = dict(r=float(r0), ki=np.percentile(ret, [2.5, 97.5]).tolist())
        print('retta', kilde[:16], nm[:30].ljust(30), ' | '.join(f'{m[:6]} {v["r"]:+.2f} ({v["ki"][0]:+.2f}–{v["ki"][1]:+.2f})' for m, v in R['flaate_retta'][kilde][nm].items()))
json.dump(R, open(UT / 'k2_resultat.json', 'w'), indent=1, ensure_ascii=False)
