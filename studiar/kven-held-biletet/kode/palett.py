"""Prøve av 6.613 på folk som gjev form: paletten på r/place fekk åtte nye fargar to gonger.

PARET. Kvar konto gjev høgst eitt par: den siste streken med ein gamal farge før skiftet og den fyrste
etter. Har ikkje vurderingane til kontoen endra seg, og skifter ikkje forholdet mellom to gamle fargar
når nye kjem til (6.613), er rekkjefølgja i paret slump. Smaken til kontoen fell bort av seg sjølv.

MÅLET k. Dei nye fargane tek ein del av strekane. Anten tek dei like stor del frå kvar gamal farge
(k = 0, det 6.613 seier), eller dei tek alt frå dei gamle dei liknar (k = 1). For kvart felt på 25 × 25
ruter reknar me kva kvar gamal farge då hadde tapt, z, og k er hellinga på z i para.

UVISSA. Fargane glir òg når ingen ny kjem til, og den som er mykje brukt akkurat før, er litt mindre brukt
etter. Difor vert det same rekna på nullstader: tidspunkt der ingen ny farge kom, som om dei nye hadde kome
der, like mange i kvart felt. Vindauga går ikkje over i kvarandre. Middelet av nullstadene vert trekt frå,
spreiinga mellom dei går inn i uvissa, og talet på dei avgjer kor vid fordelinga er (Student).
"""
import numba as nb
import numpy as np
from scipy.stats import t as student

import fargar as F

TIME = 3_600_000
SIDE, BREIDD, FELT = 1000, 2000, 25
NF = SIDE // FELT


@nb.njit(cache=True)
def par(U, C, P, lo, midt, hi, tal_brukarar, gamle):
    """Siste gamle farge i [lo, midt) og fyrste i [midt, hi) for kvar konto, berre på det fyrste feltet."""
    for_ = np.full(tal_brukarar, -1, np.int32)
    ute = np.empty((min(hi - midt, tal_brukarar), 4), np.int32)
    n = 0
    for i in range(midt - 1, lo - 1, -1):
        p = P[i]
        if p % BREIDD < SIDE and p // BREIDD < SIDE and C[i] < gamle and for_[U[i]] == -1:
            for_[U[i]] = i - lo
    for i in range(midt, hi):
        p = P[i]
        if C[i] >= gamle or p % BREIDD >= SIDE or p // BREIDD >= SIDE:
            continue
        u = U[i]
        if for_[u] >= 0:
            a = for_[u] + lo
            ute[n, 0], ute[n, 1], ute[n, 2], ute[n, 3] = C[a], C[i], P[a], P[i]
            n += 1
            for_[u] = -2
    return ute[:n]


@nb.njit(cache=True)
def tel(C, P, lo, hi, fargar):
    """Strekar per felt og farge på det fyrste feltet."""
    N = np.zeros((NF * NF, fargar), np.int64)
    for i in range(lo, hi):
        x, y = P[i] % BREIDD, P[i] // BREIDD
        if x < SIDE and y < SIDE and C[i] < fargar:
            N[y // FELT * NF + x // FELT, C[i]] += 1
    return N


def felt(P):
    return P // BREIDD // FELT * NF + P % BREIDD // FELT


def blokk(P, side=100):
    return P // BREIDD // side * (SIDE // side) + P % BREIDD // side


def nykomne(T, C, P, t0, vindauge, gamle, nye):
    """Delen kvar ny farge tok av strekane i kvart felt etter skiftet, og delen dei tok i alt."""
    midt, hi = np.searchsorted(T, [t0, t0 + vindauge])
    e = tel(C, P, midt, hi, gamle + nye).astype(float)
    return e[:, gamle:] / np.maximum(e.sum(1, keepdims=True), 1), float(e[:, gamle:].sum() / e.sum())


def tap(T, C, P, t, vindauge, gamle, ny, flat):
    """tau[felt, gamal farge]: delen kvar gamal farge misser om alt dei nye tek, kjem frå dei gamle dei liknar,
    men aldri meir enn alt."""
    lo, midt = np.searchsorted(T, [t - vindauge, t])
    w = tel(C, P, lo, midt, gamle).astype(float) + .5
    w /= w.sum(1, keepdims=True)
    return np.minimum((ny / (w @ flat.T)) @ flat, 1)


def likna(gamle, nye):
    return np.exp(-F.D[gamle:gamle + nye, :gamle] / 10)


def trekk(T, U, C, P, t0, vindauge, gamle, tal_brukarar, same_felt=True):
    lo, midt, hi = np.searchsorted(T, [t0 - vindauge, t0, t0 + vindauge])
    X = par(U, C, P, lo, midt, hi, tal_brukarar, gamle)
    return X[(felt(X[:, 2]) == felt(X[:, 3])) | (not same_felt)]


def finn_k(X, tau, del_, kl=None):
    """k og uvissa hans, klyngja på kl. Ein gamal farge held delen (1 - k)(1 - del) + k(1 - tau) av det han hadde."""
    f = felt(X[:, 3])
    a, e0, f0 = 1 - del_[f], 1 - tau[f, X[:, 1]], 1 - tau[f, X[:, 0]]
    q = e0 != f0
    a, e0, f0, k = a[q], e0[q], f0[q], 0.

    def skaar(k):
        he, hf = np.maximum((1 - k) * a + k * e0, .02), np.maximum((1 - k) * a + k * f0, .02)
        return hf / (he + hf) * ((e0 - a) / he - (f0 - a) / hf)
    for _ in range(60):
        s = skaar(k)
        h = (skaar(k + 1e-4).sum() - skaar(k - 1e-4).sum()) / 2e-4
        steg = float(np.clip(-s.sum() / h if h < 0 else np.sign(s.sum()) * .1, -.3, .3))
        k += steg
        if abs(steg) < 1e-8:
            break
    s = skaar(k)
    if kl is not None:
        s = np.bincount(np.unique(kl[q], return_inverse=True)[1], s)
    return k, float(np.sqrt((s ** 2).sum()) / abs(h)), int(q.sum())


def nullstader(vindauge, grenser):
    """Midtpunkta i vindauge som ikkje går over i kvarandre, og som held seg innanfor grensene."""
    return [m for a, b in grenser for m in range(a + vindauge, b - vindauge + 1, 2 * vindauge)]


def prov(T, U, C, P, n, t0, vindauge, gamle, nye, null, lokke=0, same_felt=True):
    """k ved skiftet, målt frå middelet av nullstadene. Lokkefargane er dei nye med likskapen stokka om."""
    ny, del_nye = nykomne(T, C, P, t0, vindauge, gamle, nye)
    flat, del_ = likna(gamle, nye), ny.sum(1)
    rad = []
    for t in [t0, *null]:
        X = trekk(T, U, C, P, t, vindauge, gamle, n, same_felt)
        rad.append(finn_k(X, tap(T, C, P, t, vindauge, gamle, ny, flat), del_, blokk(X[:, 3])))
        X0 = X if t == t0 else X0
    pl, m = np.array([r[0] for r in rad[1:]]), len(null)
    k, rom, tid = rad[0][0] - pl.mean(), rad[0][1], pl.std(ddof=1) * np.sqrt(1 + 1 / m)
    g, falske = np.random.default_rng(613), []
    for _ in range(lokke):
        falske.append(finn_k(X0, tap(T, C, P, t0, vindauge, gamle, ny, flat[:, g.permutation(gamle)]), del_)[0])
    return {"k": float(k), "uvisse": float(np.hypot(rom, tid)), "rom": rom, "tid": float(tid), "par": rad[0][2],
            "raa": rad[0][0], "null": pl.tolist(), "fridom": m - 1, "del_nye": del_nye, "lokke": falske}


GRENSE = .10


def dom(skifte):
    """Éin lov, to skifte: han fell om han fell ved eitt av dei (2,5 prosent i kvar ende, delt på to skifte),
    og står berre om han står ved båe (2,5 prosent i kvar ende)."""
    def rom(s, p):
        h = student.ppf(1 - p, s["fridom"]) * s["uvisse"]
        return s["k"] - h, s["k"] + h
    if any(a > GRENSE or b < -GRENSE for a, b in (rom(s, .0125) for s in skifte)):
        return "FELL"
    if all(-GRENSE < a and b < GRENSE for a, b in (rom(s, .025) for s in skifte)):
        return "STOD"
    return "UAVGJORT"
