"""Lagar skrifta i figurane av EB Garamond 08: taltypane på linja, og berre dei teikna figurane treng.

Krev fonttools og brotli, som ikkje høyrer til bygginga. Køyr fila berre når bokstavane skal endrast.
Otf-filene er til trykk. Woff2-filene er mindre og ligg inni kvar teikning.
"""
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

from hand import TEIKN

SKRIFTER = Path(__file__).resolve().parents[2] / "layout" / "fonts"
NAMN = "Formlaere Figur"
GRESK = set("ΓΔΛΣΦΩαβγδελμνπρστφχω")          # kursiven manglar desse
TRYKK = {chr(c) for c in range(0x20, 0x7f)} | set("æøåÆØÅéèêàòóôüöäßÉ’‘“”«»–·×±")


def opne(snitt: str) -> TTFont:
    """EB Garamond 08 med eige namn og taltypane på linja."""
    skrift = TTFont(SKRIFTER / f"EBGaramond08-{snitt}.otf")
    gsub, linje = skrift["GSUB"].table, {}
    for post in gsub.FeatureList.FeatureRecord:
        if post.FeatureTag == "lnum":
            for nummer in post.Feature.LookupListIndex:
                for tabell in gsub.LookupList.Lookup[nummer].SubTable:
                    linje.update(getattr(getattr(tabell, "ExtSubTable", tabell), "mapping", {}))
    for tabell in skrift["cmap"].tables:
        for teikn in range(0x30, 0x3a):
            if teikn in tabell.cmap:
                tabell.cmap[teikn] = linje.get(tabell.cmap[teikn], tabell.cmap[teikn])
    for post in skrift["name"].names:
        nytt = {1: NAMN, 16: NAMN, 2: snitt, 17: snitt, 3: f"1.0;FormlaereFigur-{snitt}", 4: f"{NAMN} {snitt}",
                6: f"FormlaereFigur-{snitt}"}.get(post.nameID)
        if nytt:
            post.string = nytt
    cff = skrift["CFF "].cff
    cff.fontNames = [f"FormlaereFigur-{snitt}"]
    cff.topDictIndex[0].FullName, cff.topDictIndex[0].FamilyName = f"{NAMN} {snitt}", NAMN
    skrift["head"].modified, skrift.recalcTimestamp = skrift["head"].created, False
    return skrift


if __name__ == "__main__":
    for snitt in ("Regular", "Italic"):
        for ending, teikna, felt in (("otf", TRYKK | (GRESK if snitt == "Regular" else set()), [0, 1, 2, 3, 4, 5, 6, 13, 14]), ("woff2", TEIKN[snitt], [0, 1, 2, 4, 6, 14])):
            skrift = opne(snitt)
            utval = subset.Subsetter(subset.Options(layout_features=["kern"], name_IDs=felt, hinting=False, glyph_names=False))
            utval.populate(unicodes=[ord(teikn) for teikn in teikna])
            utval.subset(skrift)
            skrift.flavor = None if ending == "otf" else ending
            skrift.save(SKRIFTER / "figur" / f"FormlaereFigur-{snitt}.{ending}")
