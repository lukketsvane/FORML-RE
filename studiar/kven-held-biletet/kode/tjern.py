"""To tjern (5.01211) på r/place: to stader med nett same bilete. Er dei haldne likt?

RØRSLA. Ei rute har stått urørt i minst ein time. Ein konto som ikkje har rørt noko slikt før, set ein
annan farge. Kjem den gamle fargen att innan ti minutt, sett av ein annan, er ruta retta. Det som ville ha
kome av slump, vert trekt frå. Ein strek som gjev ruta att fargen ho hadde før, er ikkje uro, men eit seint
nei, og vert ikkje rekna med. Utan den regelen ville ei rute som ikkje vart retta, få si eiga retting som
neste vitne.

DEI TO VITNA. Éin til tre timar etter vert same staden (5 × 5 ruter) rørt på nytt. Kva vil hende? Det eine
vitnet stod på staden førre gongen. Det andre stod på same tid ein annan stad, minst 200 ruter unna, der
biletet var det same, rute for rute, 31 ruter på kvar kant.

S = samvariasjonen mellom tvillingvitnet og den nye rørsla, delt på samvariasjonen mellom vitnet på staden
og den nye rørsla. Syner biletet alt som held staden, er S éin. Syner det ingenting, er S null.
"""
import numba as nb
import numpy as np

B = 2000
KVIT = 15
MIN = 60_000


@nb.njit(parallel=True)
def finn_rorsler(T, C, U, R, S, opna, ro_ms, frist_ms, stopp_ms):
    """Kvar gong ei rute i ro vert rørt. att: 1 retta av ein annan, 0 ikkje, 2 retta av den som rørte.
    jomfru: ingen hadde teikna på ruta før (nullprøva). sein: streken gjev ruta att den førre fargen som hadde
    stått der i ro."""
    tal = len(S) - 1
    m = np.zeros(tal + 1, np.int64)
    for p in nb.prange(tal):
        k, ft, fc = 0, np.int64(opna[p]), KVIT
        for a in range(S[p], S[p + 1]):
            i = R[a]
            t = np.int64(T[i])
            if t >= ft + ro_ms and C[i] != fc and t + frist_ms < stopp_ms:
                k += 1
            ft, fc = t, C[i]
        m[p + 1] = k
    for p in range(tal):
        m[p + 1] += m[p]
    n = m[tal]
    strek, gamal = np.empty(n, np.uint32), np.empty(n, np.uint8)
    jomfru, att, sein = np.empty(n, np.uint8), np.empty(n, np.uint8), np.empty(n, np.uint8)
    for p in nb.prange(tal):
        k, ft, fc, ny = m[p], np.int64(opna[p]), KVIT, 1
        sidan, rc = ft, 99
        for a in range(S[p], S[p + 1]):
            i = R[a]
            t = np.int64(T[i])
            if t >= ft + ro_ms and C[i] != fc and t + frist_ms < stopp_ms:
                u = 0
                for b in range(a + 1, S[p + 1]):
                    j = R[b]
                    if np.int64(T[j]) - t > frist_ms:
                        break
                    if C[j] == fc:
                        u = 2 if U[j] == U[i] else 1
                        break
                strek[k], gamal[k], jomfru[k], att[k], sein[k] = i, fc, ny, u, C[i] == rc
                k += 1
            if C[i] != fc:
                if t - sidan >= ro_ms:
                    rc = fc
                sidan = t
            ft, fc, ny = t, C[i], 0
    return strek, gamal, jomfru, att, sein


@nb.njit(parallel=True)
def blinde(T, C, R, S, ro_ms, bolk_ms, tal_bolkar, felt):
    """Strekar per felt, bolk og farge som ikkje set noko attende: anten stod fargen der alt, eller ruta
    hadde ikkje hatt han den siste tida."""
    F = B // felt
    N = np.zeros((F * F, tal_bolkar, 32), np.uint16)
    for fy in nb.prange(F):
        sist = np.empty(32, np.int64)
        for y in range(fy * felt, (fy + 1) * felt):
            for x in range(B):
                p, f = y * B + x, fy * F + x // felt
                sist[:] = -10 ** 12
                fc = KVIT
                for a in range(S[p], S[p + 1]):
                    i = R[a]
                    t, c = np.int64(T[i]), C[i]
                    if (c == fc or t - sist[c] > ro_ms) and t // bolk_ms < tal_bolkar:
                        N[f, t // bolk_ms, c] += 1
                    sist[fc] = t
                    fc = c
    return N


@nb.njit(parallel=True)
def slump(N, T, P, strek, gamal, bolk_ms, frist_ms, felt):
    """Sjansen for at ruta får att fargen av seg sjølv innan fristen, rekna frå dei ni felta ikring."""
    F, tal_bolkar = B // felt, N.shape[1]
    heile = np.zeros((tal_bolkar, 32))
    for b in nb.prange(tal_bolkar):
        for c in range(32):
            s = 0
            for f in range(F * F):
                s += N[f, b, c]
            heile[b, c] = s / (B * B)
    ut = np.empty(len(strek), np.float32)
    for k in nb.prange(len(strek)):
        p, t, c = P[strek[k]], np.int64(T[strek[k]]), gamal[k]
        y, x, b = p // B // felt, p % B // felt, t // bolk_ms
        s = n = 0.
        for yy in range(max(0, y - 1), min(F, y + 2)):
            for xx in range(max(0, x - 1), min(F, x + 2)):
                s += N[yy * F + xx, b, c]
                n += felt * felt
        ut[k] = 1 - np.exp(-(s + 500 * heile[b, c]) / (n + 500) * frist_ms / bolk_ms)
    return ut


@nb.njit
def avtrykk(P, C, strek, radius, tal):
    """Eitt tal for biletet rett før kvar strek, og kor mange fargar det har. `strek` stigande.
    Ei rute ingen har teikna på, er kvit, og det som er utanfor lerretet, er sin eigen farge."""
    side = 2 * radius + 1
    L = np.full((B + 2 * radius, B + 2 * radius), np.uint64(33))
    L[radius:radius + B, radius:radius + B] = np.uint64(KVIT + 1)
    ut, fargar = np.empty(len(strek), np.uint64), np.empty(len(strek), np.uint8)
    k = 0
    for i in range(len(P)):
        y, x = P[i] // B, P[i] % B
        if strek[k] == i:
            h, sett = np.uint64(0), np.uint64(0)
            for a in range(side):
                for b in range(side):
                    v = L[y + a, x + b]
                    h += v * tal[a * side + b]
                    sett |= np.uint64(1) << v
            m = 0
            while sett:
                sett &= sett - np.uint64(1)
                m += 1
            ut[k], fargar[k] = h, m
            k += 1
            if k == len(strek):
                break
        L[y + radius, x + radius] = np.uint64(C[i]) + np.uint64(1)
    return ut, fargar


def tilfeldige(radius, fro):
    g = np.random.default_rng(fro)
    return g.integers(1, 2 ** 63, (2 * radius + 1) ** 2, dtype=np.uint64) * np.uint64(2) + np.uint64(1)


@nb.njit
def para(t, p, h, celle_orden, celle, avtrykk_orden, plass, lo_ms, hi_ms, samtid_ms, avstand, fro):
    """For kvar rørsle i: neste rørsle på staden (lo til hi etter), og ein tvilling, trekt med lodd mellom
    alle med same avtrykk, samtidig og langt nok unna. -1 der det ikkje finst."""
    np.random.seed(fro)
    n = len(t)
    neste, tvilling, tal = np.full(n, -1), np.full(n, -1), np.zeros(n, np.int32)
    for q in range(n):
        i = celle_orden[q]
        for r in range(q + 1, n):
            j = celle_orden[r]
            if celle[j] != celle[i] or t[j] - t[i] >= hi_ms:
                break
            if t[j] - t[i] >= lo_ms:
                neste[i] = j
                break
    for i in range(n):
        if neste[i] < 0:
            continue
        m = 0
        for veg in (-1, 1):
            q = plass[i] + veg
            while 0 <= q < n:
                j = avtrykk_orden[q]
                if h[j] != h[i] or abs(t[j] - t[i]) > samtid_ms:
                    break
                if max(abs(p[j] // B - p[i] // B), abs(p[j] % B - p[i] % B)) >= avstand:
                    m += 1
                    if np.random.random() * m < 1:
                        tvilling[i] = j
                q += veg
        tal[i] = m
    return neste, tvilling, tal


def kov(a, b, w):
    return np.average((a - np.average(a, weights=w)) * (b - np.average(b, weights=w)), weights=w)


def maal(e, i, j, k, w, p, t, omkast=500, fro=5012):
    """S og uvissa hans. Omkasta gjev kvar 100 × 100-blokk og kvar time si tilfeldige vekt, for staden og tvillingen."""
    def S(v):
        return kov(e[k], e[j], v), kov(e[i], e[j], v)
    K, V = S(w)
    g = np.random.default_rng(fro)
    bl = lambda q: p[q] // B // 100 * 20 + p[q] % B // 100
    ut = np.empty((omkast, 2))
    for o in range(omkast):
        a, c = g.poisson(1, 400), g.poisson(1, 90)
        ut[o] = S(w * np.sqrt(a[bl(i)] * a[bl(k)]) * c[t[j] // (60 * MIN)] + 1e-12)
    r = ut[:, 0] / ut[:, 1]
    lo, hi = np.percentile(r, [1.25, 98.75])
    return {"S": K / V, "lo": lo, "hi": hi, "K": K, "V": V, "par": len(i), "tak_r": V / kov(e[j], e[j], w)}


def rorsler(T, U, C, P, R, S, opna, stopp, brukarar, utelat=None, pausar=(), ro=60 * MIN, frist=10 * MIN, felt=25, bolk=10 * MIN):
    """Rørslene prøva byggjer på, i tidsorden, og slumpen for kvar."""
    strek, gamal, jomfru, att, sein = finn_rorsler(T, C, U, R, S, opna, ro, frist, stopp)
    o = np.argsort(strek)
    strek, gamal, jomfru, att, sein = strek[o], gamal[o], jomfru[o], att[o], sein[o]
    N = blinde(T, C, R, S, ro, bolk, int(T[-1]) // bolk + 2, felt)
    sj = slump(N, T, P, strek, gamal, bolk, frist, felt)
    t, p = T[strek].astype(np.int64), P[strek].astype(np.int64)
    med = (att != 2) & (sj < .5)
    if utelat is not None:
        med &= ~utelat[p]
    for a, b in pausar:
        med &= ~((t >= a) & (t < b))
    null = med & (jomfru == 1)
    med &= (jomfru == 0) & (sein == 0)
    fyrst = np.zeros(len(strek), bool)
    inn = np.flatnonzero(med)
    fyrst[inn[np.unique(U[strek[inn]], return_index=True)[1]]] = True
    return dict(strek=strek, gamal=gamal, att=att, slump=sj, t=t, p=p, fyrst=fyrst, null=null, sein=sein)


def oppsett(r, P, C, radius=15, avstand=200, samtid=30 * MIN, lo=60 * MIN, hi=180 * MIN, fro=20270101):
    """Rørslene, avtrykka og tvillingane. Ser ikkje på utfalla."""
    q = np.flatnonzero(r["fyrst"])
    strek, t, p = r["strek"][q], r["t"][q], r["p"][q]
    h, fargar = avtrykk(P, C, strek, radius, tilfeldige(radius, fro))
    celle = p // B // 5 * 400 + p % B // 5
    c_o, h_o = np.lexsort((t, celle)), np.lexsort((t, h))
    plass = np.empty(len(q), np.int64)
    plass[h_o] = np.arange(len(q))
    neste, tvilling, tal = para(t, p, h, c_o, celle, h_o, plass, lo, hi, samtid, avstand, fro)
    _, inv, n = np.unique(celle * 100 + t // (60 * MIN), return_inverse=True, return_counts=True)
    i = np.flatnonzero((neste >= 0) & (tvilling >= 0))
    return dict(q=q, t=t, p=p, h=h, fargar=fargar, w=1 / n[inv], i=i, j=neste[i], k=tvilling[i], tal=tal[i], med_neste=int((neste >= 0).sum()))


def utfall(r, o):
    y, s = (r["att"][o["q"]] == 1).astype(float), r["slump"][o["q"]].astype(float)
    return (y - s) / (1 - s)
