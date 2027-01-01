"""Éi hand for alle figurane: same strek, same pil, same skravering, same skrift.

Måla er punkt på trykt side. Breidda er 230, som er satsbreidda i boka (81 mm).
Ingenting kvitt vert lagt over noko for å gøyme det: det som er gøymt, er ikkje teikna.
Teikninga ber bokstavane sine sjølv, så ho er lik i boka, på nettstaden og åleine.
"""
from base64 import b64encode
from math import cos, hypot, pi, sin
from pathlib import Path
from xml.sax.saxutils import escape

# Bokstavane som ligg inni teikningane, til orda på båe språk.
TEIKN = {"Regular": set("abcdefghijklmnopqrstuvwxyzæøåABCIKUVOΓ0123456789/:?()., ’-"),
         "Italic": set("ABCKXabciknpxyz )")}
BOKSTAVAR = Path(__file__).resolve().parents[2] / "layout" / "fonts" / "figur"

B = 230
TYNN, TJUKK = 0.4, 1.2       # dei to strekane i boka; den tjukke peikar ut éin ting
HOVUD, BI, FIN = 0.75, 0.5, 0.36    # strekane i merknadene
SKRIFT = "Formlaere Figur, EB Garamond, Georgia, serif"


def t(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Figur:
    def __init__(self, id, tittel, omtale, h, b=B):
        self.id, self.tittel, self.omtale, self.h, self.b = id, tittel, omtale, h, b
        self.lag = []

    def line(self, *p, w=HOVUD, stipla=False, lukk=False, fyll="none"):
        d = "M" + " L".join(f"{t(x)} {t(y)}" for x, y in p) + (" Z" if lukk else "")
        self.sti(d, w, stipla, fyll)

    def sti(self, d, w=HOVUD, stipla=False, fyll="none"):
        ekstra = ' stroke-dasharray="1.6 2.4"' if stipla else ""
        self.lag.append(f'<path d="{d}" stroke-width="{w}"{ekstra}' + ("" if fyll == "none" else f' fill="{fyll}"') + "/>")

    def boge(self, cx, cy, rx, ry, a0=0.0, a1=360.0, w=HOVUD, stipla=False):
        """Ellipseboge frå vinkel a0 til a1, i grader med sola sett på skjermen."""
        if a1 - a0 >= 359.99:
            self.lag.append(f'<ellipse cx="{t(cx)}" cy="{t(cy)}" rx="{t(rx)}" ry="{t(ry)}" stroke-width="{w}"'
                            + (' stroke-dasharray="1.6 2.4"' if stipla else "") + "/>")
            return
        p = [(cx + rx * cos(a * pi / 180), cy + ry * sin(a * pi / 180)) for a in (a0, a1)]
        stor = 1 if a1 - a0 > 180 else 0
        self.sti(f"M{t(p[0][0])} {t(p[0][1])} A{t(rx)} {t(ry)} 0 {stor} 1 {t(p[1][0])} {t(p[1][1])}", w, stipla)

    def pil(self, x0, y0, x1, y1, w=BI, hovud=True):
        """Strek med spiss. Spissen er smal og litt innskoren bak."""
        l = hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / l, (y1 - y0) / l
        if hovud:
            self.line((x0, y0), (x1 - 3.1 * ux, y1 - 3.1 * uy), w=w)
            px, py = -uy, ux
            self.lag.append('<path d="M' + " L".join(f"{t(a)} {t(b)}" for a, b in (
                (x1, y1), (x1 - 4.4 * ux + 1.45 * px, y1 - 4.4 * uy + 1.45 * py), (x1 - 3.5 * ux, y1 - 3.5 * uy),
                (x1 - 4.4 * ux - 1.45 * px, y1 - 4.4 * uy - 1.45 * py))) + ' Z" fill="currentColor" stroke="none"/>')
        else:
            self.line((x0, y0), (x1, y1), w=w)

    def kjede(self, p, r=0.0, opne=(), w=HOVUD):
        """Ei brote line gjennom punkta. Ho stansar ved kanten av dei opne ringane."""
        for i in range(len(p) - 1):
            (x0, y0), (x1, y1) = p[i], p[i + 1]
            l = hypot(x1 - x0, y1 - y0)
            a = r if i in opne else 0
            b = r if i + 1 in opne else 0
            self.line((x0 + (x1 - x0) * a / l, y0 + (y1 - y0) * a / l), (x1 - (x1 - x0) * b / l, y1 - (y1 - y0) * b / l), w=w)

    def prikk(self, x, y, r=1.7):
        self.lag.append(f'<circle cx="{t(x)}" cy="{t(y)}" r="{t(r)}" fill="currentColor" stroke="none"/>')

    def ring(self, x, y, r, w=HOVUD, fylt=False):
        self.lag.append(f'<circle cx="{t(x)}" cy="{t(y)}" r="{t(r)}" stroke-width="{w}"' + (' fill="currentColor"' if fylt else "") + "/>")

    def skraver(self, punkt, steg=2.5, vinkel=45, w=FIN):
        """Skrå strekar, klipte mot ein mangekant ved utrekning."""
        a = vinkel * pi / 180
        n = (-sin(a), cos(a))
        u = (cos(a), sin(a))
        d = [x * n[0] + y * n[1] for x, y in punkt]
        k = int(min(d) // steg) + 1
        m = len(punkt)
        ut = []
        while k * steg < max(d):
            c = k * steg
            kryss = []
            for i in range(m):
                (x0, y0), (x1, y1) = punkt[i], punkt[(i + 1) % m]
                e0, e1 = x0 * n[0] + y0 * n[1] - c, x1 * n[0] + y1 * n[1] - c
                if (e0 < 0) != (e1 < 0):
                    f = e0 / (e0 - e1)
                    x, y = x0 + f * (x1 - x0), y0 + f * (y1 - y0)
                    kryss.append((x * u[0] + y * u[1], x, y))
            kryss.sort()
            for p, q in zip(kryss[::2], kryss[1::2]):
                if q[0] - p[0] > 0.6:
                    ut.append(f"M{t(p[1])} {t(p[2])} L{t(q[1])} {t(q[2])}")
            k += 1
        self.sti(" ".join(ut), w)

    def tekst(self, x, y, s, anker="start", str_=9.25, skra=False):
        self.lag.append(f'<text x="{t(x)}" y="{t(y)}"' + (f' font-size="{str_}"' if str_ != 9.25 else "")
                        + ("" if anker == "start" else f' text-anchor="{anker}"')
                        + (' font-style="italic"' if skra else "") + f">{escape(s)}</text>")

    def svg(self):
        g = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{t(self.b)}" height="{t(self.h)}" viewBox="0 0 {t(self.b)} {t(self.h)}" role="img" aria-labelledby="{self.id}-tittel {self.id}-omtale">',
             f'  <title id="{self.id}-tittel">{escape(self.tittel)}</title>',
             f'  <desc id="{self.id}-omtale">{escape(self.omtale)}</desc>']
        strek = [x for x in self.lag if not x.startswith("<text")]
        ord_ = [x for x in self.lag if x.startswith("<text")]
        for snitt, namn in (("normal", "Regular"), ("italic", "Italic")):
            if any(('font-style="italic"' in x) == (snitt == "italic") for x in ord_):
                data = b64encode((BOKSTAVAR / f"FormlaereFigur-{namn}.woff2").read_bytes()).decode()
                g.append(f'  <style>@font-face{{font-family:"Formlaere Figur";font-style:{snitt};src:url(data:font/woff2;base64,{data}) format("woff2")}}</style>')
        g += ['  <g fill="none" stroke="currentColor" stroke-linecap="butt" stroke-linejoin="miter">'] + ["    " + x for x in strek] + ["  </g>"]
        if ord_:
            g += [f'  <g fill="currentColor" font-family="{SKRIFT}" font-size="9.25">'] + ["    " + x for x in ord_] + ["  </g>"]
        return "\n".join(g + ["</svg>"]) + "\n"
