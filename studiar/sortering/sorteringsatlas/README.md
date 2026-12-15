# Sorteringsatlas (2026-12-05)

Sju plater i stolatlas-stil for bloggposten «Kven betaler for at tala klumpar seg?». `sorteringsatlas.pdf` har alle sju; `plater/` har PNG (200 dpi, C 300 dpi).

- A Femti tal på ei line: eitt køyr per blanding, verdi- og typekymogram, sortertheit og klumping over tid.
- B 400 køyr lagde over kvarandre: rom-tid-kart, alle banar, fordeling per køyr.
- C 300 av 1 200 køyr: mosaikk, kvart fjerde køyr per blanding, sortert etter klumping.
- D Kven betaler?: rekneskapen per betalar, 30–120 celler, og kvar Levin-blandingane ligg mot kalibreringa.
- E Kalibreringa: målt mot spådd, prøve 4.
- F Resten: rest med 95 %-intervall for prøve 1–4, og tidslina for registrering og køyr.
- G Éin rekneskap for alle storleikar (prøve 5, 11.12.): felles modell, frosen før 200 celler; H5 fall. Les rest5.json, frosen5.json og koyr5_200.json (koyr5_*.json er 2–3 MB kvar og ikkje kopierte; lag dei med `node sortledger5.js N 400`).

Køyr: `node kode/sortdump.js 400 50` (lagar dump_50.json, 6 MB, ikkje kopiert; same tal som prøve 1), så `python3 kode/a_kymogram.py` … `f_rest.py`. Skripta les `minne_N.json` frå ../sorteringsrekneskap/ (sett LED i felles.py) og Crimson Pro frå ei fontmappe (sett i felles.py).
