"""S4: mål κ og ρ på begge teikningane av same skipsliknande figur, med samsvarande oppretting
(den andre teikninga får same opp/ned og spegling som den fyrste, eller 180° i tillegg; aldri ny spegling)."""
import sys, pickle, collections, json; sys.path.insert(0, '/home/claude/utf')
from felles import *
from e0_skip import plasser, W, H
from d1_annan_baat import opprett_t, maal, blur, REF
rows = pickle.load(open(CACHE / 's3_figurpar.pkl', 'rb'))
def kand(s): return [s, s[:, ::-1], s[::-1, :], s[::-1, ::-1]]
def kr(a, b): a = blur(a); b = blur(b); return float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
def profil(x):
    ink = x > 0.5; cols = ink.any(0); top = np.where(cols, np.argmax(ink, 0), np.nan); bot = np.where(cols, H - 1 - np.argmax(ink[::-1], 0), np.nan); return top, bot
def par(a, b, t=1.8):
    ra, rb = opprett_t(a, t), opprett_t(b, t)
    if ra is None or rb is None: return None
    Pa = [plasser(c) for c in kand(ra[0])]; ba = int(np.argmax([kr(p, REF) for p in Pa])); xa = Pa[ba]
    Pb = [plasser(c) for c in kand(rb[0])]; cb = [ba, ba ^ 3]; bb = cb[int(np.argmax([kr(Pb[c], xa) for c in cb]))]; xb = Pb[bb]
    fri = int(np.argmax([kr(p, REF) for p in Pb]))
    ma, mb = maal(xa), maal(xb)
    if not (np.isfinite(ma).all() and np.isfinite(mb).all()): return None
    return dict(xa=xa, xb=xb, ma=ma, mb=mb, kr=kr(xa, xb), fri_lik=(fri == bb), aspa=ra[2], aspb=rb[2])
if __name__ == '__main__':
    out = []
    for r in rows:
        p = par(r['a'], r['b'])
        if p is not None: out.append({**r, **p})
    print('skipsliknande par (begge langstrekte ≥1,8):', len(out), collections.Counter(o['slag'] for o in out))
    R = {}
    for s in ('same teikning', 'uklar', 'uavhengig'):
        o = [x for x in out if x['slag'] == s]
        if len(o) < 5: continue
        A = np.array([x['ma'] for x in o]); B = np.array([x['mb'] for x in o]); d = A - B
        R[s] = dict(n=len(o), arkpar=len(set((x['sa'], x['sb']) for x in o)), sd=(d.std(0) / np.sqrt(2)).tolist(), r=[float(np.corrcoef(A[:, j], B[:, j])[0, 1]) for j in range(4)],
                    kr_median=float(np.median([x['kr'] for x in o])), fri_lik=float(np.mean([x['fri_lik'] for x in o])))
        print(s, 'n', len(o), 'arkpar', R[s]['arkpar'], '| sd per teikning κ ρ høg låg', np.round(R[s]['sd'], 4), '| r', np.round(R[s]['r'], 2), '| omrisskorr. median', round(R[s]['kr_median'], 2), '| same snuing utan hjelp', round(R[s]['fri_lik'], 2))
    pickle.dump(out, open(CACHE / 's4_skipspar.pkl', 'wb')); json.dump(R, open(UT / 's4_resultat.json', 'w'), indent=1)
