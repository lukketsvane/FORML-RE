"""V3: kor presist må hoggaren kopiere? For kvar lære og lyskjegle: kopifeilen (sd i stamnreising) som gjev den sanne spreiinga innan berg
(observert spreiing minus registratorfeilen), samanlikna med feilen til ein registrator som kalkerer same skip."""
import sys, json; sys.path.insert(0, '/home/claude/utf')
from l_modell import *
K1 = json.load(open(UT / 'k1_resultat.json')); z = np.load(CACHE / 'skip.npz'); VR = float(z['rho'].var())
OBS = 0.0733                                                     # median sd innan stad, stamnreising (l_kalibrer)
REGF = {k: dict(sd=float(np.sqrt(K1['registrator'][k]['stamnreising']['feil'] * VR)), ki=[float(np.sqrt(x * VR)) for x in K1['registrator'][k]['stamnreising']['feil_ki']])
        for k in ('uavhengig+uklar / skip', 'uavhengig / skip')}
def innan(laere, r, g, sig, n=6):
    P['g'] = g; w = []
    for s in range(n):
        k = Kyst(laere, 100 + s, r=r); k.sig = sig; k.kjor(P['T0']); w.append(np.median(k.buf.std(1, ddof=1), 0)[1])
    return float(np.mean(w))
def kalibrer(laere, r, g, maal):
    sig = np.array(SIG.get(laere, P['sig']), float).copy()
    for it in range(8):
        m = innan(laere, r, g, sig); sig[1] *= (maal / m) ** 0.9
    return float(sig[1]), innan(laere, r, g, sig, 8)
if __name__ == '__main__':
    R = {'registrator': REGF, 'res': []}
    for kk, v in REGF.items():
        maal = float(np.sqrt(max(OBS ** 2 - v['sd'] ** 2, 1e-6))); R.setdefault('maal', {})[kk] = maal
        print(f'{kk}: registratorfeil sd {v["sd"]:.4f} ({v["ki"][0]:.4f}–{v["ki"][1]:.4f}) | sann spreiing innan berg {maal:.4f}')
    oppsett = [('sverm', 10, 0.0), ('sverm', 25, 0.0), ('sverm', 60, 0.0), ('sverm', 300, 0.0), ('attraksjon', 25, 0.2), ('innstiging', 25, 0.2), ('innstiging', 25, 0.4), ('innstiging', 300, 0.2), ('to former', 25, 0.2)]
    for laere, r, g in oppsett:
        rad = dict(laere=laere, r=r, g=g)
        for kk in REGF:
            s, kontroll = kalibrer(laere, r, g, R['maal'][kk]); rad[kk] = dict(sig=s, kontroll=kontroll, forhold=REGF[kk]['sd'] / s)
        R['res'].append(rad)
        print(f'{laere:11s} r {r:4d} g {g:.1f} | kopifeil som trengst (sd ρ): ' + ' | '.join(f'{kk[:9]} {rad[kk]["sig"]:.4f} (registrator {rad[kk]["forhold"]:.1f}× større)' for kk in REGF), flush=True)
    json.dump(R, open(UT / 'v3_resultat.json', 'w'), indent=1, ensure_ascii=False)
