"""Dei seksten figurane, teikna med éi hand: seks i boka og ti i merknadene.

Køyr fila for å teikne dei på nytt i nettstad/illustrations. Ei prøve held dei like.
"""
from math import comb, cos, hypot, pi, sin
from pathlib import Path

from hand import BI, FIN, HOVUD, TJUKK, TYNN, Figur, t

DATO = "20270101"
KANT = 1.5                  # kanten på ei opning


def tre_plater():
    f = Figur("tre-plater", "Tre plater, to og to og alle i lag",
              "Tre plater sedde frå kanten, kvar med tre hol og eitt av dei tett. Tre lysstrålar kjem ovanfrå. Tre gonger ligg to av platene over kvarandre, og kvar gong går éin stråle gjennom. Den fjerde gongen ligg alle tre der, og kvar stråle stansar.",
              70)
    b, rom, hol, opning = 42.5, 20, (8.5, 21.25, 34), 6.2
    for i, plater in enumerate(((0, 1), (0, 2), (1, 2), (0, 1, 2))):
        x0 = i * (b + rom)
        y = lambda p: 23 + 11.5 * p
        for p in plater:
            fra = 0
            for k in range(3):
                if k != p:
                    f.line((x0 + fra, y(p)), (x0 + hol[k] - opning / 2, y(p)), w=TJUKK)
                    fra = hol[k] + opning / 2
            f.line((x0 + fra, y(p)), (x0 + b, y(p)), w=TJUKK)
        for k in range(3):
            f.line((x0 + hol[k], 2), (x0 + hol[k], y(k) if k in plater else 68), w=TYNN)
    return f


def omsyn():
    f = Figur("omsyn", "Eit omsyn",
              "Ein akse merkt X med indeks k. Eit tjukt stykke av aksen er målregionen. Like langt frå han på kvar side står ein tverrstrek, og avstanden dit er toleransen. Posisjonen er ein prikk på aksen, utanfor toleransen. Over aksen er to mål sette av frå kanten av målregionen: det korte er toleransen, det lange er avviket.",
              70)
    y, m0, m1, tol, pos = 44, 68, 102, 25.5, 187
    f.line((17, y), (230, y), w=TYNN)
    f.line((m0, y), (m1, y), w=3)
    for x in (m0 - tol, m1 + tol):
        f.line((x, y - 4.5), (x, y + 4.5), w=TYNN)
    for yy, x in ((31, m1 + tol), (17, pos)):
        f.line((m1, yy), (x, yy), w=TYNN)
        for z in (m1, x):
            f.line((z, yy - 2.3), (z, yy + 2.3), w=TYNN)
    f.prikk(pos, y, 2)
    f.tekst((m1 + pos) / 2, 12.5, "avvik", "middle")
    f.tekst(m1 + tol + 4, 33.8, "toleranse")
    f.tekst((m0 + m1) / 2, y + 15, "målregion", "middle")
    f.tekst(pos, y + 15, "posisjon", "middle")
    f.tekst(7.3, y + 3, "X", "end", 10.5, True)
    f.tekst(7.7, y + 5.4, "k", "start", 7.4, True)
    return f


def formgrammatikk():
    f = Figur("grammatikk", "Ein formgrammatikk med éin regel",
              "Øvst står regelen: eitt kvadrat vert til to, det andre flytta ei halv side mot høgre og ned. Under står fire former etter kvarandre: startforma, som er eitt kvadrat, og dei tre neste formene regelen gjev. I kvar er kvadratet regelen tek i neste steg, teikna tjukt. Frå den andre forma av er det firkanten der to kvadrat går inn over kvarandre.",
              98)

    def kvadrat(x, y, s, w=TYNN):
        f.line((x, y), (x + s, y), (x + s, y + s), (x, y + s), lukk=True, w=w)
    kvadrat(0.6, 0.6, 17, TJUKK)
    f.pil(24, 9.1, 36, 9.1, w=TYNN)
    kvadrat(42.5, 0.6, 17)
    kvadrat(51, 9.1, 17)
    s, y = 34, 44
    for steg_, x in enumerate((0.6, 48, 113, 178)):
        a, k = 0, s
        kvadrat(x, y, s, TYNN if steg_ else TJUKK)
        for i in range(steg_):
            a += k / 2
            kvadrat(x + a, y + a, k)
            k /= 2
        if steg_:
            kvadrat(x + a, y + a, k, TJUKK)
    return f


def rekkjevidd(i, lengst):
    """Kor langt det i-te av dei 25 omsyna rekk. Det midtarste rekk lengst."""
    return lengst * (1 - abs(i - 12) / 13)


def lyskjegle():
    f = Figur("kjegle", "Lyskjegla Γ(A)",
              "Ei vassrett line er no, oppover er framtid, nedover er fortid. Tjuefem loddrette strekar kryssar lina. Kvar strek er eit omsyn, og lengda viser kor langt målet rekk, fram og attende. Den midtarste rekk lengst, og strekane vert kortare til kvar side. Saman er dei lyskjegla til A.",
              140)
    no, midt, steg_ = 70, 132, 4.6
    f.line((34, no), (230, no), w=TYNN)
    for i in range(25):
        x, r = midt + steg_ * (i - 12), rekkjevidd(i, 68)
        f.line((x, no - r), (x, no + r), w=TYNN)
    f.tekst(0, 8, "framtid")
    f.tekst(0, no + 2.9, "no")
    f.tekst(0, 137, "fortid")
    f.tekst(midt + 7, 8, "eit omsyn")
    f.tekst(179.6, 42, "Γ(", "start", 10.5)
    f.tekst(189.2, 42, "A", "start", 10.5, True)
    f.tekst(196.5, 42, ")", "start", 10.5)
    return f


def omhug_kapasitet():
    f = Figur("omhug-kapasitet", "Tre spørsmål til agenten",
              "Tre loddrette liner står etter kvarandre og er merkte ser, bryr seg og kan halde. Fire strekar kjem frå venstre. Den blinde stansar ved den fyrste lina, den likegyldige ved den andre og den avmektige ved den tredje. Den fjerde streken er tjukk og går gjennom alle tre.",
              84)
    linene = (96, 152, 208)
    for x, s in zip(linene, ("ser", "bryr seg", "kan halde")):
        f.tekst(x, 9, s, "middle")
        f.line((x, 15), (x, 82), w=TYNN)
    for y, til, s in zip((26, 41, 56, 71), (*linene, 230), ("blind", "likegyldig", "avmektig", "")):
        f.line((62, y), (til, y), w=TYNN if s else TJUKK)
        if s:
            f.tekst(0, y + 2.9, s)
    return f


def horisontar():
    f = Figur("horisontar", "Tre horisontar",
              "Ei tidsline frå no. Tre vassrette strekar viser kor langt agenten føreseier, kor langt måla hans rekk, og kor lenge han kan halde. Streken for å føreseie er lengst, streken for å halde kortast. Ei stipla loddrett line viser når følgja kjem: innanfor det agenten føreseier og har som mål, men etter at haldet er slutt.",
              92)
    x0, y0 = 54, 76
    for y, x, s in ((24, 208, "føreseier"), (41, 166, "har som mål"), (58, 104, "kan halde")):
        f.line((x0, y), (x, y))
        f.line((x, y - 2.8), (x, y + 2.8))
        f.tekst(x0 - 5, y + 2.9, s, "end")
    f.line((x0, 17), (x0, y0), w=BI)
    f.pil(x0, y0, 226, y0)
    f.line((138, 13), (138, y0), w=BI, stipla=True)
    f.tekst(138, 9, "følgja kjem", "middle")
    f.tekst(x0, 88, "no", "middle")
    f.tekst(226, 88, "tid", "end")
    return f


def svarkurve():
    f = Figur("svarkurve", "Svarkurva",
              "To svarkurver. Langs den vassrette aksen ligg biletet, langs den loddrette avviket hjå den andre i middel. Til venstre stig kurva, til høgre fell ho.",
              104)
    for x0, kurve, s in ((8, lambda u: u ** 1.7, "svarkurva stig"), (128, lambda u: (1 - u) ** 1.7, "svarkurva fell")):
        f.pil(x0, 74, x0 + 88, 74)
        f.pil(x0, 74, x0, 10)
        p = [(x0 + 6 + 72 * i / 24, 67 - 48 * kurve(i / 24)) for i in range(25)]
        # Ein jamn kurve gjennom punkta (Catmull–Rom til Bézier).
        d = f"M{t(p[0][0])} {t(p[0][1])}"
        for i in range(len(p) - 1):
            a, b_, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
            d += " C" + " ".join(t(v) for v in (b_[0] + (c[0] - a[0]) / 6, b_[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b_[0]) / 6, c[1] - (e[1] - b_[1]) / 6, c[0], c[1]))
        f.sti(d)
        f.tekst(x0 + 5, 12, "avviket")
        f.tekst(x0 + 88, 85.5, "biletet", "end")
        f.tekst(x0 + 44, 101, s, "middle")
    return f


def verknadskjegle():
    f = Figur("verknadskjegle", "Lyskjegle og verknadskjegle",
              "Ei vassrett line er no, og oppover er framtid. Loddrette strekar stig frå lina, kortare til kvar side: lyskjegla til agenten. Ein prikk på lina er staden der forma vert realisert, og frå han opnar to liner seg oppover: verknadskjegla. Strekane er tjukke berre der dei går inn i henne. Resten av verknadskjegla er tom.",
              126)
    no, midt, steg_, px, topp, venstre, hogre = 104, 102, 4.6, 119, 100, 93, 226
    f.line((34, no), (230, no), w=TYNN)
    for i in range(25):
        x, r = midt + steg_ * (i - 12), rekkjevidd(i, 80)
        inn = topp * ((px - x) / (px - venstre) if x < px else (x - px) / (hogre - px))
        f.line((x, no), (x, no - min(inn, r)), w=TYNN)
        if inn < r:
            f.line((x, no - inn), (x, no - r), w=TJUKK)
    f.line((venstre, no - topp), (px, no), (hogre, no - topp), w=TYNN)
    f.prikk(px, no, 2)
    f.tekst(0, 10, "framtid")
    f.tekst(0, no + 2.9, "no")
    f.tekst(px, no + 16, "forma vert realisert", "middle")
    f.tekst(132, 10, "verknadskjegla")
    f.tekst(34, 42, "lyskjegla")
    return f


def kantar():
    f = Figur("kantar", "Kva ligg fast?",
              "Tre like opningar. Prikken markerer midten. Nedanfor er venstre kant flytt like langt mot høgre i alle tre. I den fyrste følgjer høgre kant med, og breidda held seg. I den andre flyttar han seg mot venstre, og midten held seg. I den tredje ligg høgre kant i ro.", 66)
    b, d, h = 42, 11, 15
    for i, (dh, ord_) in enumerate(((d, "breidda"), (-d, "midten"), (0, "høgre kant"))):
        x = 13 + 80 * i
        y0, y1 = 2, 34
        for a in (x, x + b):
            f.line((a, y0), (a, y0 + h), w=KANT)
        for a, g in ((x, d), (x + b, dh)):
            f.line((a, y0 + h + 2), (a, (y1 - 2.5) if g == 0 else y1 + h), w=FIN, stipla=True)
            f.line((a + g, y1), (a + g, y1 + h), w=KANT)
            if g:
                f.pil(a + (1.5 if g > 0 else -1.5), 25.5, a + g, 25.5)
        f.prikk(x + b / 2, y0 + h / 2)
        f.prikk(x + (d + b + dh) / 2, y1 + h / 2)
        f.tekst(x + b / 2, 62.5, ord_, "middle")
    return f


def steg():
    f = Figur("steg", "Største moglege utslag ved steg på fem, seks og sju",
              "Dei tre kurvene viser det største moglege utslaget frå null til sytten ved stega fem, seks og sju, rekna ovanfrå. Ei stipla vassrett line står ved fem. Den midtre kurva går over fem mellom femten og seksten. Ved sytten er ho nede i fire. Dei andre held seg innanfor fem og endar i fem.", 138)
    x0, k, e, topp = 22, 190 / 17, 5.5, 4
    for i, s in enumerate((5, 6, 7)):
        bunn = topp + 5 * e + 44 * i + (3 if i else 0)
        X, Y = (lambda v: x0 + k * v), (lambda u: bunn - e * u)
        f.line((X(0), Y(5)), (X(0), Y(0)), (X(17), Y(0)), (X(17), Y(5)), w=FIN)
        f.line((X(0), Y(5)), (X(17), Y(5)), w=BI, stipla=True)
        # Utslaget ved v: gå til eit heilt steg, høgst éin attende for kvart; eller gå forbi og mål attende.
        knekk = [0]
        v = 0
        while v < 17:
            m = v // s
            knekk += [v + (s + 1) / 2, v + s]
            v += s
        punkt = []
        for v in sorted({min(q, 17) for q in knekk}):
            m, r = divmod(v, s)
            punkt.append((X(v), Y(min(m + r, m + 1 + s - r) if r else m)))
        f.line(*punkt)
        for v in range(0, 18, s):
            f.prikk(X(v), Y(v // s))
        sist = min(17 // s + 17 % s, 17 // s + 1 + s - 17 % s)
        f.prikk(X(17), Y(sist))
        f.tekst(x0 - 9, Y(2.5) + 3.1, str(s), "end")
        f.tekst(X(17) + 7, Y(sist) + 3.1, str(sist))
        if s == 6:
            for v in (15, 16):
                f.line((X(v), Y(0)), (X(v), Y(5)), w=FIN, stipla=True)
                f.tekst(X(v), Y(0) + 9.6, str(v), "middle", 8.4)
        if s == 7:
            for v in (0, 5, 10, 17):
                f.line((X(v), Y(0)), (X(v), Y(0) + 2.6), w=FIN)
                f.tekst(X(v), Y(0) + 12.4, str(v), "middle")
    return f


def merke(n):
    """Nedre merke der alle tre para er like vanskelege etter n forsøk."""
    lo, hi = 0.0, 0.5
    for _ in range(200):
        p = (lo + hi) / 2
        q = 1 - p
        fri = sum(abs(comb(n, x) * (q ** x * p ** (n - x) - p ** x * q ** (n - x))) for x in range(n + 1)) / 2
        if 1 - q ** n < fri:
            lo = p
        else:
            hi = p
    return (lo + hi) / 2


def forsok():
    f = Figur("forsok", "Det nedre merket ved eitt til tolv forsøk",
              "Det beste nedre merket ved eitt til tolv forsøk. Frå eit oddetal til neste partal fell det, frå eit partal til neste oddetal stig det. Dei fylte punkta står ved oddetala. Den stipla lina er grensa ved ein femdel.", 98)
    Y = lambda p: 78 - (p - 0.2) * 525
    X = lambda n: 32 + 16.4 * (n - 1)
    for v, s in ((1 / 3, "1/3"), (1 / 4, "1/4"), (1 / 5, "1/5")):
        f.line((23, Y(v)), (222, Y(v)), w=BI if s == "1/5" else FIN, stipla=s == "1/5")
        f.tekst(18, Y(v) + 3.1, s, "end")
    p = [(X(n), Y(merke(n))) for n in range(1, 13)]
    opne = [i for i in range(12) if i % 2]
    f.kjede(p, 1.9, opne)
    for i, (x, y) in enumerate(p):
        f.ring(x, y, 1.9, fylt=i not in opne)
        f.tekst(x, 93, str(i + 1), "middle", 8.4)
    f.tekst(18, (Y(1 / 3) + Y(1 / 4)) / 2 + 2, "p", "end", skra=True)
    f.tekst(223, 93, "n", "middle", skra=True)
    return f


def tre_rom():
    f = Figur("tre-rom", "Sannsynet for val og for utfall",
              "Dei fire merka null, ein tredel, to tredelar og éin svarar til ein firedel, fem tolvdelar, sju tolvdelar og tre firedelar etter gjennomføringa. Kvar av dei tre avstandane er halvert. Det tjukke stykket viser kva ei sams vurdering kan gje.", 62)
    X = lambda v: 42 + 180 * v
    oppe, nede, r = 17, 44, 2.5
    val, ut = (0, 1 / 3, 2 / 3, 1), (1 / 4, 5 / 12, 7 / 12, 3 / 4)
    for a, b in zip(val, ut):
        l = hypot(X(b) - X(a), nede - oppe)
        ux, uy = (X(b) - X(a)) / l, (nede - oppe) / l
        f.line((X(a) + 4 * ux, oppe + 4 * uy), (X(b) - 4 * ux, nede - 4 * uy), w=FIN, stipla=True)
    f.line((X(0), nede), (X(ut[0]) - r, nede), w=FIN)
    f.line((X(ut[3]) + r, nede), (X(1), nede), w=FIN)
    for y, m in ((oppe, val), (nede, ut)):
        f.kjede([(X(v), y) for v in m], r, (0, 3))
        f.line((X(m[1]), y), (X(m[2]), y), w=2)
        for i, v in enumerate(m):
            f.ring(X(v), y, r, fylt=i in (1, 2))
    for v, s in zip(val, ("0", "1/3", "2/3", "1")):
        f.tekst(X(v), oppe - 7, s, "middle")
    for v, s in zip(ut, ("1/4", "5/12", "7/12", "3/4")):
        f.tekst(X(v), nede + 14, s, "middle")
    f.tekst(0, oppe + 3, "Val")
    f.tekst(0, nede + 3, "Utfall")
    return f


def to_agentar():
    f = Figur("to-agentar", "Kvar endar vekta?",
              "Til venstre held både A og B att to tredelar til eigne omsyn og sender ein tredel til den andre. Til høgre sender kvar heile vekta vidare til den andre. Då finst ingen utgang til eit eige omsyn.", 75)
    r, y = 10, 25
    for x, a, ut in ((14, "1/3", True), (136, "1", False)):
        b = x + 66
        for c, s in ((x + r, "A"), (b + r, "B")):
            f.ring(c, y, r)
            f.tekst(c, y + 3.3, s, "middle", 10.5, True)
            if ut:
                f.pil(c, y + r, c, 63)
                f.line((c - 3, 64.5), (c + 3, 64.5), (c + 3, 70.5), (c - 3, 70.5), lukk=True, fyll="currentColor")
        f.pil(x + 2 * r - 0.9, y - 4.4, b + 0.9, y - 4.4)
        f.pil(b + 0.9, y + 4.4, x + 2 * r - 0.9, y + 4.4)
        m = (x + b) / 2 + r
        f.tekst(m, y - 9, a, "middle")
        f.tekst(m, y + 15, a, "middle")
        if ut:
            f.tekst(x + r + 4.5, 52, "2/3")
            f.tekst(b + r - 4.5, 52, "2/3", "end")
    f.line((118, 6), (118, 71), w=FIN)
    return f


def tre_opningar():
    f = Figur("tre-opningar", "Tre par av stillingar",
              "Tre par av stillingar. I det fyrste har x og y venstre kant sams. I det andre har y og z høgre kant sams. I det tredje har x og z same breidd. Forholdet mellom valsannsyna er to til ein i fyrste paret og tre til ein i andre. Feltet under tredje paret er eit spørsmål.", 88)
    still = {"x": (0, 36), "y": (0, 48), "z": (12, 48)}
    for i, (rom, a, b, svar) in enumerate((("I", "x", "y", "2 : 1"), ("II", "y", "z", "3 : 1"), ("III", "x", "z", "?"))):
        x = 15 + 80 * i
        f.tekst(x + 24, 9, rom, "middle")
        y0, y1, h = 18, 49, 16
        for g in (0, 12, 36, 48):
            inne = [g in still[s] for s in (a, b)]
            bitar = [(y0 + (h + 1.5 if inne[0] else 0), y1 - 1.5 if inne[1] else y1 + h)]
            for q0, q1 in bitar:
                f.line((x + g, q0), (x + g, q1), w=FIN, stipla=True)
        for s, y in ((a, y0), (b, y1)):
            for g in still[s]:
                f.line((x + g, y), (x + g, y + h), w=KANT)
            f.prikk(x + sum(still[s]) / 2, y + h / 2)
            f.tekst(x - 9, y + h / 2 + 3, s, "middle", 10.5, True)
        f.tekst(x + 24, 83, svar, "middle", 10.5)
    return f


def atte_merke():
    f = Figur("atte-merke", "Åtte merke og sju breidder",
              "Kvar av dei tre teikningane har åtte rader med sju plassar på kvar. Radene svarar til merka frå minst øvst til størst nedst. Breidda aukar mot høgre. Ein open ring står for ro, ein fylt for utviding. Ein prikk er eit uprøvd par. Til venstre er berre dei to næraste merka prøvde ved kvar breidd. I midten er kvart merke prøvd tre gonger, fyrst ved midten, så i midten av kvar ny del. Til høgre er alle svara gjevne. Under diagonalen er alle ringane fylte og over er alle opne.", 92)

    def halvering(i):
        lo, hi, ut = 0, 7, set()
        while lo < hi:
            m = (lo + hi) // 2
            ut.add(m)
            lo, hi = (m + 1, hi) if m < i else (lo, m)
        return ut
    st, r = 9.2, 2.25
    for k, prova in enumerate((lambda i: {i - 1, i} & set(range(7)), halvering, lambda i: set(range(7)))):
        x0 = 9 + 78.5 * k
        tal = 0
        for i in range(8):
            for j in range(7):
                x, y = x0 + st * j, 4 + st * i
                if j in prova(i):
                    f.ring(x, y, r, w=0.65, fylt=j < i)
                    tal += 1
                else:
                    f.prikk(x, y, 0.55)
        f.tekst(x0 + st * 3, 88, str(tal), "middle", 10.5)
    return f


def tankerom():
    f = Figur("tankerom", "Det tenkte og det kjende",
              "Til venstre det tenkte, C. Til høgre det kjende, K. Pilene går mellom dei. Eit svar reiser eit spørsmål. Spørsmålet får eit svar som går attende til det, og vert delt i to nye. Somme av dei nye spørsmåla får svar.", 152)

    def node(x, y, s, n, ring=True, skra=False):
        if ring:
            f.ring(x, y, 8.4)
        else:
            f.line((x - 12, y - 6), (x + 12, y - 6), (x + 12, y + 6), (x - 12, y + 6), lukk=True)
        b = 2.1 * len(n)
        f.tekst(x - 0.2 - b / 2 + 2, y + 3, s, "end", 9.25, True)
        f.tekst(x + (0.3 if s == "C" else -0.6) - b / 2 + 2, y + 4.3, n, "start", 6.4, skra)

    def boge(p, w=BI):
        """Bézierboge med spiss i enden."""
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
        l = hypot(x3 - x2, y3 - y2)
        ux, uy = (x3 - x2) / l, (y3 - y2) / l
        ex, ey = x3 - 3.1 * ux, y3 - 3.1 * uy
        f.sti(f"M{t(x0)} {t(y0)} C{t(x1)} {t(y1)} {t(x2)} {t(y2)} {t(ex)} {t(ey)}", w)
        px, py = -uy, ux
        f.lag.append('<path d="M' + " L".join(f"{t(a)} {t(b)}" for a, b in (
            (x3, y3), (x3 - 4.4 * ux + 1.45 * px, y3 - 4.4 * uy + 1.45 * py), (x3 - 3.5 * ux, y3 - 3.5 * uy),
            (x3 - 4.4 * ux - 1.45 * px, y3 - 4.4 * uy - 1.45 * py))) + ' Z" fill="currentColor" stroke="none"/>')

    def merkelapp(x, y, a, b):
        f.tekst(x - 7.6, y, a, "end", 9.25, True)
        f.pil(x - 5.4, y - 2.7, x + 5.4, y - 2.7)
        f.tekst(x + 7.6, y, b, "start", 9.25, True)

    def kant(x, y, a, b, r=8.4):
        l = hypot(a - x, b - y)
        return x + (a - x) * r / l, y + (b - y) * r / l
    C0, C1, C2, C11, C12 = (50, 52), (29, 93), (72, 93), (12, 132), (46, 132)
    K1, K2, K3, Ki = (158, 40), (206, 62), (158, 93), (206, 132)
    f.tekst(50, 9, "C", "middle", 10.5, True)
    f.tekst(50, 21, "det tenkte", "middle")
    f.tekst(182, 9, "K", "middle", 10.5, True)
    f.tekst(182, 21, "det kjende", "middle")
    f.line((116, 4), (116, 148), w=FIN, stipla=True)
    for (x, y), n in ((C0, "0"), (C1, "1"), (C2, "2"), (C11, "11"), (C12, "12")):
        node(x, y, "C", n)
    for (x, y), n in ((K1, "1"), (K2, "2"), (K3, "3"), (Ki, "i")):
        node(x, y, "K", n, False, n == "i")
    boge(((145.5, 38), (120, 31), (82, 30), (57.6, 45.6)))
    boge(((58.6, 50.4), (100, 47), (150, 52), (193.2, 59.4)))
    boge(((193.4, 65.6), (150, 76), (100, 73), (58, 56)))
    for a, b in ((C0, C1), (C0, C2), (C1, C11), (C1, C12)):
        f.pil(*kant(*a, *b), *kant(*b, *a, 9.6))
    f.pil(80.8, 93, 145.2, 93)
    boge(((53, 137), (90, 151), (150, 151), (193, 136.6)))
    merkelapp(99, 28.4, "K", "C")
    merkelapp(20, 68.5, "C", "C")
    merkelapp(99, 87.5, "C", "K")
    return f


BOKA = {"tre-plater": tre_plater, "omsyn": omsyn, "formgrammatikk": formgrammatikk, "lyskjegle": lyskjegle,
        "omhug-kapasitet": omhug_kapasitet, "verknadskjegle": verknadskjegle}
MERKNADENE = {"kantar": kantar, "steg": steg, "forsok": forsok, "tre-rom": tre_rom, "to-agentar": to_agentar,
              "tre-opningar": tre_opningar, "atte-merke": atte_merke, "tankerom-kunnskapsrom": tankerom,
              "horisontar": horisontar, "svarkurve": svarkurve}


def alle() -> dict[str, str]:
    return {f"{namn}-{DATO}.svg": lag().svg() for namn, lag in {**BOKA, **MERKNADENE}.items()}


if __name__ == "__main__":
    for fil, svg in alle().items():
        (Path(__file__).resolve().parents[2] / "nettstad" / "illustrations" / fil).write_text(svg, encoding="utf-8")
