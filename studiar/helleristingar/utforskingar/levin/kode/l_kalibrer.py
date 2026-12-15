"""Kalibrering: støyen i kvar lære vert sett slik at spreiinga innan berg er lik den målte (median sd innan stad, 2 671 skip)."""
import json
from l_modell import *
MAL = np.array([0.0329, 0.0733])
def innan(l, sig, n=8):
    w = []
    for s in range(n):
        k = Kyst(l, 100 + s); k.sig = sig; k.kjor(P['T0']); w.append(np.median(k.buf.std(1, ddof=1), 0))
    return np.mean(w, 0)
if __name__ == '__main__':
    SIG = {}
    for l in LAERER:
        sig = np.array([0.01, 0.02]) if l == 'sverm' else np.array([0.02, 0.045])
        for it in range(7):
            m = innan(l, sig, 6); sig = sig * (MAL / m) ** 0.9
        SIG[l] = sig.tolist(); print(l, np.round(sig, 4), np.round(innan(l, sig, 8), 4))
    json.dump(SIG, open(CACHE / 'l_sig.json', 'w'), indent=1)
