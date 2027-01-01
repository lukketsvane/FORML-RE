"""Dei 32 fargane på r/place i 2022, i den rekkjefølgja dei kom, og kor like dei er (CIEDE2000)."""
import numpy as np

PALETT = (
    "#FF4500 #FFA800 #FFD635 #00A368 #7EED56 #2450A4 #3690EA #51E9F4 "
    "#811E9F #B44AC0 #FF99AA #9C6926 #000000 #898D90 #D4D7D9 #FFFFFF "
    "#BE0039 #00CC78 #00756F #009EAA #493AC1 #6A5CFF #FF3881 #6D482F "
    "#6D001A #FFF8B8 #00CCC0 #94B3FF #DE107F #E4ABFF #FFB470 #515252"
).split()
NAMN = (
    "raud oransje gul grøn lysegrøn mørkeblå blå lyseblå lilla lyselilla rosa brun svart grå lysegrå kvit "
    "mørkeraud mellomgrøn mørkturkis turkis indigo fiolettblå sterkrosa mørkebrun "
    "burgunder lysegul lysturkis blåkvit magenta bleiklilla fersken mørkegrå"
).split()


def lab(palett=PALETT):
    rgb = np.array([[int(p[i:i + 2], 16) for i in (1, 3, 5)] for p in palett]) / 255
    lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    m = np.array([[.4124564, .3575761, .1804375], [.2126729, .7151522, .0721750], [.0193339, .1191920, .9503041]])
    t = lin @ m.T / np.array([.95047, 1, 1.08883])
    f = np.where(t > 216 / 24389, np.cbrt(t), (24389 / 27 * t + 16) / 116)
    return np.c_[116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])]


def de2000(a, b):
    (l1, a1, b1), (l2, a2, b2) = a, b
    cm = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    g = .5 * (1 - np.sqrt(cm ** 7 / (cm ** 7 + 25 ** 7)))
    a1, a2 = (1 + g) * a1, (1 + g) * a2
    c1, c2 = np.hypot(a1, b1), np.hypot(a2, b2)
    h1 = np.degrees(np.arctan2(b1, a1)) % 360 if c1 else 0.
    h2 = np.degrees(np.arctan2(b2, a2)) % 360 if c2 else 0.
    dh = 0. if c1 * c2 == 0 else (h2 - h1 + 180) % 360 - 180
    dl, dc, dh_ = l2 - l1, c2 - c1, 2 * np.sqrt(c1 * c2) * np.sin(np.radians(dh) / 2)
    lm, c = (l1 + l2) / 2, (c1 + c2) / 2
    if c1 * c2 == 0:
        h = h1 + h2
    elif abs(h1 - h2) <= 180:
        h = (h1 + h2) / 2
    else:
        h = (h1 + h2 + (360 if h1 + h2 < 360 else -360)) / 2
    t = (1 - .17 * np.cos(np.radians(h - 30)) + .24 * np.cos(np.radians(2 * h))
         + .32 * np.cos(np.radians(3 * h + 6)) - .2 * np.cos(np.radians(4 * h - 63)))
    rc = 2 * np.sqrt(c ** 7 / (c ** 7 + 25 ** 7))
    sl = 1 + .015 * (lm - 50) ** 2 / np.sqrt(20 + (lm - 50) ** 2)
    sc, sh = 1 + .045 * c, 1 + .015 * c * t
    rt = -np.sin(np.radians(60 * np.exp(-((h - 275) / 25) ** 2))) * rc
    return float(np.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dh_ / sh) ** 2 + rt * (dc / sc) * (dh_ / sh)))


# Kontrolltal frå Sharma, Wu og Dalal (2005), tabell 1, par 1, 7, 17 og 25.
for a, b, d in (((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425), ((50, 0, 0), (50, -1, 2), 2.3669),
                ((50, 2.5, 0), (73, 25, -18), 27.1492), ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644)):
    assert abs(de2000(a, b) - d) < 1e-3, (a, b, d, de2000(a, b))

LAB = lab()
D = np.array([[de2000(LAB[i], LAB[j]) for j in range(32)] for i in range(32)])


def likskap(nye, gamle):
    """Kor lik kvar gamal farge er dei nye, lagd saman, i standardavvik over dei gamle."""
    s = np.exp(-D[np.ix_(nye, gamle)] / 10).sum(0)
    return (s - s.mean()) / s.std()


if __name__ == "__main__":
    for namn, nye, gamle in (("fyrste", range(16, 24), range(16)), ("andre", range(24, 32), range(24))):
        nye, gamle = list(nye), list(gamle)
        s = likskap(nye, gamle)
        print(namn, "utviding:", ", ".join(f"{NAMN[g]} {s[k]:+.2f}" for k, g in sorted(enumerate(gamle), key=lambda q: -s[q[0]])))
        print("  næraste gamle:", ", ".join(f"{NAMN[n]} <- {NAMN[min(gamle, key=lambda g: D[n, g])]} ({min(D[n, g] for g in gamle):.0f})" for n in nye))
    s1, s2 = likskap(list(range(16, 24)), list(range(16))), likskap(list(range(24, 32)), list(range(16)))
    print("samsvar mellom dei to likskapane over dei 16 fyrste fargane: %.2f" % np.corrcoef(s1, s2)[0, 1])
