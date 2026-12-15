# Stolatlas: føreseiingar skrivne før måling

Skrive 2026-12-05 kl. 05.10 UTC, før nokon silhuett er trekt ut eller målt. Ikkje forsegla (ingen tidsstempel utanfrå); berre eit notat om kva som vart sagt først. Setehøgd mot totalhøgd (plate A) er kjend frå før og er difor illustrasjon, ikkje prøve.

Data: STOLAR (2 048 stolar, Nasjonalmuseet og V&A), bakgrunnsfjerna foto, mål frå analyse/data/stolar_reinsa.csv. Form = svart silhuett av fotoet. Synsvinkel (front, side, skrått) er ein kjend feilkjelde.

| | Setning | Føreseiing | Slår feil om |
|---|---|---|---|
| B | 6.6721 | Over setelinja spriker forma meir enn under: snitt 1 − IoU mellom ryggar (i rett cm) er større enn mellom understell. Stil (k-nærmaste) treffer betre på ryggen enn på understellet. | Ryggspreiing ≤ understellspreiing |
| C | 3.3, 3.31 | Stilane er svermar, ikkje øyar: del av dei 10 nærmaste formnaboane med same stil ligg over tilfeldig nivå, men under 0,5. Stilar nær kvarandre i tid overlappar meir enn stilar langt frå kvarandre (negativ rangkorrelasjon). | Reinleik ≥ 0,5, eller ingen tidssamanheng |
| D | 4.3, 1.412 | Nærmaste formnabo ligg nærare i tid enn ved stokka årstal (median tidsgap mindre). Av par med gap over 150 år har den yngste oftare enn venta ein attkomststil (Historisme, Viktorianisme). | Gap ikkje kortare enn stokka, eller attkomststilar ikkje overrepresenterte |
| E | 4.2, 4.12 | Formendringa mellom tiår er ujamn: dei tre største stega ber over 40 % av samla vegstrekning, og minst eitt steg ligg over støybandet frå omtrekking. | Jamn endring innanfor støy |
| F | 2.201 | Metall og kryssfiner kjem inn i korpuset før silhuettane deira skil seg frå tre-stolane i same tiår. Etterslepet er minst 20 år for stål. | Forma skil seg ut same tiår som materialet kjem |
| G | 2.2, 3.21 | Beintjukkleiken skalerer ikkje med stolen: stiginga log(beintjukkleik) mot log(totalhøgd) er under 0,5 (geometrisk likskap gjev 1). | Stiging ≥ 0,5 |

## Band II: skrive 2026-12-05 kl. 05.37 UTC, før nokon av måla under er rekna

Same data og formrom som band I (PCA 40 på 64 px-silhuettar, UMAP 2D, 1 938 stolar med årstal). Ikkje forsegla.

**H. Slektstreet (1.413, 4.3).** Minste utspente tre i formrommet, rota i den eldste stolen. Djupn = tal kantar frå rota. Føreseiing: Spearman(djupn, år) ≥ 0,30 og over 97,5 % av 1 000 stokkingar av årstala (treet fast).

**I. Det nærliggande moglege (1.432, 1.4321).** UMAP-kartet delt i 24 × 24 ruter, tida i 25-årsbolkar frå 1500. Ei rute er ny i ein bolk når ho får sin første stol då. Føreseiing: delen nye ruter som grensar (8 naboar) til ei rute som alt var busett, ligg over 97,5 % av 1 000 stokkingar av årstala, og minst 5 prosentpoeng over medianen deira.

**L. Designarane (6.3).** Designarar med minst 5 stolar (namn normaliserte, «ukjent» ute). Spreiing = snittleg avstand mellom par, utan par frå same år (same sett). Kvar designar vert samanlikna med 500 like store sett av andre sine stolar i same stilgruppe, ±20 år og same museum. Føreseiing: medianforholdet designar/samanlikning ≤ 0,85, og forholdet < 1 for minst 75 % av designarane.

J (forfedrane), K (eigenstolar) og M (stolane som ikkje finst) er illustrasjonar, ikkje prøver.
